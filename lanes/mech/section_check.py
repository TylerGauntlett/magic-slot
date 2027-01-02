#!/usr/bin/env python3
"""Arithmetic behind ADR-0016 (T-0064, amended by T-0093 and T-0126): does the retriever fit inside the enclosed bins,
what carries an upper level, where do the top guide rail's loads go, what rides in that rail and how both rails are
seated (Amendment 2)? Last block (T-0166): ADR-0027's growing wall: the riding track motor, pinion and rack, the
wider end cap, the joint frame and the cable loop at 2, 3 and 4 columns. Part 12 (rewritten by T-0297) seats the rail as cad
draws it, cut per column on the joint frames' ribs; the block "T-0297" at the end reads that drawing. Part 14 (T-0069, re-placed by T-0165): the tray's magnet
pair and seated switch, the Z home switch; it imports lanes/cad/magnet_pull.py, so it needs numpy.

    python3 lanes/mech/section_check.py        prints every stack-up and fails on any that does not fit
    A row's word: ok; TURNED DOWN (another way, which does not pass: why it was not taken); KNOWN (a limit passed only in a case the note names);
    OVER (over its limit, accepted for now); FAIL. Every word turns to FAIL when its row stops being true.

Reads `simulation/twin/params.py`; the other inputs are the constants below, each with its evidence tag.
This is arithmetic on a layout, not a drawing and not evidence for contact physics: nothing here is measured.
Coordinates: X along the wall from the first bin's left edge; Y from the front of the pocket block (0): the outside
front face is at -3, pockets end at 194, the back panel's inner face is at 241 and the outside back face at 244;
Z up from the underside of the bottom bins (the top of the base module).
"""
import ast
import contextlib
import importlib.util
import io
import math
import re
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
HEAD_KG = 0.15                  # [assumed] ADR-0003: head carriage, cup, hose. Kept for parts 3 to 12, the record of the decisions taken on
                                # it; the machine as drawn uses HEAD_DRAWN_KG (part 13, the T-0180 follower block, "11 as drawn")
HEAD_DRAWN_KG = 0.028           # [derived: cad/parts/pick_head.py check() "head_g_with_bought", 28 g with the tube's guide, finding T-0558; 27 at T-0060] the drawn head with
                                # every bought part on it, without the MGN7H carriage (RG_BLOCK_KG, 15 g); T-0203 puts it into parts 11
                                # and 13. The one source of the drawn head's mass: pick_head.py verify() asserts against it (T-0246, T-0248)
SPRING_RATE = 0.06              # N/mm [verified: RS 821-251 page, 2026-12-01, by T-0054]
SPRING_FITTED = 24.1            # mm compression when the tray is shut: 34.1 free - 10 fitted [verified free length; fitted assumed]
FRICTION = 0.3                  # [assumed] printed tray on printed runners
BEND_R = {"x": 40.0, "z": 15.0, "y": 12.5}  # [assumed] loop radii: track, mast (15 as drawn, T-0406; was 20), beam (beam 12.5, was 15: T-0165, so the loop stays on the flat)
# The tube rule (Amendment 2): a loop's radius must be at least the rated minimum bend radius of whatever bends in it.
TUBE_RATED_BEND = 10.0          # mm, SMC TU0425 (register row S-011) [verified: https://www.smcpneumatics.com/TU0425G4-153.html, 2026-12-05, via finding T-0077]; at 20 C
TUBE_REJECTED_BEND = 15.9       # mm, Zoro Select 1PBR3, the tube first registered [verified: https://www.zoro.com/zoro-select-tubing-25-idx4mm-od-100-ft-clear-blue-1pbr3/i/G2111182/, 2026-12-05, via T-0077]
CHAIN_RATED_BEND = 18.0         # mm, 10 x 10 mm drag chain (S-039) [verified: https://www.igus.com/product/series-E2-10, 2026-12-24, via T-0423]
MAST_CHAIN_RATED_BEND = 15.0    # mm, 7 x 7 mm drag chain of the mast loop (S-083) [verified: https://www.igus.com/product/series-E04, 2026-12-24, via T-0406]

rows = []
fails = []


def check(name, value, limit, ok, note="", over=False, down=False, known=False):
    """`ok`: what the row says is still so. If not it turns red, whatever its word. One word at most is given; without one the row prints ok.
    `over`: the design is over this limit and that is accepted for now (T-0592): OVER.
    `down`: the row records another way (a part, a place, an order of work) that was turned down because it does not pass, and `ok` says that it still
    does not: TURNED DOWN. It turns red when that way would pass after all, and then the reason it gives is gone (T-0607).
    `known`: the machine as drawn passes this limit only in a case the note names (a fault, a wrong setting, the bench), and the note says what is
    done about it: KNOWN (T-0607)."""
    assert over + down + known <= 1, name
    word = "OVER" if over else "TURNED DOWN" if down else "KNOWN" if known else "ok"
    rows.append((name, value, limit, word if ok else "FAIL", note))
    if not ok:
        fails.append(name)


def cad_part(name):
    """A cad part's source as (syntax tree, its module constants), read without build123d: every top-level assignment that
    can be worked out from plain numbers, the twin's parameters (`P.x`) and this file's own names (`S.x` there is this module). T-0286."""
    class Here:
        def __getattr__(self, k):
            return globals()[k]
    tree = ast.parse((Path(__file__).resolve().parents[2] / "cad" / "parts" / name).read_text(encoding="utf-8"))
    env = {"S": Here(), "P": P, "math": math}
    env["_rack"] = type("_rack", (), {"S": env["S"]})               # bin_shell.py reads this file as `_rack.S`
    for node in tree.body:
        if isinstance(node, ast.Assign):
            try:
                exec(compile(ast.Module([node], []), name, "exec"), env)
            except Exception:  # noqa: BLE001  a constant that needs the solids: not one this file reads
                pass
    return tree, env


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
      f"needs {arm_needed:.1f}, corridor has {clear:.0f}: does NOT fit, so the reach is a fixed beam", down=True)
check("held card through the corridor", CARD_W, clear, CARD_W > clear,
      f"card {CARD_W} wide, corridor {clear:.0f}: does NOT pass, so levels change in the tower", down=True)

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
      "a 6 mm GT2 belt does not fit: reason for the 100 mm pitch", down=True)

# 4. corridor section (Y)
check("lift or reach motor across the corridor", MOTOR_SQ, clear, MOTOR_SQ + 2 * GAP <= clear, "motor stands upright, beside the mast")
mast_stack = RAIL + 1.5 + 3                                    # mast, the gap the kit's wheels and spacers leave, the 3 mm lift plate (T-0318, drawn by T-0338)
check("mast + lift plate", mast_stack, clear, mast_stack <= clear, f"leaves {clear - mast_stack:.0f} in front for the beam root and belt")
cart_wheels = RAIL + 2 * (WHEEL_OFF + WHEEL_OD / 2)
check("track cart on wheels across the corridor", cart_wheels, clear, cart_wheels > clear,
      f"{cart_wheels:.1f} wide: does NOT fit, so the track rail sits in the base under the pockets", down=True)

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
    lift[n] = {"travel": high - low, "mast": top - 24 + 64, "screw": top - 25.0}      # screw: 175 for two levels, block T-0374 (182 before it)
    check(f"{n} levels: reach motor top under the top guide", high - 10, top - 22, high - 10 <= top - 22 - GAP)
    check(f"{n} levels: beam band under the lid", high + P.BEAM_BAND_MM, top, high + P.BEAM_BAND_MM <= top - 1.5)
check("2 levels: lift travel against the twin", lift[2]["travel"], P.TRAVEL_Z_MM, lift[2]["travel"] <= P.TRAVEL_Z_MM)
trough = P.ENCLOSURE_BASE_MM - 3
# The coupler stands over the motor's raised ring, not on its face (T-0374; the ring is wider than the coupler). Both read from cad's models.
_bought = lambda name, key: float(re.search(rf"^{key} = ([\d.]+)", (Path(__file__).resolve().parents[2] / "cad/bought" / name).read_text(encoding="utf-8"), re.M).group(1))
LM_RING_H, CPL_L = _bought("nema17.py", "PILOT_H"), _bought("coupler_5x8.py", "LENGTH")   # 2.0 [assumed there] and 25.0 [verified there]
CPL_OFF_RING = 0.3              # mm [assumed design value] one Magic card between ring and coupler while its screws are tightened, then pulled out
NUT_ARM_LOW = 28.0              # mm the nut arm's underside below the beam band (T-0374; was 30)
cpl_top6 = -trough + 3 + MOTOR_LEN + LM_RING_H + CPL_OFF_RING + CPL_L
check("lift motor + coupler under the nut's arm", cpl_top6, low - NUT_ARM_LOW, cpl_top6 <= low - NUT_ARM_LOW - GAP, "ring and the card's gap in; block T-0290 has the exact lowest place")
check("reach motor into the base at the lowest position", -(low - 60), trough, -(low - 60) <= trough, "base must be open under the corridor")

# 7. reach (Y)
travel_y = P.PITCH_Y_MM + 20
check("head travel on the beam", travel_y, P.TRAVEL_Y_BEAM_MM, abs(travel_y - P.TRAVEL_Y_BEAM_MM) < 0.01)
L = (depth + 18) - P.FRONT_POCKET_Y_MM                         # beam root at y 212 to the front-row cup, before the root was drawn; part 13 has the drawn overhang (from y 180)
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

# 10. the air tube. Its length is not worked out here: the one count is `tube_run()` and `tube_cut()` in lanes/elec/scripts/cable_runs.py, along the ways
# cad draws and held to ICD-02 section 4 by check_icd02.py. Cut 2.1 m since T-0587; ADR-0002's 2.0 m and the sum that stood here until T-0607 are gone.
# It cannot be imported: cable_runs.py loads cad's parts, and they load this file.
for axis, label in (("x", "track"), ("z", "mast"), ("y", "beam")):
    check(f"tube rule: {label} loop radius against the tube's rated bend radius", BEND_R[axis], TUBE_RATED_BEND, BEND_R[axis] >= TUBE_RATED_BEND,
          f"margin x{BEND_R[axis] / TUBE_RATED_BEND:.1f}")
check("tube rule: the first tube registered (1PBR3) in the beam loop", BEND_R["y"], TUBE_REJECTED_BEND, BEND_R["y"] < TUBE_REJECTED_BEND,
      "does NOT pass: reason S-011 is TU0425", down=True)
check("chain rule: mast loop radius against its own 7 x 7 chain's rated radius", BEND_R["z"], MAST_CHAIN_RATED_BEND, BEND_R["z"] >= MAST_CHAIN_RATED_BEND, "no margin: the chain is drawn at its rated bend")
_ml = cad_part("retriever_envelope.py")[1]["ML_X"]          # (71, 101) the mast loop's two legs, from the mast
check("sources: the mast loop's radius against the drawn legs' (mm off)", abs(BEND_R["z"] - (_ml[1] - _ml[0]) / 2), 0.0, abs(BEND_R["z"] - (_ml[1] - _ml[0]) / 2) < 1e-9)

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
print("tube: its length is counted in lanes/elec/scripts/cable_runs.py (tube_run(), tube_cut()) and nowhere else; cut 2.1 m since T-0587 (ICD-02 section 4)")
_rows_11 = len(rows)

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
GUIDE_H = 202.625               # [derived: cad T-0147] lever of the top guide: track rail centre (z -21) to the roller on the rear lip (z 181.625); was 240, the mast length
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
      "MORE than half a card: the height check would see the bin filling. Reason for the webs", down=True)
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
# Amendment 2 (T-0126) had one 800 mm rail in a drop-in socket at each end. ADR-0027 cuts it per column and T-0252 draws it on the
# joint frames' ribs (part 12, block "T-0297"). RAIL_LEN and `span` stay only for part 11's rows, the record of the 800 mm rail.
RAIL_LEN = 800.0                # mm [assumed design value] superseded: 543 + 216 a column (RAIL_STARTER, RAIL_ADDON)
SOCKET_L = 40.0                 # mm [assumed design value] the tower socket's length, from the tower's inner wall inward
RAIL_STOP = 6.0                 # mm [assumed design value] the stop between the tower's inner wall and both rails' end: the datum along the wall
rail_x0 = -(P.ENCLOSURE_TOWER_MM - P.ENCLOSURE_SHELL_MM) + RAIL_STOP        # -111, in the bin frame: from the tower alone (T-0191, T-0297),
                                                                    # so the cap's width no longer moves it
wall_x0, wall_x1 = -(P.ENCLOSURE_TOWER_MM - P.ENCLOSURE_SHELL_MM), wall_w + P.ENCLOSURE_ENDCAP_MM - P.ENCLOSURE_SHELL_MM   # -117, 695: inner faces of the end walls
span = (wall_x1 - SOCKET_L / 2) - (wall_x0 + SOCKET_L / 2)          # 772: between socket centres (the careful reading)
span_inner = span - SOCKET_L                                        # 732: between the sockets' inner edges (where a tilting rail really bears)
rail_mm_per_n = span ** 3 / (48 * E_ALU * RAIL_I)                   # mid-span, the rail as a beam on the two end modules
z_up, z_low = P.PITCH_Z_MM - P.POCKET_WALL_TOP_MM - NECK_H / 2, 2 * P.PITCH_Z_MM - P.POCKET_WALL_TOP_MM - NECK_H / 2
shelf_mm_per_n = neck_rad_per_nmm(E_PLA, neck_i) * (z_up ** 2 + z_low ** 2)     # lid on the bins' fronts only: both necks bend
vary = g_hi - g_lo                                                  # what changes between rows and at a touch
arm = (MAST_Y - P.FRONT_ROW_Y_BIN_MM) / GUIDE_H                     # cup height change per mm the mast top moves
# T-0164 ruling: the give is split in two. The part that is the same at every visit (rows, the touch force itself) is
# taken out by touch calibration, so it may use all of TH-H2. The part that is not (the spread of the cup spring's force
# at the trip, TRIP_SCATTER_N) adds to touch noise, so it must stay under half of TH-H2, as the beam's is (part 13).
TRIP_SCATTER_N = 0.1            # N [assumed] spread of the cup spring's force at the moment the switch trips; B-002 measures it
check("cup height change from guide give, rail on the end modules (repeatable part)", vary * rail_mm_per_n * arm, TOUCH_SD, vary * rail_mm_per_n * arm < TOUCH_SD,
      "under TH-H2 and the same at every visit, so touch calibration takes it out (ruling T-0164: all of TH-H2 for the repeatable part). "
      "The drawn lever is 202.6 mm (T-0147), not 240")
mast_scatter = TRIP_SCATTER_N * (TRACK_Y - P.FRONT_ROW_Y_BIN_MM) / GUIDE_H * rail_mm_per_n * arm
check("cup height scatter from guide give at a touch (um)", mast_scatter * 1000, TOUCH_SD * 1000 / 2, mast_scatter <= TOUCH_SD / 2,
      f"{TRIP_SCATTER_N} N of trip-force spread; the part that is noise, so half of TH-H2, as the beam's (part 13)")
check("the same if the lids on the bin fronts carried the rail", vary * shelf_mm_per_n * CREEP * arm, TOUCH_SD, vary * shelf_mm_per_n * CREEP * arm > TOUCH_SD,
      "informative: the path NOT relied on; back panels carry nothing front to back", down=True)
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
      "OVER one bearing's rating: reason for the backstop tongue 0.2 mm behind the roller, and for T-0052's current limit", down=True)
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
check("cup height change WITHOUT the follower", without, TOUCH_SD, without > TOUCH_SD, "does NOT hold TH-H2: why the mast needs it", down=True)
wheel_break = 2 * d_moment * cup_lever / (RAIL ** 2 * max(TOUCH_SD / 2 - mast_slope * (MAST_Y - P.FRONT_ROW_Y_BIN_MM), 1e-9))
check("cup height change WITH the follower", with_f, TOUCH_SD, with_f < TOUCH_SD, f"{without / with_f:.1f} times less; under TH-H2, repeatable (ruling T-0164)")
wheel_play_gain = cup_lever / RAIL                                  # cup height per mm of play at one wheel row

# 12. the rail's one socket, in the tower, and what is sold. The cut pieces, the frames' ribs under every seam and what locates
# the rail across are read from the drawing in the block "T-0297" at the end; the 800 mm rail's rows (two sockets, a 2 mm gap at
# the cap) went with it.
engage = SOCKET_L - RAIL_STOP
check("tower socket: rail held in it (mm)", engage, 20.0, engage >= 20.0, "the rail's other supports are the joint frames; the cap has no socket")
sock_clear = (-well_from_edge - TONGUE[0] / 2) - (wall_x0 + SOCKET_L)
check("tower socket: clear of the follower with the mast in the well (mm)", sock_clear, 20.0, sock_clear >= 20.0)
SOCKET_Z0 = RAIL_Z0 - 2.0                                           # 178: underside of a socket's ledge
passing_top = max(-trough + 3.0 + 240.0, wheel_top_home)            # umbilical and screw as drawn (176); wheels and reach motor after HOME
check("socket ledge over everything that passes under it", SOCKET_Z0 - passing_top, GAP, SOCKET_Z0 - passing_top >= GAP - 1e-9)
ledge_mpa = (5 * g / 2) * 20 / 4 / (SOCKET_L * 2.0 ** 2 / 6)        # 5 kg on a lid's rear edge mid-wall: half to each socket, ledge bridging 20 mm
check("socket ledge under 5 kg on top (MPa)", ledge_mpa, 10.0, ledge_mpa <= 10.0, "PLA, sustained [assumed limit]")
col_250_top = -trough + 3.0 + 250.0
check("250 mm column uncut", col_250_top, RAIL_Z0, col_250_top > RAIL_Z0, "does NOT fit: its top would stand inside the top guide rail; cut to 236", down=True)
screw_y = depth + clear / 2                                         # 217.5: where the envelope draws the screw, mid-corridor
screw_200_top = -6.0 + 200.0
rail_front, web_front = MAST_Y - RAIL / 2, MAST_Y - RAIL / 2 - 2.0  # 219 rail face; 217 the tower socket's front web
screw_y_max = web_front - GAP - 4.0                                 # 211
check("200 mm screw untrimmed, where it is drawn", screw_y + 4.0, rail_front, screw_y + 4.0 > rail_front and screw_200_top > RAIL_Z0,
      f"does NOT fit: top at {screw_200_top:.0f} inside the rail's height, {screw_y + 4.0 - rail_front:.1f} mm under it. Fits with its axis at y <= {screw_y_max:.0f}", down=True)
check("200 mm screw untrimmed, axis moved forward: under the lid", screw_200_top, TOP, screw_200_top <= TOP - GAP)

print()
print(f"rails: from x {rail_x0:.0f}, {RAIL_STOP:.0f} mm off the tower's inner wall (the datum), cut per column; the tower socket {SOCKET_L:.0f} mm long holds {engage:.0f} of it. "
      f"Part 11's rows are the record of one {RAIL_LEN:.0f} mm rail on supports {span:.0f} mm apart")
print(f"follower: column {MAST_CUT[N]:.0f} mm, top at {mast_top:.0f}; cap body to {CAP_BODY_TOP:.1f}; roller {BRG_N} x MR52ZZ at z {ROLLER_Z[0]:.1f} to {ROLLER_Z[1]:.1f}; "
      f"play {play[0]:.1f} to {play[1]:.1f} mm; rail may move -{rail_down:.1f} / +{rail_up:.1f} mm")
print(f"follower load: {g_lo - accel_n:.2f} to {work_n:.2f} N working (reach acceleration {accel_n:.2f} N); {guide_stall:.0f} N at a lift stall. "
      f"Lip contact {hertz:.0f} MPa on a {LIP_LAND} mm land (limit {1.6 * ALU_YIELD:.0f}; {math.sqrt(work_n / LIP_T * E_STAR / (math.pi * BRG_OD / 2)):.0f} MPa if the lip is square). "
      f"Pin seat {pin_seat_mpa(work_n):.1f} MPa working, {pin_seat_mpa(guide_stall):.0f} MPa at a stall")
print(f"cup height change between rows and at a touch: without the follower {without * 1000:.0f} um (wheels {WHEEL_N_PER_MM:.0f} N/mm [assumed]; "
      f"the column's own bending is {mast_slope * (MAST_Y - P.FRONT_ROW_Y_BIN_MM) * 1000:.0f} um of it; passes half of TH-H2 only above {wheel_break / 1000:.0f} kN/mm a wheel), "
      f"with it {with_f * 1000:.1f} um repeatable and {mast_scatter * 1000:.1f} um of scatter (limits {TOUCH_SD * 1000:.0f} and {TOUCH_SD * 500:.0f}, ruling T-0164). Free, the mast top would lean {lean:.2f} mm back, and 0.05 mm of play at a wheel would move the cup {0.05 * wheel_play_gain:.2f} mm")
print(f"stock: a 250 mm column would top out at {col_250_top:.0f}, {col_250_top - RAIL_Z0:.0f} mm into the rail; an untrimmed 200 mm screw tops out at {screw_200_top:.0f} "
      f"and needs its axis at y <= {screw_y_max:.0f} (drawn at {screw_y:.1f})")
# ---- T-0055 (Amendment 3): the reach guide and drive inside the 15 mm band ------------------------------------------
# Frame as above; x is measured from the mast centre (= the cup's x). b is the underside of the beam band (the head's
# top): on the top level it travels at TOP - LID_CLEARANCE - BAND = 183.1 and comes down to 41.8 + 100 per level.
# T-0164: the rail priced by T-0055 (PBC Linear MR07) is an aluminium plain-bearing slide with 0.025 to 0.051 mm running
# clearance [verified: https://pbclinear.com/products/mr07c and https://pbclinear.com/products/mr07-0150-1, 2026-12-05].
# Replaced by a steel ball carriage with preload: LDO MGN7H-1R-150 (HIWIN MGN7H sizes; LDO's part number for it ends Z1).
RG_H = 8.0                      # mm assembly height H, rail foot to carriage face [verified: HIWIN MG Series catalogue 2025, p. 88, https://s3.amazonaws.com/www.motionusa.com/hiwin/2025/MG Series-2025.pdf, 2026-12-05]
RG_H1 = 1.5                     # mm carriage underside (its rail side) above the rail foot [verified: same, p. 88]
RG_RAIL_W, RG_RAIL_H = 7.0, 4.8 # mm rail width WR and height HR [verified: same, p. 88]
RG_BLOCK_W, RG_BLOCK_L = 17.0, 30.8   # mm MGN7H carriage W and L [verified: same, p. 88]
RG_RAIL_L = 150.0               # mm rail as sold [verified: https://west3d.com/products/mgn7h-1r-150-linear-rails-with-carriages, 2026-12-05]
RG_RAIL_G_MM = 0.22             # g per mm of MGN7 rail (0.22 kg/m) [verified: HIWIN catalogue above, p. 88]
RG_BLOCK_KG = 0.015             # kg MGN7H carriage [verified: same, p. 88]
RG_K_Z1 = 134.0                 # N/um radial stiffness of an MGN7H at preload Z1 [verified: same, p. 81, table 2-4-7]
RG_PLAY = 0.0                   # mm play of a Z1 (light preload, 0.02 C) carriage [verified: same, p. 81, table 2-4-6]; LDO's Z1
                                # [verified: https://www.onetwo3d.co.uk/product/ldo-linear-rails-mgn7h, part LDO-SLR7H-1R-150Z1, 2026-12-05]
                                # The RG_* figures are HIWIN's; the priced page (West3D, SKU LDO0391) states no size, material or preload:
                                # that LDO's rail matches them and that West3D's is the Z1 part are [assumed] (T-0164 review)
PBC_PLAY = (0.025, 0.051)       # mm running clearance of the PBC MR07 (Precision series), the rail it replaces [verified: PBC pages above]
RAIL_SHIM = 0.5                 # mm [assumed design value] steel shim between rail and flat: room for an idler under the flat
FLAT_T, FLAT_W = 3 / 32 * 25.4, 31.75   # mm 3/32 x 1-1/4 x 18 in ground O-1 flat stock (Starrett 53981, $38.11, in stock)
                                # [verified: https://mutualscrew.com/products/3-32-x-1-1-4-x-18-precision-ground-flat-stock-aisi-o-1-oil-hardened-steel_53981, 2026-12-05];
                                # was 1/8 in (3.175), which overfills the band with an 8.0 mm rail (T-0164)
FLAT_Y0, FLAT_Y1 = BEAM_TIP_Y, 210.0   # the flat from the beam tip to the lift plate's front face
ROOT_Y0 = 180.0                 # mm [assumed design value] the root block holds the flat from here back to the plate (30 mm)
TUBE_OD = 4.0                   # mm S-011 [verified, bom.csv row S-011]: the beam loop lies on the flat
BELT_W = 6.0                    # mm GT2 belt width [verified by name: S-026's class of printers; ADR-0003]
PULLEY_PD = 16 * 2.0 / math.pi  # 10.19 mm pitch diameter of a 16-tooth GT2 pulley [derived]
PULLEY_FLANGE_R = 6.5           # mm [assumed] flange radius of a 16T GT2 pulley; the seller (Solarbotics 16T, 5 mm bore, $5.95) gives 15 x 11 x 11 mm overall
R11_SQ, R11_LEN, R11_SHAFT = 28.2, 51.0, 20.0   # mm NEMA 11 11HS20-0674S: 28 x 28 x 51, shaft 5 x 20 [verified: https://omc-stepperonline.com/nema-11-bipolar-1-8deg-12ncm-17oz-in-0-67a-6-2v-28x28x51mm-4-wires.html, 2026-12-05]; 28.2 flange [assumed]
R11_KG, R11_NM = 0.19, 0.12     # kg, N m holding [verified: same page]
R11_FACE = -12.0                # mm motor face below b [assumed design value]: shaft top at b + 8, pulley teeth b + 1 to b + 7
WEB_CAP_X0 = 670.0              # mm [assumed design value] the cap socket's front web now starts here (was 655, Amendment 2)
K_ROOT = 500.0                  # N m / rad [assumed] the printed root block bolted to the plate; swept below
RAIL_DRAG_N = 0.5               # N [assumed] a preloaded miniature ball carriage plus belt; no page states it
RAIL_X = -4.5                   # mm [assumed design value] rail centre from the mast (cup) axis; was -3 (T-0055), moved for the tip idler
# idlers (T-0164): two F623ZZ flanged bearings back to back on a 3 mm pin, a 6.0 mm channel between the flanges
IDL_BORE, IDL_OD, IDL_W, IDL_FL_D, IDL_FL_T = 3.0, 10.0, 4.0, 11.5, 1.0   # mm F623ZZ [verified: https://www.zoro.com/ezo-ball-bearing-01181in-dia-49-lb-flanged-f623hzzp6mc3srl/i/G2403110, 2026-12-05]
IDL_STATIC_N = 175.0            # N static rating, the lower of two pages [verified: https://vxb.com/products/f623zz-flanged-ball-bearing-3x10x4mm-shielded-chro, 2026-12-05]; 218 N on Zoro's
IDL_H = 2 * IDL_W               # 8.0 mm, two bearings
IDL_WASHER = 0.5                # mm [assumed] spacer between the idler's inner race and what carries it
BELT_T = 1.38                   # mm [assumed] GT2 6 mm belt thickness, teeth included
BELT_TENSION_N = 15.0           # N [assumed] a strand's working tension
PULLEY_PITCH_R = PULLEY_PD / 2
ROOT_COL_L = (-15.9, 4.0)       # mm [assumed design value] left root column, x from the mast (was -15.9 to 4.8)
ROOT_COL_R = (9.5, 15.5, 201.0) # mm [assumed design value] right root column x0, x1 and its rear end y (was 10.2 to 15.0, to the plate at 210)
EDGE_MIN = 3.0                  # mm [assumed] pin centre to the flat's edge or end
SPEED_TORQUE = 0.3              # [assumed] share of holding torque left at the reach's working speed

print()
for name, value, limit, verdict, note in rows[_rows_11:]:           # what stands between part 10 and part 13 (the shelf, the guide, parts 11 and 12): always checked, printed since T-0607
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
_rows_13 = len(rows)
band = P.BEAM_BAND_MM
stack = RG_H + RAIL_SHIM + FLAT_T + TUBE_OD
check("reach: carriage + rail, shim, steel flat, beam loop tube stacked in the band (mm)", stack, band, stack <= band,
      f"{RG_H} + {RAIL_SHIM} + {FLAT_T:.3f} + {TUBE_OD}: {band - stack:.2f} mm spare, no rounding (T-0164); at the 1/8 in flat it was {RG_H + 3.175 + TUBE_OD:.3f}")
check("reach: rail and carriage, shim and flat alone in the band (mm)", RG_H + RAIL_SHIM + FLAT_T, band - TUBE_OD, RG_H + RAIL_SHIM + FLAT_T <= band - TUBE_OD)
check("reach: the old stack with the 1/8 in flat and an 8.0 mm rail (T-0055)", RG_H + 3.175 + TUBE_OD, band, RG_H + 3.175 + TUBE_OD > band,
      "does NOT fit: passed before only by reading 0.31 in as 7.87 mm. Reason for the 3/32 in flat", down=True)
# a touch pushes the cup up by TOUCH_N; the head and carriage weigh w_head. With running clearance the carriage crosses it
# when the push nears the weight, so where it ends up at the trip is not repeatable. Preload has no clearance to cross.
w_hang = (HEAD_DRAWN_KG + RG_BLOCK_KG) * g                       # T-0203: the drawn head, 0.41 N (was 1.62 N with 150 g)
check("reach: carriage play crossed at a touch, preloaded ball carriage (um)", RG_PLAY * 1000 + TOUCH_N / RG_K_Z1, TOUCH_SD * 1000 / 2,
      RG_PLAY * 1000 + TOUCH_N / RG_K_Z1 <= TOUCH_SD * 1000 / 2, f"Z1, {RG_K_Z1:.0f} N/um: {TOUCH_N / RG_K_Z1 * 1000:.0f} nm at {TOUCH_N} N")
check("reach: the same with the PBC MR07 plain carriage hung upside down (um)", PBC_PLAY[1] * 1000, TOUCH_SD * 1000,
      PBC_PLAY[1] > TOUCH_SD and TOUCH_N > 0.8 * w_hang,           # 0.8 [assumed]: how near the weight a touch must come to unseat it; no page, B-002 measures
      f"does NOT hold TH-H2: touch {TOUCH_N} N against {w_hang:.2f} N hanging, clearance {PBC_PLAY[0] * 1000:.0f} to {PBC_PLAY[1] * 1000:.0f} um. Reason for the change of rail", down=True)
cup_y0 = P.FRONT_ROW_Y_BIN_MM - (P.TRAVEL_Y_MM - P.PITCH_Y_MM) / 2              # 38.5
cup_y1 = P.REAR_ROW_Y_BIN_MM + (P.TRAVEL_Y_MM - P.PITCH_Y_MM) / 2               # 155.5
rail_need = cup_y1 - cup_y0 + RG_BLOCK_L
check("reach: 150 mm rail covers the carriage over the whole travel (mm)", RG_RAIL_L, rail_need, RG_RAIL_L >= rail_need,
      f"{RG_RAIL_L - rail_need:.1f} spare; a longer carriage needs a longer rail")
RAIL_ON_FLAT = 3.0              # mm [assumed design value] the rail's front end from the flat's (T-0391; 3.5, the middle of its spare, until T-0408)
rail_y0 = BEAM_TIP_Y + RAIL_ON_FLAT                             # 21.5: the block "T-0391" holds it past the carriage's ends as the beam slides
check("reach: rail's front end behind the beam-tip line", rail_y0, BEAM_TIP_Y, rail_y0 >= BEAM_TIP_Y - 1e-9)
check("reach: rail's rear end in front of the root block's front", rail_y0 + RG_RAIL_L, ROOT_Y0, rail_y0 + RG_RAIL_L <= ROOT_Y0)

# droop: flat and rail as one cantilever from the root block's front (y 180) to the tip (18.5), the head at the front row
i_flat = FLAT_W * FLAT_T ** 3 / 12
i_rail = 0.8 * RG_RAIL_W * RG_RAIL_H ** 3 / 12                 # 20 % off for the grooves [assumed]
EI_LO = E_STEEL * (i_flat + i_rail)                             # not acting together (screws slip): the lower bound, used
a_rail, a_flat = 0.8 * RG_RAIL_W * RG_RAIL_H, FLAT_W * FLAT_T
zc = (a_flat * FLAT_T / 2 - a_rail * RG_RAIL_H / 2) / (a_flat + a_rail)
EI_HI = E_STEEL * (i_flat + a_flat * (FLAT_T / 2 - zc) ** 2 + i_rail + a_rail * (RG_RAIL_H / 2 + zc) ** 2)
L_FREE = ROOT_Y0 - BEAM_TIP_Y                                    # 161.5
flat_kg = FLAT_W * FLAT_T * (FLAT_Y1 - FLAT_Y0) * 7.85e-6
q = (FLAT_W * FLAT_T * 7.85e-3 + RG_RAIL_G_MM * RG_RAIL_L / L_FREE) * g / 1000       # N/mm along the free length
w_head = (HEAD_DRAWN_KG + RG_BLOCK_KG) * g                       # T-0203: the drawn head and the carriage, 42 g


def beam_drop(y_load, y_at, ei, k_root, load=w_head):
    """Downward deflection (mm) at y_at with the head's weight at y_load: point load, own weight, root rotation."""
    a, x = ROOT_Y0 - y_load, ROOT_Y0 - y_at
    pt = load * (x ** 2 * (3 * a - x) if x <= a else a ** 2 * (3 * x - a)) / (6 * ei)
    sw = q * x ** 2 * (6 * L_FREE ** 2 - 4 * L_FREE * x + x ** 2) / (24 * ei)
    m_root = load * a + q * L_FREE ** 2 / 2
    return pt + sw + m_root / (k_root * 1000) * x


front = P.FRONT_ROW_Y_BIN_MM
droop_cup = beam_drop(front, front, EI_LO, K_ROOT)
droop_tip = beam_drop(front, BEAM_TIP_Y, EI_LO, K_ROOT)
droop_rear = beam_drop(P.REAR_ROW_Y_BIN_MM, P.REAR_ROW_Y_BIN_MM, EI_LO, K_ROOT)
check("reach: droop at the front-row cup (mm)", droop_cup, P.LID_CLEARANCE_MM, droop_cup <= P.LID_CLEARANCE_MM / 4,
      f"under a quarter of LID_CLEARANCE_MM ({P.LID_CLEARANCE_MM}); it is downward, away from the bin above")
check("reach: beam tip over the pocket walls at a pick, after droop (mm)", 1.0 - droop_tip, 0.5, 1.0 - droop_tip >= 0.5,
      "the band's underside is 1.0 mm over the walls by design (ADR-0016)")
a_front = ROOT_Y0 - front
up_touch = TOUCH_N * (a_front ** 3 / (3 * EI_LO) + a_front ** 2 / (K_ROOT * 1000))   # a touch pushes the cup up
check("reach: beam rise at a front-row touch, against the room above (mm)", up_touch, P.LID_CLEARANCE_MM, up_touch <= P.LID_CLEARANCE_MM / 4)
scatter_um = up_touch / TOUCH_N * TRIP_SCATTER_N * 1000
check("reach: touch height scatter from the beam's give (um)", scatter_um, TOUCH_SD * 1000 / 2, scatter_um <= TOUCH_SD * 1000 / 2,
      f"{up_touch / TOUCH_N * 1000:.0f} um/N x {TRIP_SCATTER_N} N; the fixed part is calibrated out. Half of TH-H2, as Amendment 2 asks of the mast")
k_min = next(k for k in range(10, 5000, 10) if 1.0 - beam_drop(front, BEAM_TIP_Y, EI_LO, k) >= 0.5)
check("reach: root block stiffness that keeps 0.5 mm over the walls (N m/rad)", k_min, K_ROOT, k_min <= K_ROOT / 2, "half the assumed figure still passes")

# the drive: a NEMA 11 beside the lift plate (cap side), shaft up, a 16T pulley in the band, an L-shaped belt loop
# The bought gantry plate, 65.5 square on a seller's sheet (source and caveat: block "T-0318"). `PLATE` stays the bridge's 65.
KP_SIDE = 65.5                  # mm the sheet's drawing; both sellers' text says 65
KP_COL = (52.6 - 12.9) / 2      # 19.85: the two columns of wheel holes, either side of the rail
KP_ROW = 20.0                   # mm the outer rows from the plate's middle; more rows at 10 and 0
mot_x0 = PLATE / 2 + GAP                                         # 34.5
mot_xc = mot_x0 + R11_SQ / 2                                     # 48.6
mot_yc = depth + GAP + R11_SQ / 2                                # 210.1: body 2 mm behind the bins' backs
pul_y1 = mot_yc + PULLEY_FLANGE_R                                # 216.6
check("reach drive: motor body behind the bins (mm)", mot_yc - R11_SQ / 2 - depth, GAP, mot_yc - R11_SQ / 2 - depth >= GAP - 1e-9)
check("reach drive: motor body clear of the lift plate (mm)", mot_x0 - KP_SIDE / 2, 1.5, mot_x0 - KP_SIDE / 2 >= 1.5,
      "0.25 less than beside a 65 mm plate; accepted, both ride the lift and never pass each other [assumed limit]")
check("reach drive: pulley in front of the top guide rail, top level (conflict 2) (mm)", MAST_Y - RAIL / 2 - pul_y1, GAP,
      MAST_Y - RAIL / 2 - pul_y1 >= GAP, "was 6.5 mm INTO the rail with a NEMA 17 pulley at y 217.5")
b_top = TOP - P.LID_CLEARANCE_MM - band                          # 183.1
face_top = b_top + R11_FACE
check("reach drive: motor face under the sockets' ledge, top level (mm)", (RAIL_Z0 - 2.0) - face_top, GAP, (RAIL_Z0 - 2.0) - face_top >= GAP)
check("reach drive: shaft top above the belt's top edge (mm)", R11_SHAFT + R11_FACE, 1.0 + BELT_W, R11_SHAFT + R11_FACE >= 1.0 + BELT_W,
      "belt runs at b + 1 to b + 7")
b_low = POCKET_FLOOR + P.CARD_THICKNESS_MM + P.HEAD_DROP_MM - 1.5   # 41.8: lowest pick on the bottom level
mot_bottom = b_low + R11_FACE - R11_LEN
check("reach drive: motor bottom in the base trough at the lowest pick", mot_bottom, -trough, mot_bottom >= -trough + GAP,
      "the trough is open from y 128 back (bin_shell.py TROUGH_Y0), over the cart plate's x only to -8")
x_last = last_col + mot_xc + PULLEY_FLANGE_R
check("reach drive: pulley clear of the cap socket's shortened front web at the last column (mm)", WEB_CAP_X0 - x_last, GAP,
      WEB_CAP_X0 - x_last >= GAP, f"web from x {WEB_CAP_X0:.0f} (was 655): needs Amendment 3")
wrap_teeth = 16 * 175 / 360
check("reach drive: teeth in mesh on the 16T pulley (about 175 degrees of wrap)", wrap_teeth, 6, wrap_teeth >= 6)
need_nm = (RAIL_DRAG_N + (HEAD_DRAWN_KG + RG_BLOCK_KG) * REACH_ACCEL / 1000.0) * PULLEY_PD / 2 / 1000
check("reach drive: torque margin at speed", R11_NM * SPEED_TORQUE / need_nm, 3.0, R11_NM * SPEED_TORQUE / need_nm >= 3.0,
      f"needs {need_nm * 1000:.1f} N mm")
rot_dist = 16 * 2.0
step = rot_dist / (200 * 16)
check("reach drive: step size against the placing budget (mm)", step, 0.75, step <= 0.75 / 20)

# the L loop's idlers (Amendment 3, C3; T-0164). x from the mast axis, y in the bin frame, z above b.
car_x = (RAIL_X - RG_BLOCK_W / 2, RAIL_X + RG_BLOCK_W / 2)          # -13 to 4
car_y_front = cup_y0 - RG_BLOCK_L / 2                              # the carriage's front edge at the front end of travel
fl_r = IDL_FL_D / 2
TIP = (12.5, BEAM_TIP_Y + fl_r + 0.25)                             # tip idler centre: the flange stays behind the beam-tip line
off = IDL_OD / 2 + BELT_T / 2                                      # idler centre to a strand's centre line
x_in, x_out = TIP[0] - off, TIP[0] + off                           # 6.81 and 18.19: the two strands along the beam
check("tip idler: flange behind the beam-tip line (mm)", TIP[1] - fl_r, BEAM_TIP_Y, TIP[1] - fl_r >= BEAM_TIP_Y)
check("tip idler against the carriage at the front of travel (mm, across x)", TIP[0] - fl_r - car_x[1], GAP,
      TIP[0] - fl_r - car_x[1] >= GAP or car_y_front - (TIP[1] + fl_r) >= GAP,
      f"they overlap along y ({car_y_front:.1f} against the flange's {TIP[1] + fl_r:.2f}), so x decides; rail at x {RAIL_X} (was -3: 0.6 mm with a 13 mm flange)")
check("tip idler: pin in the flat, from its side edge (mm)", FLAT_W / 2 - TIP[0], EDGE_MIN, FLAT_W / 2 - TIP[0] >= EDGE_MIN)
check("tip idler: pin in the flat, from its front end (mm)", TIP[1] - BEAM_TIP_Y, EDGE_MIN, TIP[1] - BEAM_TIP_Y >= EDGE_MIN)
under_flat = RG_H + RAIL_SHIM                                       # the flat's underside above b
idl_z0 = under_flat - IDL_WASHER - IDL_H                            # an idler hung from the flat: its underside above b
check("tip idler: height under the flat, nothing below b (mm)", idl_z0, 0.0, idl_z0 >= -1e-9,
      f"flat underside b + {under_flat}; spacer {IDL_WASHER}; two F623ZZ {IDL_H}; idler b + {idl_z0:.2f} to b + {idl_z0 + IDL_H:.2f}")
ch = (idl_z0 + IDL_FL_T, idl_z0 + IDL_H - IDL_FL_T)
check("tip idler: the 6 mm belt in the channel at b + 1 to b + 7 (mm)", ch[1] - ch[0], BELT_W, ch[0] <= 1.0 + 1e-9 and ch[1] >= 1.0 + BELT_W - 1e-9,
      f"channel b + {ch[0]:.1f} to b + {ch[1]:.1f}")
check("inner strand against the carriage (mm)", x_in - BELT_T / 2 - car_x[1], GAP, x_in - BELT_T / 2 - car_x[1] >= GAP)
check("inner strand against the left root column (mm)", x_in - BELT_T / 2 - ROOT_COL_L[1], GAP, x_in - BELT_T / 2 - ROOT_COL_L[1] >= GAP)
check("right root column between the strands (mm, the smaller side)", min(ROOT_COL_R[0] - (x_in + BELT_T / 2), (x_out - BELT_T / 2) - ROOT_COL_R[1]), GAP,
      min(ROOT_COL_R[0] - (x_in + BELT_T / 2), (x_out - BELT_T / 2) - ROOT_COL_R[1]) >= GAP - 1e-9)
check("outer strand inside the beam band's width (x 20) (mm)", 20.0 - (x_out + BELT_T / 2), 0.5, x_out + BELT_T / 2 <= 19.5)
# corners: the strands leave toward the drive pulley on its two tangents (y = mot_yc -+ pitch radius)
y_near, y_far = mot_yc - PULLEY_PITCH_R, mot_yc + PULLEY_PITCH_R
C_OUT = (x_out + off, y_near - off)                                 # smooth side on the belt's back, outside the loop
C_IN = (x_in + off, y_far - off)                                    # on the teeth, inside the loop
check("inner corner idler against the right root column's rear end (mm)", (C_IN[1] - fl_r) - ROOT_COL_R[2], GAP, (C_IN[1] - fl_r) - ROOT_COL_R[2] >= GAP,
      f"column now ends at y {ROOT_COL_R[2]:.0f} (was the plate face, 210, where the idler stands)")
check("outer corner idler against the right root column (mm, across x)", (C_OUT[0] - fl_r) - ROOT_COL_R[1], GAP, (C_OUT[0] - fl_r) - ROOT_COL_R[1] >= GAP)
BOSS_R = 3.0                    # mm [assumed design value] radius of the printed boss an idler stands on
check("outer corner idler: its boss behind y 196 (mm)", C_OUT[1] - BOSS_R - 196.0, 0.0, C_OUT[1] - BOSS_R >= 196.0,
      f"centre y {C_OUT[1]:.2f}; its flange reaches y {C_OUT[1] - fl_r:.2f} at b and above, which the band allows; only the boss under it, on the root block, goes below b")
check("inner corner idler against the outer strand's straight run (mm, along y)", (C_IN[1] - fl_r) - C_OUT[1], GAP, (C_IN[1] - fl_r) - C_OUT[1] >= GAP)
check("inner corner idler against the outer strand's run to the pulley (mm, across x)", C_OUT[0] - (C_IN[0] + fl_r), GAP, C_OUT[0] - (C_IN[0] + fl_r) >= GAP)
check("inner strand's run to the pulley in front of the top guide rail (mm)", MAST_Y - RAIL / 2 - (y_far + BELT_T / 2), GAP, MAST_Y - RAIL / 2 - (y_far + BELT_T / 2) >= GAP)
check("inner corner idler under the flat's rear end (mm)", under_flat - (idl_z0 + IDL_H), 0.3, under_flat - (idl_z0 + IDL_H) >= 0.3 - 1e-9,
      "it stands on a boss on the root block, behind y 196, and reaches under the flat's last 6 mm")
check("corner idlers clear of the drive pulley's flange (mm)", (mot_xc - PULLEY_FLANGE_R) - (C_OUT[0] + fl_r), GAP, (mot_xc - PULLEY_FLANGE_R) - (C_OUT[0] + fl_r) >= GAP)
idl_load = 2 * BELT_TENSION_N
check("idler: belt load against one F623ZZ's static rating", idl_load, IDL_STATIC_N, idl_load * 3 <= IDL_STATIC_N, f"x{IDL_STATIC_N / idl_load:.1f}")

# what the new parts do to the top guide force (Amendment 2) and the head-plus-beam budget
beam_kg_new = flat_kg + RG_RAIL_G_MM * RG_RAIL_L / 1000 + 0.03            # + belt, idlers, clamp [assumed]
check("reach: head plus beam under 1.1 kg (Amendment 2)", HEAD_DRAWN_KG + RG_BLOCK_KG + beam_kg_new, 1.1, HEAD_DRAWN_KG + RG_BLOCK_KG + beam_kg_new < 1.1)
mast_new = (MAST_GROUP_KG - MOTOR_KG + R11_KG) * g                       # the reach motor drops from 0.39 to 0.19 kg
guide_new = {}
for label, head_y, touch in (("rear", P.REAR_ROW_Y_BIN_MM, 0.0), ("front", P.FRONT_ROW_Y_BIN_MM, 0.0),
                             ("front touch", P.FRONT_ROW_Y_BIN_MM, TOUCH_N), ("rear touch", P.REAR_ROW_Y_BIN_MM, TOUCH_N)):
    moment = mast_new * (MAST_Y - TRACK_Y) - w_head * (TRACK_Y - head_y) - beam_kg_new * g * (TRACK_Y - beam_y) + touch * (TRACK_Y - head_y)
    guide_new[label] = moment / GUIDE_H
accel_drawn = (HEAD_DRAWN_KG + RG_BLOCK_KG) * REACH_ACCEL / 1000.0 * beam_h / GUIDE_H   # T-0203: the drawn head and carriage starting or stopping
g_lo_new = min(guide_new.values()) - accel_drawn
check("top guide force with the NEMA 11 and the new beam, smallest with acceleration (N, backward)", g_lo_new, 0.5, g_lo_new > 0.5,
      "the roller stays on the rear lip (Amendment 2, B2)")

# ---- T-0203: the reach as drawn by T-0168 against Amendment 3 ---------------------------------------------------------
# (a) The tip idler. T-0168 drew it where TIP puts it, by its flange; the belt round it reaches 0.38 mm in front of the
# beam-tip line. Accepted (T-0203): it is 2.1 mm behind the lintel, which is what the line protects. Moving TIP to the
# alternative below costs one constant here, a rebuild of beam_root.py and its lock entries.
LUG_Y0 = 5.5                    # mm [assumed design value, CL_Y below; 7.0 until T-0408] belt clamp's front, head frame, from the cup
belt_front = TIP[1] - off - BELT_T / 2                              # 18.12
TIP_ALT = (TIP[0], BEAM_TIP_Y + off + BELT_T / 2 + 0.25)            # 25.13: belt and flange both behind the line
clamp_margin = lambda tip_y: cup_y0 + LUG_Y0 - (tip_y + fl_r)       # noqa: E731  pick_head.py "clamp_behind_tip_idler_mm"
check("T-0203 tip idler: belt round it in front of the beam-tip line, accepted (mm)", BEAM_TIP_Y - belt_front, 0.5, BEAM_TIP_Y - belt_front <= 0.5,
      f"the belt's back at y {belt_front:.2f}; cad's beam band envelope already starts there (T-0168)")
check("T-0203 tip idler: belt round it behind the lintel's back (mm)", belt_front - LINTEL_Y, GAP, belt_front - LINTEL_Y >= GAP - 1e-9,
      f"lintel to y {LINTEL_Y}; if this ever fails, TIP goes to y {TIP_ALT[1]:.2f}")
check("T-0203 tip idler at y 25.13 instead: head clamp's margin (mm)", clamp_margin(TIP_ALT[1]), GAP, clamp_margin(TIP_ALT[1]) >= GAP,
      f"{clamp_margin(TIP[1]):.2f} as drawn, {clamp_margin(TIP_ALT[1]):.2f} moved: the move is free for the head; only cad's rebuild costs")
# (b) What keeps the idlers on their pins. Nothing may go below b (the head passes under the tip idler), so a clip or a
# pin's head under the idler does not fit; the belt itself fills the 6.0 mm channel between the flanges and is held in
# height by the pulley's flanges, so in service an idler cannot walk down its pin. For assembly and a slack belt the inner
# races are fixed to the pin with a drop of cylindrical retaining compound; the inner corner idler is also under the flat.
CLIP_T = 0.6                    # mm [assumed] an E-clip for a 3 mm shaft (DIN 6799 size 2.3), not looked up
check("T-0203 tip idler: room below b for a clip or a pin's head (mm)", idl_z0, CLIP_T, idl_z0 < CLIP_T,
      "does NOT fit: reason the races are bonded to the pin", down=True)
check("T-0203 idlers: the belt fills the channel between the flanges (mm of play)", (ch[1] - ch[0]) - BELT_W, 0.5, (ch[1] - ch[0]) - BELT_W <= 0.5,
      "the belt holds each idler in height in service; retaining compound holds it at assembly")

# (c) The lift plate against the cart plate. The 65.5 mm plate, its top at b - 10 (T-0168), comes down to z -33.7 at the
# lowest pick; a cart plate at z -9.5 to -6.5 that ran from y 132 to the mast's back would be in its way. The cart cannot reach the mast
# above the carriage's lowest point: the lift plate is in front of the mast, the wheels on both its sides and the back
# cover 2 mm behind it. So the bridge leaves the carriage's path: it ends 2 mm in front of the lift's foremost part there, the root block's lip;
# a web hangs from its rear edge to the foot in the trough; the foot runs back under the carriage's lowest point and
# holds the mast's lower end in a socket. Behind y 208 nothing of the cart is above the socket within x +-34.5.
LIFT_PLATE_TOP = -10.0          # mm [assumed design value] the lift plate's top below b: T-0168 (Amendment 3 said at most b - 2)
LIFT_PLATE_Y0 = 214.5           # mm the plate's front face and the root block's seat, on the kit's own spacers (T-0318; row "lift plate as bought" derives it; drawn by T-0338)
LIFT_LIP_Y0 = 210.0             # mm [assumed design value] the front of what rides the lift lower than b - 30: the root block's lip (the plate itself until T-0338; the nut arm's front is NA_Y, block T-0357)
LIFT_WHEEL_Z0 = LIFT_PLATE_TOP - KP_SIDE / 2 - KP_ROW - WHEEL_OD / 2   # -74.7: the lower lift wheels' lowest point, from b
# The bought cart plate as its seller states it (T-0286, drawn by T-0319). VXB's kit (S-024; OpenBuilds' until T-0533): a 3 mm plate, 6 mm spacers, low profile M5 x 25.
PLATE_READ_T = 3.0              # mm [verified: https://vxb.com/products/black-2020-aluminum-extrusion-v-slot-gantry-suppor, 2026-12-29, via T-0539]
KIT_SPACER = 6.0                # mm [verified: same page] two plain, two eccentric
WHEEL_HALF_STACK = 5.5          # mm wheel's middle to its bearing's outer face: two 625 bearings of 5 mm and a 1 mm shim between them [assumed: another maker's wheel, us.openbuilds.com/solid-v-wheel; VXB gives no size; B-002 step 45]
kit_z0 = -11.0 - RAIL / 2 + WHEEL_HALF_STACK + KIT_SPACER           # -9.5
KIT_PLATE_Z = (kit_z0, kit_z0 + PLATE_READ_T)                       # -9.5 to -6.5
CART_PLATE_Z = KIT_PLATE_Z      # as drawn: cad/parts/retriever_envelope.py CART_Z reads it (T-0319; was -8 to -2 for a 6 mm plate)
TRACK_WHEEL_Y1 = TRACK_Y + RAIL / 2 + WHEEL_OFF + WHEEL_OD / 2      # 196.55: the rear track wheels' back
MAST_FOOT_Z = -trough + 3.0                                         # -64
lift_low = b_low + LIFT_PLATE_TOP - KP_SIDE                         # -33.7
wheels_low = b_low + LIFT_WHEEL_Z0                                  # -32.9
BRIDGE_WEB_Y = (TRACK_WHEEL_Y1 + GAP, LIFT_LIP_Y0 - GAP)           # 198.55 to 208: the web
BRIDGE_X = (-PLATE / 2, PLATE / 2)                                  # the web, 0.25 a side narrower than the bought plate
FOOT_TOP = -35.7                # mm [assumed design value] the foot's top behind the web, under the bought 65.5 mm lift plate (C7 item 8, T-0318; drawn by T-0319, was -35.2)
WINDOW_HALF = PLATE / 2 + GAP                                       # 34.5: no cart part above FOOT_TOP behind y 208 within this
check("T-0203 cart plate as one envelope, against the lift plate at the lowest pick (mm)", lift_low - CART_PLATE_Z[1], GAP, lift_low - CART_PLATE_Z[1] < GAP,
      f"does NOT hold: the plate reaches z {lift_low:.1f} through the cart plate's z {CART_PLATE_Z[0]:.1f} to {CART_PLATE_Z[1]:.1f} at y {LIFT_PLATE_Y0:.1f} on. Reason for the bridge below", down=True)
check("T-0203 cart bridge: cart plate's rear edge and web in front of the root block's lip (mm)", LIFT_LIP_Y0 - BRIDGE_WEB_Y[1], GAP, LIFT_LIP_Y0 - BRIDGE_WEB_Y[1] >= GAP - 1e-9)
check("T-0203 cart bridge: web behind the rear track wheels (mm)", BRIDGE_WEB_Y[0] - TRACK_WHEEL_Y1, GAP, BRIDGE_WEB_Y[0] - TRACK_WHEEL_Y1 >= GAP - 1e-9)
check("T-0203 cart bridge: web thickness (mm)", BRIDGE_WEB_Y[1] - BRIDGE_WEB_Y[0], 6.0, BRIDGE_WEB_Y[1] - BRIDGE_WEB_Y[0] >= 6.0, "[assumed rule]")
check("T-0203 cart bridge: lift plate over the foot at the lowest pick (mm)", lift_low - FOOT_TOP, GAP, lift_low - FOOT_TOP >= GAP - 1e-9)
check("T-0203 cart bridge: lift wheels over the foot at the lowest pick (mm)", wheels_low - FOOT_TOP, GAP, wheels_low - FOOT_TOP >= GAP)
check("T-0203 cart bridge: the mast's lower end held in the foot (mm)", FOOT_TOP - MAST_FOOT_Z, RAIL, FOOT_TOP - MAST_FOOT_Z >= RAIL,
      f"z {MAST_FOOT_Z:.0f} to {FOOT_TOP:.1f}; at least one section's width [assumed rule], plus two M5 into the column's front slot")
check("T-0203 cart bridge: root block's body over the cart plate at the lowest pick (mm)", b_low - 30.0 - CART_PLATE_Z[1], GAP, b_low - 30.0 - CART_PLATE_Z[1] >= GAP,
      "its underside is b - 30 (cad beam_root.py ROOT_Z0), the lowest thing in front of y 210; the lip behind y 210 goes down past the web")
check("T-0203 cart bridge: reach motor beside the web (mm, x)", mot_x0 - BRIDGE_X[1], GAP, mot_x0 - BRIDGE_X[1] >= GAP - 1e-9,
      f"it comes down to z {mot_bottom:.1f}, beside it; the track motor's mount passes under it (ADR-0027: z -46 to -42)")
check("T-0319 reach motor beside the bought cart plate's rear corner at the lowest pick (mm, x)", mot_x0 - KP_SIDE / 2, 1.5, mot_x0 - KP_SIDE / 2 >= 1.5,
      "0.25 less than beside a 65 mm plate; accepted with the shelf's (C7 item 8): the lift stands on this plate, so nothing between them runs loose [assumed limit]")
check("T-0203 cart bridge: the window's edge on the tower side is the lift motor's side (mm, x)", -WINDOW_HALF - (-half + MOTOR_SQ), 0.0,
      abs(-WINDOW_HALF - (-half + MOTOR_SQ)) < 0.05, "cart parts both; nothing of the cart is added between them")

# (d) Where the reach motor's mount sits. The NEMA 11's face holes are on top, round the pilot, under the pulley's hub. A
# 4 mm plate lies on the face; it reaches toward the mast in front of the lift plate (which stands to b - 10 at x <= 32.75)
# and laps onto an extension of the root block (x 28 to 32.5), so the belt's pull closes through one printed assembly:
# pulley, motor, mount, root block, corner idlers. Screws countersunk: the top level leaves no room for heads.
MOUNT_T = 4.5                   # mm [assumed design value] printed PETG plate (4.0 in T-0203; 4.5 by T-0246 for the pilot recess)
MOUNT_X1, MOUNT_Y1 = 64.2, 225.7   # mm [assumed design value] the plate's far side and back edge (T-0246: 1.5 mm past the motor's
                                # flange, so the back pair's countersunk heads keep an edge)
MOUNT_LAP = (28.0, 32.5, 196.0, LIFT_LIP_Y0 - 0.5)   # mm [assumed design value] x0, x1, y0, y1 of the lap on the root block's extension
                                # (x 28 is the drawn block's side, beam_root.py ROOT_X; y 196 its front)
MOUNT_NOTCH = (33.75, LIFT_PLATE_Y0 - 1.0, LIFT_PLATE_Y0 + 3.0 + 1.0)   # mm [assumed design value] x, y0, y1 of a notch in the plate's inner edge (x 32.5): the
                                # bought lift plate's corner stands to x 32.75 and b - 10, between the mount's b - 12 and b - 7.5 (T-0338); 1.0 mm all round
R11_HOLE = 23.0                 # mm [assumed: cad/bought/nema11.py] M2.5 face holes on a 23 mm square
R11_PILOT_D = 22.0              # mm [assumed: cad/bought/nema11.py] pilot boss on the face
HEAD_M25_SHCS = 2.5             # mm ISO 4762 M2.5 socket head height [verified: https://accu-components.com/us/metric-cap-head-screws/3804-SSCF-M2-5-6-A2, 2026-12-13] "2.5 mm"
HUB_BOTTOM = 1.0 - 1.0 - 3.0    # b - 3: teeth from b + 1, flange 1 and hub 3 mm under them [assumed: cad/bought/gt2_16t.py]
mount_top = R11_FACE + MOUNT_T                                      # b - 8
check("T-0203 reach motor mount: plate's top under the sockets' ledge, top level (mm)", (RAIL_Z0 - 2.0) - (face_top + MOUNT_T), GAP,
      (RAIL_Z0 - 2.0) - (face_top + MOUNT_T) >= GAP - 1e-9, f"{(RAIL_Z0 - 2.0) - (face_top + MOUNT_T):.1f} of the face's {(RAIL_Z0 - 2.0) - face_top:.1f}; the motor reaches under the cap socket at the last column")
check("T-0203 reach motor mount: a socket-head M2.5 on it, under the ledge (mm)", (RAIL_Z0 - 2.0) - (face_top + MOUNT_T + HEAD_M25_SHCS), GAP,
      (RAIL_Z0 - 2.0) - (face_top + MOUNT_T + HEAD_M25_SHCS) < GAP, "does NOT fit: reason the back pair of face screws, under the ledge, are countersunk, flush (T-0246: the front pair are not under it)", down=True)
check("T-0203 reach motor mount: under the pulley's hub (mm)", HUB_BOTTOM - mount_top, GAP, HUB_BOTTOM - mount_top >= GAP - 1e-9)
check("T-0203 reach motor mount: the lap in front of the lift plate's face (mm, y)", LIFT_PLATE_Y0 - MOUNT_LAP[3], 0.0, LIFT_PLATE_Y0 - MOUNT_LAP[3] > 0.0,
      f"the plate stands to b{LIFT_PLATE_TOP:+.0f} and the mount is b{R11_FACE:+.0f} to b{mount_top:+.1f}: they share height, so the flange stays in front of it")
check("T-0338 reach motor mount: its inner edge at the lift plate's corner, without a notch (mm, x)", MOUNT_LAP[1] - KP_SIDE / 2, 0.0, MOUNT_LAP[1] - KP_SIDE / 2 < 0.0,
      "does NOT fit: the bought plate is 0.25 a side wider than the 65 mm the mount was drawn beside. Reason for the notch", down=True)
check("T-0338 reach motor mount: notch clear of the lift plate's corner (mm)", min(MOUNT_NOTCH[0] - KP_SIDE / 2, LIFT_PLATE_Y0 - MOUNT_NOTCH[1]), 0.5,
      min(MOUNT_NOTCH[0] - KP_SIDE / 2, LIFT_PLATE_Y0 - MOUNT_NOTCH[1]) >= 0.5, "both ride the lift; the root block sets them together [assumed limit]")
check("T-0203 reach motor mount: the mount's flange (T-0246; was the root block's extension) beside the motor (mm, x)", mot_x0 - MOUNT_LAP[1], GAP, mot_x0 - MOUNT_LAP[1] >= GAP - 1e-9)
check("T-0203 reach motor mount: lap clear of the outer corner idler's pin (mm, x)", MOUNT_LAP[0] - (C_OUT[0] + IDL_BORE / 2), 0.5,
      MOUNT_LAP[0] - (C_OUT[0] + IDL_BORE / 2) >= 0.5, "the corner pins end at b - 8, inside the root block")
mount_mpa = 2 * BELT_TENSION_N * ((1.0 + BELT_W / 2) - (R11_FACE + MOUNT_T / 2)) / ((MOUNT_Y1 - 196.0 - (MOUNT_NOTCH[2] - MOUNT_NOTCH[1])) * MOUNT_T ** 2 / 6)   # T-0246: the plate's width there, less T-0338's notch
check("T-0203 reach motor mount: bending where it leaves the lap, both strands' pull (MPa)", mount_mpa, 10.0, mount_mpa <= 10.0,
      f"{2 * BELT_TENSION_N:.0f} N at b + 4, {1.0 + BELT_W / 2 - (R11_FACE + MOUNT_T / 2):.2f} mm over the plate's middle, across its {MOUNT_Y1 - 196.0:.1f} mm less the {MOUNT_NOTCH[2] - MOUNT_NOTCH[1]:.0f} mm notch; "
      f"PLA or PETG, sustained [assumed limit]. Across the pilot recess and through the joint: block T-0246")
mount_holes = [(round(mot_xc + sx * R11_HOLE / 2, 2), round(mot_yc + sy * R11_HOLE / 2, 2)) for sx in (-1, 1) for sy in (-1, 1)]
check("T-0203 reach motor mount: a face hole's edge distance to the plate's edge (mm)", R11_SQ / 2 - R11_HOLE / 2 - 2.7 / 2, 1.0,
      R11_SQ / 2 - R11_HOLE / 2 - 2.7 / 2 >= 1.0, "M2.5 clearance 2.7 [assumed]")

print()
for name, value, limit, verdict, note in rows[_rows_13:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
print(f"reach guide: MGN7H rail {RG_RAIL_L:.0f} mm at x {RAIL_X} (y {rail_y0:.1f} to {rail_y0 + RG_RAIL_L:.1f}) on a {RAIL_SHIM} mm shim under a {FLAT_T:.3f} x {FLAT_W} mm steel flat "
      f"(y {FLAT_Y0} to {FLAT_Y1:.0f}, {flat_kg * 1000:.0f} g), root block from y {ROOT_Y0:.0f}; band {RG_H} + {RAIL_SHIM} + {FLAT_T:.3f} + tube {TUBE_OD} = {stack:.2f} mm")
print(f"idlers (2 x F623ZZ each): tip at x {TIP[0]}, y {TIP[1]:.2f}; corners at ({C_IN[0]:.2f}, {C_IN[1]:.2f}) on the teeth and ({C_OUT[0]:.2f}, {C_OUT[1]:.2f}) on the back; "
      f"strands at x {x_in:.2f} and {x_out:.2f}; right root column x {ROOT_COL_R[0]} to {ROOT_COL_R[1]}, y 180 to {ROOT_COL_R[2]:.0f}; left x {ROOT_COL_L[0]} to {ROOT_COL_L[1]}")
print(f"droop, head at the front row: cup {droop_cup:.3f} mm, beam tip {droop_tip:.3f} mm; head at the rear row: cup {droop_rear:.3f} mm "
      f"(EI {EI_LO / 1e6:.0f} to {EI_HI / 1e6:.0f} N m2, lower used; root {K_ROOT:.0f} N m/rad [assumed], breaks below {k_min}); "
      f"front-row touch of {TOUCH_N} N lifts the cup {up_touch * 1000:.0f} um; rows differ by {(droop_cup - droop_rear) * 1000:.0f} um (taken out by touch calibration)")
print(f"reach drive: NEMA 11 at x +{mot_xc:.1f}, y {mot_yc:.1f}, face b{R11_FACE:+.0f}; 16T pulley to y {pul_y1:.1f} ({MAST_Y - RAIL / 2 - pul_y1:.1f} mm from the top rail); "
      f"rotation_distance {rot_dist:.0f}; torque need {need_nm * 1000:.1f} N mm of {R11_NM * 1000:.0f}; motor bottom at z {mot_bottom:.1f} at the lowest pick")
print(f"top guide force with it: {min(guide_new.values()):.2f} to {max(guide_new.values()):.2f} N (was {g_lo:.2f} to {g_hi:.2f}); head plus beam {HEAD_DRAWN_KG + RG_BLOCK_KG + beam_kg_new:.2f} kg")
print(f"T-0203 cart bridge: cart plate x +-{KP_SIDE / 2}, y {TRACK_Y - KP_SIDE / 2:.2f} to {TRACK_Y + KP_SIDE / 2:.2f}, z {CART_PLATE_Z[0]:.1f} to {CART_PLATE_Z[1]:.1f}; "
      f"web y {BRIDGE_WEB_Y[0]:.2f} to {BRIDGE_WEB_Y[1]:.1f}, z {MAST_FOOT_Z:.0f} up; foot y {BRIDGE_WEB_Y[0]:.2f} to {MAST_Y + RAIL / 2:.0f}, z {MAST_FOOT_Z:.0f} to {FOOT_TOP:.1f}, "
      f"holding the mast's lowest {FOOT_TOP - MAST_FOOT_Z:.1f} mm; nothing of the cart above z {FOOT_TOP:.1f} behind y {BRIDGE_WEB_Y[1]:.0f} within x +-{WINDOW_HALF}; lift plate down to z {lift_low:.1f}")
print(f"T-0203 reach motor mount, as T-0246 corrects it: {MOUNT_T} mm plate on the NEMA 11's face, b{R11_FACE:+.0f} to b{mount_top:+.1f}; outline x {MOUNT_LAP[0]} to {MOUNT_X1}, "
      f"y {mot_yc - R11_SQ / 2:.1f} to {MOUNT_Y1} for x >= {MOUNT_LAP[1]}, y {MOUNT_LAP[2]:.0f} to {MOUNT_LAP[3]:.1f} for x < {MOUNT_LAP[1]}; "
      f"face holes at {mount_holes}; the flange and the recess: block T-0246 below")
print(f"T-0203 tip idler: drawn at y {TIP[1]:.2f}, belt to y {belt_front:.2f} ({BEAM_TIP_Y - belt_front:.2f} past the tip line, {belt_front - LINTEL_Y:.2f} from the lintel), accepted; "
      f"races fixed to the pins with retaining compound")

# ---- T-0069 (Amendment 4), re-placed by T-0165: what holds a tray shut and tells the service it is shut; the lift's home switch
# Frame: the input/output bin's own (cad/parts/bin_shell.py): x across the bin, y from the front of the pocket block
# (front face at -3), z up from the bin's underside. Tray centres at x 36, 108, 180. Copied here, not imported, because
# this script does not build CAD; each carries its source. T-0165 answers the four review points on Amendment 4 (R-20261205-2131):
# the switch case hung under the lintel 0.5 mm over a held card; the lip's seat went through a 3.0 mm lip; the bin's seat
# broke out of the neck; the Z home switch had no adjustment. Rows marked "does NOT hold" keep the rejected placements.
_rows_from = len(rows)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lanes" / "cad"))
import magnet_pull as MP  # noqa: E402  [the cover pairs' model, calibrated to the seller's 10.1 N; needs numpy]
_mp_scale = MP.table()[1]


def pair_n(gap_mm):
    """Pull of one 6 x 3 mm N48 pair at this face-to-face gap [derived: lanes/cad/magnet_pull.py]."""
    return MP.pair_pull(gap_mm) * _mp_scale


IO_SHELL = 3.0                  # mm front wall [cad: bin_shell.py SHELL]
OPEN_TOP = 41.4                 # mm top of a tray's face opening: FACE_TOP + 0.3 [cad: bin_shell.py]
NECK_TOP_IO, HOLLOW_Z0 = 45.1, 48.1   # mm underside of the lintel at its neck; where its hollow starts at y = 0 [cad: bin_shell.py]
MOUTH_Y_IO, LINTEL_Y_IO = 0.85, 16.0  # mm the neck is solid to y 0.85 below z 45.1; the lintel's 45 degree underside runs from there to y 16 [cad: bin_shell.py]
LINTEL_SKIN_IO = 1.6            # mm the lintel's wall [cad: bin_shell.py LINTEL_SKIN]; used as the least plastic round a pocket in it
IO_SOLID_TO = 70.0              # mm [assumed design value, T-0165] in the input/output bin the lintel's hollow starts here, not at 48.1:
                                # the lintel is solid up to z 70 over the whole bin, so the magnet and switch seats sit in plastic
BAY_HALF_IO, PX_IO = 35.15, 72.0  # mm half a tray bay, pocket pitch [cad: bin_shell.py]
MAG_SEAT = (6.1, 3.1)           # mm magnet seat across and deep [cad: bin_shell.py SEAT_D, SEAT_T]
MAG_T = 3.0                     # mm magnet thickness [verified: apexmagnets.com via bin_shell.py MAG_T]
MIN_FLOOR = 0.6                 # mm [assumed] least plastic left behind a blind seat: two 0.4 mm nozzle lines squeezed; B-003 coupon
TRAY_MAG_Z = 47.0               # mm [assumed design value] the pair's axis, above the opening
FLANGE_T_OLD = 3.0              # mm Amendment 4's lip
FLANGE_T = 4.0                  # mm [assumed design value, T-0165] the lip's thickness in front of the bin face (y -7 to -3)
FLANGE_TOP = 67.0               # mm [assumed design value, T-0165] its top edge (was 54): it covers the switch's window
FRICTION_TRAY = FRICTION
SW = (12.8, 6.5, 5.8)           # mm D2F case: along x, along y (lever side toward -y), up z [verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-05, "12.8x6.5x5.8", via cad/bought/d2f.py]
# The D2F-01FL as read off Omron's drawing (T-0151 and its review, T-0228): OP and FP are heights of the lever's actuating
# point A, which is its tip, above the mounting holes' centre line; the holes sit 1.5 mm above the case's base, so that
# datum is 1.75 mm from the case's mid-height toward the lugs and the case's lever face is 5.0 mm above it.
D2F_SHEET = "https://www.farnell.com/datasheets/659393.pdf"   # Omron Cat. No. B036-E1-08, rendered on a CI runner (branch datasheets/latest)
SW_OP, SW_OP_TOL, SW_OT, SW_FP = 6.8, 1.5, 0.55, 10.0   # mm, A above the holes' line [verified: https://www.farnell.com/datasheets/659393.pdf, p. 5 "Hinge Lever Models" table, 2026-12-10]
SW_MD_MAX = 0.5                 # mm movement differential, at most [verified: https://www.farnell.com/datasheets/659393.pdf, p. 5 hinge lever "MD max. 0.5 mm", 2026-12-10]
SW_OF_MAX, SW_RF_MIN = 0.25, 0.02   # N operating force at most, release force at least, D2F-01FL [verified: https://www.farnell.com/datasheets/659393.pdf, p. 5 "OF max. 0.25 N", "RF min. 0.02 N", 2026-12-10]
SW_DATUM = 1.5 - SW[1] / 2      # mm, -1.75: the holes' line from the case's mid-height (toward the lugs) [verified: https://www.farnell.com/datasheets/659393.pdf, p. 4-5 "1.5" under the holes, case 6.5, 2026-12-10]
SW_TOP = SW[1] / 2 - SW_DATUM   # 5.0 mm: the case's lever face above the holes' line [derived: SW, SW_DATUM]
SW_A = (SW[0] - 6.5) / 2 + 10.8 # 13.95 mm: A level from the case's hinge end, 1.15 past its far end [verified: https://www.farnell.com/datasheets/659393.pdf, p. 5 "(10.8)" from the hinge-end hole, holes 6.5 apart, 2026-12-10]
SW_LEVER_W = 3.0                # mm [verified: https://www.farnell.com/datasheets/659393.pdf, p. 5 "3" across the lever, 2026-12-09, via cad/bought/d2f.py LEVER_W]
SW_MD = 1.0                     # mm [assumed design value] room left past the latest trip for the lever to release: twice MD max (0.5)
TRIP_OUT = 0.25                 # mm the tray is out when the switch opens [assumed design value]; TH-Y4 asks under 0.5
CARD_EDGE_Y = 2.6               # mm furthest forward a held card's edge comes [cad: bin_shell.py CARD_Y_MIN]
CARD_TOP_Z = 43.1               # mm a travelling card's top: wall 40.81 + 2.0 + 0.3 [cad: bin_shell.py NECK_TOP - 2.0]
PLUG_IN = -1.5                  # mm [assumed design value] inner face of the plug that closes the switch's window; the lever rests on it
NOSE = (2.0, 6.0)               # mm M2 x 6 cup-point grub screw: the nose, threaded through the lip and a boss [assumed design value]
MIN_THREAD = 2.0                # mm [assumed] least thread engaged in printed plastic (one diameter)
CLR = 0.2                       # mm pocket clearance round a bought part [assumed, finding T-0013 range]
TRAY_KG_FULL = P.TRAY_LOADED_KG


def slope_z(y):
    """Underside of the input/output bin's lintel at y: the neck to y 0.85, then 45 degrees up to the lintel's back."""
    return NECK_TOP_IO if y <= MOUTH_Y_IO else NECK_TOP_IO + (y - MOUTH_Y_IO)


def to_card(y0, y1, z0, z1):
    """Least distance from a box (y0..y1, z0..z1) to where a held card can be (y >= 2.6, z <= 43.1)."""
    dy, dz = max(0.0, CARD_EDGE_Y - y1), max(0.0, z0 - CARD_TOP_Z)
    return math.hypot(dy, dz)


# the review's placement (Amendment 4 as merged): the case under the lintel, over the card's path
old_case = (7.0 - SW[1] / 2, 7.0 + SW[1] / 2, 43.6, 43.6 + SW[2])
check("seated switch, Amendment 4 as merged: case to a held card (mm)", to_card(*old_case), GAP, to_card(*old_case) < GAP,
      "does NOT hold (review of #155): the case hung under the lintel; only its nose was checked. Reason for the move", down=True)
check("tray magnet, Amendment 4 as merged: lip seat depth against the 3.0 mm lip (mm)", MAG_SEAT[1], FLANGE_T_OLD, MAG_SEAT[1] > FLANGE_T_OLD,
      "does NOT hold: a through hole. Reason for the 4 mm lip", down=True)

# the magnet pair: both seats open outward, each with a floor
lip_floor = FLANGE_T - MAG_SEAT[1]                                   # seat opened from the lip's front face; its floor is the skin against the bin
bin_seat_end = -IO_SHELL + MAG_SEAT[1]                               # 0.1: seat opened from the bin's front face
bin_floor = MOUTH_Y_IO - bin_seat_end                                # least behind it: the neck, at the seat's lowest edge (z 43.95, under 45.1)
gap_mag = lip_floor + (MAG_SEAT[1] - MAG_T)                          # lip skin + the bin magnet's 0.1 recess
pull = pair_n(gap_mag)
pull_home = pair_n(gap_mag + 2.0)
check("tray magnet seat: wall over the opening (mm)", TRAY_MAG_Z - MAG_SEAT[0] / 2 - OPEN_TOP, 1.5, TRAY_MAG_Z - MAG_SEAT[0] / 2 - OPEN_TOP >= 1.5)
check("tray magnet seat in the lip: floor left (mm)", lip_floor, MIN_FLOOR, lip_floor >= MIN_FLOOR,
      f"opened from the lip's front face, {FLANGE_T} mm lip; the pull presses the magnet onto its floor")
check("tray magnet seat in the bin: floor left at its lowest edge (mm)", bin_floor, MIN_FLOOR, bin_floor >= MIN_FLOOR,
      f"opened from the bin face, ends at y {bin_seat_end:.1f}; below z {NECK_TOP_IO} the neck is solid to y {MOUTH_Y_IO}")
check("tray magnet seat in the bin: under the closed hollow (mm)", IO_SOLID_TO - (TRAY_MAG_Z + MAG_SEAT[0] / 2), LINTEL_SKIN_IO,
      IO_SOLID_TO - (TRAY_MAG_Z + MAG_SEAT[0] / 2) >= LINTEL_SKIN_IO, f"with the hollow at z {HOLLOW_Z0} the seat's top half opened into it")
check("tray magnet seats: gap between the two magnet faces (mm)", gap_mag, 1.0, abs(gap_mag - 1.0) < 1e-9, "0.9 lip skin + 0.1 recess: the gap Amendment 4 chose")
check("tray hold: pair pull against a full tray's weight along the slide (x)", pull / (TRAY_KG_FULL * g), 1.5, pull / (TRAY_KG_FULL * g) >= 1.5,
      f"{pull:.2f} N at {gap_mag:.1f} mm [derived: magnet_pull.py]; nothing pushes the tray out but a hand")
check("tray hold: pull-out force by a finger on the lip (N)", pull + FRICTION_TRAY * TRAY_KG_FULL * g, 10.0, pull + FRICTION_TRAY * TRAY_KG_FULL * g <= 10.0,
      "about 600 g [assumed comfortable limit 1 kg]")
check("tray hold: draws a tray home from 2 mm out (N)", pull_home, FRICTION_TRAY * TRAY_KG_FULL * g, pull_home > FRICTION_TRAY * TRAY_KG_FULL * g,
      f"pair at {gap_mag + 2.0:.1f} mm [derived: magnet_pull.py]")

# the seated switch: in the lintel, above its 45 degree underside, lever toward the bin face, fixed; the nose on the tray is adjusted.
# T-0182 drew it and closed the four points the review of T-0165 left (R-20261206-0448): the lugs and their wires (1), the
# nose's place along x (2), a lever resting over the plug's hole (3); point (4), the tube loop over the tip idler's pin, is
# in the Z home rows below. What moved: the case 1.0 mm up (room under the lugs), the nose 3.5 mm in from the lever's tip
# (the tip rests on solid plug), the boss 3.6 across in a 4.4 hole (the tray's side play). Rows marked "T-0165 as placed"
# keep the placements that do not hold.
SW_LEVER_L = 12.8               # mm hinge to tip [verified: https://www.farnell.com/datasheets/659393.pdf, p. 5 "12.8" laid along the lever, 2026-12-09, via d2f.py LEVER_L]
# The lever's hinge as drawn (T-0254, cad/bought/d2f.py HINGE_UP, HINGE_IN; a cad test holds the two files equal). No page places
# it: from 1.25 up a hinge 0.5 mm off either way, in or up, still seats (the sweep below breaks under 0.64 up), and the place
# in follows from a straight 12.8 mm lever reaching A, 13.95 from the case's hinge end, at OP nominal. T-0182 drew 1.0 in, 0.5 up.
SW_HINGE_UP = 1.25              # mm over the case's lever face [assumed: cad/bought/d2f.py HINGE_UP]
SW_HINGE_IN = SW_A - math.sqrt(SW_LEVER_L ** 2 - (SW_TOP + SW_HINGE_UP - SW_OP) ** 2)   # 1.162 mm in from the hinge end [derived from verified + assumed]
SW_LUG_L, SW_LUG_W, SW_LUG_T = 0.9, 1.6, 0.4   # mm compact solder lug (S-015 is the -D): below the case, across, thick [verified: https://www.farnell.com/datasheets/659393.pdf, p. 4 "Compact Solder Terminals", 2026-12-10]
SW_LUG_PITCH = 5.08             # mm [verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-05]
# T-0182 placed the case, plug, boss and nose from a 10.8 mm lever and 3.5 mm lugs, before the drawing was read. T-0254 keeps
# that placement as design values (PRESS_AT, LUG_ROOM, BOSS_END below) and draws the read lever in it ("with the read D2F").
LUG_RAISE = 1.0                 # mm [assumed design value, T-0182] the case stands this much above the least T-0165 found, so its lugs clear the slope
LUG_SKIN = 1.2                  # mm [assumed] least plastic round the lug shaft: three 0.4 mm lines; the lintel's 1.6 is kept everywhere else
LUG_BELOW = 0.3                 # mm [assumed design value] the shaft's floor under the lugs: the wires leave upward, the solder sits on the lugs' faces
PRESS_IN = 3.5                  # mm [assumed design value, T-0182] the nose presses the lever this far in from its tip, so the tip rests on solid plug
PRESS_AT = 1.0 + 10.8 - PRESS_IN   # 8.3 mm [assumed design value, T-0182] the nose, boss and plug's hole from the case's inner end:
                                   # 3.5 in from the tip of the 10.8 mm lever T-0182 drew from a hinge 1.0 in (T-0165 put it at that tip)
LUG_ROOM = 3.5                  # mm [assumed design value, T-0182] the lug shaft's room behind the case (drawn for 3.5 mm lugs; the read
                                # compact lugs are 0.9, so it holds them, their solder and the wires' bend)
BOSS_END = 0.03                 # mm [assumed design value, T-0182] where the nose's boss ends (y), 0.5 short of T-0182's lever at its nearest
                                # setting (0.028 as derived from the 10.8 mm lever; T-0254 fixed it, rounded, when that lever was retired)
BOSS_D = 3.6                    # mm [assumed design value, T-0182] boss round the M2 tapping hole (1.6 [assumed]): 1.0 mm wall
TRAY_PLAY = 0.3                 # mm the tray's play each side in its bay [cad: bin_shell.py TRAY_SIDE]
PLUG_HOLE = BOSS_D + 2 * (TRAY_PLAY + 0.1)   # 4.4: the boss enters with the tray anywhere in its play, 0.1 to spare
PLUG_RIM = 0.8                  # mm [assumed] least plastic left round the plug's hole: two lines

sw_yc = PLUG_IN + SW_MD + SW_OP + SW_OP_TOL                          # 7.8: the latest trip still leaves SW_MD to the plug
case_y0, case_y1 = sw_yc - SW[1] / 2, sw_yc + SW[1] / 2              # 4.55 to 11.05
pocket_y1 = case_y1 + CLR
sw_z0_least = math.ceil((slope_z(pocket_y1) + CLR + LINTEL_SKIN_IO * math.sqrt(2)) * 10) / 10   # T-0165's: rear-bottom corner a skin above the slope
sw_z0 = sw_z0_least + LUG_RAISE                                      # 59.0
sw_z1 = sw_z0 + SW[2]
sw_zc = (sw_z0 + sw_z1) / 2                                          # the case's mid height: lever and lugs are centred on it
win = (sw_z0 - CLR, sw_z1 + CLR)                                     # the window in the bin face the case goes in by, closed by the plug
sw_x0 = BAY_HALF_IO - 3.0 - SW[0]                                    # the case's inner end from the tray centre: 19.35
pocket_x = (sw_x0 - CLR, sw_x0 + SW[0] + CLR)                        # 19.15 to 32.35: pocket, window and plug across x
hinge_x, hinge_y = sw_x0 + SW_HINGE_IN, case_y0 - SW_HINGE_UP        # 20.51, 3.30: the lever's hinge (T-0254; T-0182 drew 20.35, 4.05)
t0165_tip_x = sw_x0 + 1.0 + 10.8                                     # 31.15: the tip of the 10.8 mm lever, where T-0165 put the nose (rows below)
press_x = sw_x0 + PRESS_AT                                           # 27.65: the nose, the boss and the plug's hole
boss_end = BOSS_END                                                  # the boss's end; the read lever's rows below hold it 0.5 clear
check("seated switch: case to a held card (mm)", to_card(case_y0, case_y1, sw_z0, sw_z1), GAP, to_card(case_y0, case_y1, sw_z0, sw_z1) >= GAP,
      f"case y {case_y0:.2f} to {case_y1:.2f}, z {sw_z0:.1f} to {sw_z1:.1f}: in the lintel, nothing under its underside")
check("seated switch: pocket, lever space and plug to a held card (mm)", to_card(PLUG_IN, pocket_y1, win[0], win[1]), GAP,
      to_card(PLUG_IN, pocket_y1, win[0], win[1]) >= GAP)
corner = (pocket_y1, sw_z0 - CLR)
skin = (corner[1] - slope_z(corner[0])) / math.sqrt(2)
check("seated switch: plastic between the pocket and the lintel's underside (mm)", skin, LINTEL_SKIN_IO, skin >= LINTEL_SKIN_IO - 1e-9,
      "square to the 45 degree slope, at the pocket's rear-bottom corner")
check("seated switch: pocket under the closed hollow (mm)", IO_SOLID_TO - win[1], LINTEL_SKIN_IO, IO_SOLID_TO - win[1] >= LINTEL_SKIN_IO)
check("seated switch: pocket inside the lintel, in front of the beam tip (mm)", LINTEL_Y_IO - pocket_y1, LINTEL_SKIN_IO,
      LINTEL_Y_IO - pocket_y1 >= LINTEL_SKIN_IO and pocket_y1 < BEAM_TIP_Y, "the lugs go back into their shaft, the wires up it into the hollow at z 70")
# review point (1): the lugs, and the wires' way out
lug_y1 = case_y1 + LUG_ROOM                                          # 14.55: the shaft's room (the read lugs end at case_y1 + 0.9)
shaft = (lug_y1 + CLR, sw_zc - SW_LUG_W / 2 - LUG_BELOW)             # the shaft's back face and floor: y 14.75, z 60.8
shaft_x = SW_LUG_PITCH + 0.2 + CLR + 0.1                             # half its width: the outer lugs (0.4 thick [assumed]) and 0.3 each side
lug_skin_back = LINTEL_Y_IO - shaft[0]
lug_skin_slope = (shaft[1] - slope_z(shaft[0])) / math.sqrt(2)
old_lug_bottom = sw_z0_least + SW[2] / 2 - SW_LUG_W / 2   # the lugs' 1.6 across z
check("seated switch, T-0165 as placed: the lugs' underside to the lintel's slope (mm)", (old_lug_bottom - slope_z(lug_y1)) / math.sqrt(2), LUG_SKIN,
      (old_lug_bottom - slope_z(lug_y1)) / math.sqrt(2) < LUG_SKIN, "does NOT hold (review point 1): 0.9 mm under bare lugs, less with solder. Reason the case is 1.0 mm higher", down=True)
check("seated switch: lug shaft to the lintel's back face (mm)", lug_skin_back, LUG_SKIN, lug_skin_back >= LUG_SKIN - 1e-9,
      f"room for lugs to y {lug_y1:.2f} ({LUG_ROOM} behind the case; the read lugs are {SW_LUG_L}); shaft to y {shaft[0]:.2f}; the beam tip is {BEAM_TIP_Y - LINTEL_Y_IO:.1f} mm further back")
check("seated switch: lug shaft's floor to the lintel's slope (mm)", lug_skin_slope, LUG_SKIN, lug_skin_slope >= LUG_SKIN - 1e-9,
      f"floor z {shaft[1]:.1f} at y {shaft[0]:.2f}, square to the slope")
check("seated switch: lug shaft opens into the hollow (wires' way out, mm of rise)", IO_SOLID_TO - shaft[1], 0.0, IO_SOLID_TO > shaft[1],
      f"x centre + {sw_x0 + SW[0] / 2 - shaft_x:.2f} to + {sw_x0 + SW[0] / 2 + shaft_x:.2f}, y {pocket_y1:.2f} to {shaft[0]:.2f}, z {shaft[1]:.1f} up to {IO_SOLID_TO:.0f}")
check("seated switch: case bears on the pocket's back face under the shaft (mm of case face)", shaft[1] - sw_z0, 1.0, shaft[1] - sw_z0 >= 1.0,
      "the lever's push holds the case back; the full length bears there, and 0.8 mm at each end beside the shaft")
check("seated switch and magnet side by side on one tray (mm)", sw_x0 - CLR - MAG_SEAT[0] / 2, 3.0, sw_x0 - CLR - MAG_SEAT[0] / 2 >= 3.0)
check("seated switch: lip covers its window, top edge over it (mm)", FLANGE_TOP - win[1], 2.0, FLANGE_TOP - win[1] >= 2.0 - 1e-9,
      f"window z {win[0]:.1f} to {win[1]:.1f}; lip to z {FLANGE_TOP:.0f} (was 54)")
# the window and plug as cad draws them for the read lever (bin_shell._switch_room(), T-0151): to A's reach plus the clearance
pocket_x_rd = (pocket_x[0], sw_x0 + max(SW_HINGE_IN + SW_LEVER_L, SW_A) + CLR)   # 19.15 to 33.5 [derived: SW_A, SW_LEVER_L]
LIP_COVER = TRAY_PLAY + 1.0     # mm [assumed design value, T-0228] the lip hides the window's edge with the tray at either side of its play
check("seated switch, T-0182's window: lip covers it across x (mm)", (BAY_HALF_IO - 0.3) - pocket_x[1], 2.0, (BAY_HALF_IO - 0.3) - pocket_x[1] >= 2.0 - 1e-9,
      f"window to x + {pocket_x[1]:.2f}: too short for the read lever, whose tip A reaches + {sw_x0 + SW_A:.2f}; cad widened it")
check("seated switch: lip covers the read lever's window across x (mm)", (BAY_HALF_IO - 0.3) - pocket_x_rd[1], LIP_COVER,
      (BAY_HALF_IO - 0.3) - pocket_x_rd[1] >= LIP_COVER - 1e-9, f"window x + {pocket_x_rd[0]:.2f} to + {pocket_x_rd[1]:.2f} (was asked 2.0 [assumed]: T-0228 judgment call)")
# review points (2) and (3): where along x the nose presses, and what the lever rests on
check("seated switch, T-0165 as placed: the plug's 4.6 mm hole at the lever's tip past the window's edge (mm)", (t0165_tip_x + 4.6 / 2) - pocket_x[1], 0.0,
      t0165_tip_x + 4.6 / 2 > pocket_x[1], "does NOT hold (review point 2): the hole breaks out of the plug. Reason the nose moves in", down=True)
check("seated switch, T-0165 as placed: the 3 mm lever's tip at rest over a 4.6 mm hole (mm of tip on solid plug)", t0165_tip_x - (t0165_tip_x + 4.6 / 2), 1.0,
      t0165_tip_x - (t0165_tip_x + 4.6 / 2) < 1.0,
      "does NOT hold (review point 3): nothing under the tip but the hole. Reason the nose presses 3.5 mm in from the tip", down=True)
check("seated switch: plug's hole inside the window across x (mm of rim)", min(press_x - PLUG_HOLE / 2 - pocket_x_rd[0], pocket_x_rd[1] - press_x - PLUG_HOLE / 2), PLUG_RIM,
      min(press_x - PLUG_HOLE / 2 - pocket_x_rd[0], pocket_x_rd[1] - press_x - PLUG_HOLE / 2) >= PLUG_RIM)
check("seated switch: plug's hole inside the window up and down (mm of rim)", min(sw_zc - PLUG_HOLE / 2 - win[0], win[1] - sw_zc - PLUG_HOLE / 2), PLUG_RIM,
      min(sw_zc - PLUG_HOLE / 2 - win[0], win[1] - sw_zc - PLUG_HOLE / 2) >= PLUG_RIM - 1e-9)
check("seated switch: boss enters the plug's hole with the tray at either side of its play (mm)", (PLUG_HOLE - BOSS_D) / 2 - TRAY_PLAY, 0.1,
      (PLUG_HOLE - BOSS_D) / 2 - TRAY_PLAY >= 0.1 - 1e-9)
# How the READ switch behaves in this placement (T-0228). The case, plug, boss and hinge are as drawn; what the drawing changed:
# OP and FP are heights of A (the tip) above the holes' line, which lies 1.75 mm behind the case's mid toward its lugs (+y here),
# and A is 13.95 mm level from the case's hinge end, 1.15 past its far end, so the nose presses at a smaller share of A's travel.
# The 10.8 mm lever's rows (T-0182) are replaced by these; its placement stays because cad draws from it.
NOSE_RD = (2.0, 8.0)            # mm [assumed design value, T-0228] M2 x 8 cup-point grub screw (ISO 4029), in place of the M2 x 6
TRIP_OUT_RD = 0.15              # mm [assumed design value, T-0228] the nose set with a 0.15 mm feeler under the lip (was 0.25)
rd_datum_y = sw_yc - SW_DATUM                                        # 9.55: the holes' line
rd_A_x = sw_x0 + SW_A                                                # 33.30
rd_ratio = (press_x - hinge_x) / (rd_A_x - hinge_x)                  # the press point moves this much for 1 at A
def rd_at_press(y_a):
    """Where the lever is at the press point when A is at y_a (a straight lever from the assumed hinge to A)."""
    return hinge_y - rd_ratio * (hinge_y - y_a)
rd_trip = (rd_datum_y - SW_OP - SW_OP_TOL, rd_datum_y - SW_OP + SW_OP_TOL)   # 1.25 to 4.25: where A trips, OP 8.3 to 5.3
rd_free_y = rd_datum_y - SW_FP                                       # -0.45: A at rest is never further out than this (FP max. 10)
rd_tip = (rd_at_press(rd_trip[0]) + TRIP_OUT_RD, rd_at_press(rd_trip[1]) + TRIP_OUT_RD)   # the nose's point with the tray seated
rd_slope = (hinge_y - rd_tip[0]) / (press_x - hinge_x)
def thread(point, nose_l):
    """mm of the nose's thread in the tapped boss (lip face y -7 to the boss's end) with its point at y `point`."""
    return min(point, boss_end) - max(point - nose_l, -IO_SHELL - FLANGE_T)
check("seated switch, read D2F: case's lever face where the drawn case has it (mm)", rd_datum_y - SW_TOP, case_y0, abs(rd_datum_y - SW_TOP - case_y0) < 1e-9,
      f"holes' line at y {rd_datum_y:.2f}, {-SW_DATUM:.2f} behind the case's mid; A trips at y {rd_trip[0]:.2f} (OP {SW_OP + SW_OP_TOL:.1f}) to {rd_trip[1]:.2f} (OP {SW_OP - SW_OP_TOL:.1f})")
check("seated switch, read D2F: lever at rest stays behind the bin face, clear of the plug (mm)", rd_free_y - PLUG_IN, 0.0, rd_free_y - PLUG_IN >= 0.0,
      f"FP max. {SW_FP} puts A at y {rd_free_y:.2f} at most: the lever rests on its own stop, never on the plug (T-0182 had it on the plug)")
check("seated switch: lever tip rests on solid plug beyond its hole (mm)", rd_A_x - (press_x + PLUG_HOLE / 2), 1.0, rd_A_x - (press_x + PLUG_HOLE / 2) >= 1.0,
      f"review point (3), with the read lever: A at x + {rd_A_x:.2f}, the hole to + {press_x + PLUG_HOLE / 2:.2f}; the lever stops short of the plug, and were it to reach it the tip is over solid plug")
check("seated switch, read D2F: lever pressed at the nose moves this much for 1 at A", rd_ratio, 0.5, rd_ratio >= 0.5,
      f"the nose {press_x - hinge_x:.2f} mm from the hinge, A {rd_A_x - hinge_x:.2f} [hinge assumed]; trip at the nose y {rd_at_press(rd_trip[0]):.2f} to {rd_at_press(rd_trip[1]):.2f}")
check("seated switch, read D2F: lever free to release past the latest trip (mm)", rd_trip[0] - PLUG_IN, SW_MD_MAX,
      rd_trip[0] - PLUG_IN >= SW_MD_MAX, f"MD max. {SW_MD_MAX} [verified]; only the plug could stop it")
check("seated switch, read D2F: lever pressed past its trip when seated, at A (mm)", TRIP_OUT_RD / rd_ratio, SW_OT, TRIP_OUT_RD / rd_ratio <= SW_OT,
      "the lip's face is the hard stop, not the lever")
check("seated switch, read D2F, set with T-0182's 0.25 mm feeler: open before 0.5 mm out, MD at its most (TH-Y4)", TRIP_OUT + SW_MD_MAX * rd_ratio, 0.5,
      TRIP_OUT + SW_MD_MAX * rd_ratio >= 0.5, "does NOT hold: the switch releases MD after the trip, which is 0.28 mm of tray. Reason for the 0.15 mm feeler", down=True)
check("seated switch, read D2F: opens before the tray is 0.5 mm out, MD at its most (TH-Y4)", TRIP_OUT_RD + SW_MD_MAX * rd_ratio, 0.5,
      TRIP_OUT_RD + SW_MD_MAX * rd_ratio < 0.5, f"set with a {TRIP_OUT_RD} mm feeler under the lip by turning the nose (M2: 0.4 mm a turn); opens at {TRIP_OUT_RD:.2f} out with MD 0")
_hx0, _hy0 = sw_x0 + 1.0, case_y0 - 0.5                             # T-0182's hinge, where T-0228 found the M2 x 6 short
_tip0 = _hy0 - (press_x - _hx0) / (rd_A_x - _hx0) * (_hy0 - rd_trip[1]) + TRIP_OUT_RD   # 4.31: the point for OP 5.3 there
check("seated switch, read D2F, T-0182's M2 x 6 nose and hinge: reaches the latest trip with thread left (mm)", thread(_tip0, NOSE[1]), MIN_THREAD,
      thread(_tip0, NOSE[1]) < MIN_THREAD, f"does NOT hold: point at y {_tip0:.2f} for OP {SW_OP - SW_OP_TOL:.1f}, the boss ends at y {boss_end:.2f}. Reason for the M2 x 8", down=True)
check("seated switch, read D2F: M2 x 8 nose reaches the latest trip with thread left (mm)", thread(rd_tip[1], NOSE_RD[1]), MIN_THREAD,
      thread(rd_tip[1], NOSE_RD[1]) >= MIN_THREAD, f"point at y {rd_tip[1]:.2f}; the drawn boss (to y {boss_end:.2f}) unchanged")
check("seated switch, read D2F: M2 x 8 nose at the nearest setting stays inside the lip (mm)", (rd_tip[0] - NOSE_RD[1]) - (-IO_SHELL - FLANGE_T), 0.0,
      rd_tip[0] - NOSE_RD[1] >= -IO_SHELL - FLANGE_T, f"point at y {rd_tip[0]:.2f} for OP {SW_OP + SW_OP_TOL:.1f}")
check("seated switch, read D2F: boss never touches the lever, under its whole face (mm)", rd_tip[0] - rd_slope * BOSS_D / 2 - boss_end, 0.5,
      rd_tip[0] - rd_slope * BOSS_D / 2 - boss_end >= 0.5 - 1e-9)
check("seated switch, read D2F: the nose stands out of its boss at every setting (mm)", rd_tip[0] - boss_end, 0.5, rd_tip[0] - boss_end >= 0.5)
check("seated switch, read D2F: compact lugs inside the drawn lug shaft along y (mm)", shaft[0] - (case_y1 + SW_LUG_L), CLR, shaft[0] - (case_y1 + SW_LUG_L) >= CLR,
      f"lugs to y {case_y1 + SW_LUG_L:.2f} ({SW_LUG_L} long); the shaft, {LUG_ROOM} mm of room, to y {shaft[0]:.2f}")
rd_shaft_x = SW_LUG_PITCH + SW_LUG_W / 2 + CLR + 0.1                 # 6.18: the lugs are 1.6 across x; cad draws this (bin_shell._switch_room())
# T-0255: the hinge swept across its plausible range (ladder rung 3). No page places the hinge, and the assumed one (1.0 in,
# 0.5 up, cad/bought/d2f.py) disagrees with the sheet twice: a 12.8 mm lever from 1.0 in cannot reach A, 13.95 from the
# case's hinge end (it needs the hinge about 1.2 in); and a switch at OP 5.3 pressed 0.15 mm past its trip at the nose would
# put the lever's back 0.06 mm into the case, which the verified OT (>= 0.55 at A) says the real lever does not do. These rows
# say where the hinge must be for the seat as designed (case, plug, boss, M2 x 8 nose, 0.15 mm feeler) to hold, and the value
# at which it stops holding; T-0254 drew the hinge from them (SW_HINGE_UP, SW_HINGE_IN) and adds the row for it.
HINGE_SWEEP_IN = (0.5, 2.5)     # mm in from the case's hinge end [assumed: the plausible range; the hinge sits on the case's end]
HINGE_SWEEP_UP = (0.0, 2.0)     # mm over the case's lever face [assumed: the same]


def rd_seat(h_in, h_up):
    """The seated switch's hinge-dependent rows for a hinge h_in in and h_up up; each value is a margin (>= 0 holds)."""
    hx, hy = sw_x0 + h_in, case_y0 - h_up
    r = (press_x - hx) / (rd_A_x - hx)
    at = lambda y_a: hy - r * (hy - y_a)                                # noqa: E731  the lever at the nose for A at y_a
    pt = (at(rd_trip[0]) + TRIP_OUT_RD, at(rd_trip[1]) + TRIP_OUT_RD)   # the nose's point seated, OP 8.3 and OP 5.3
    slope = (hy - pt[0]) / (press_x - hx)
    return {
        "nose's share of A's travel at least 0.5": r - 0.5,
        "A pressed past its trip when seated, under OT": SW_OT - TRIP_OUT_RD / r,
        "opens before the tray is 0.5 mm out, MD at its most (TH-Y4)": 0.5 - (TRIP_OUT_RD + SW_MD_MAX * r) - 1e-9,
        "M2 x 8 thread at the latest trip": thread(pt[1], NOSE_RD[1]) - MIN_THREAD,
        "M2 x 8 inside the lip at the nearest setting": pt[0] - NOSE_RD[1] + IO_SHELL + FLANGE_T,
        "boss clear of the lever under its face": pt[0] - slope * BOSS_D / 2 - boss_end - 0.5,
        "nose stands out of its boss": pt[0] - boss_end - 0.5,
        "lever's back clear of the case at the nose, OP 5.3 seated": case_y0 - (pt[1] + SW_LEVER_T),
    }


def hinge_in_for_length(h_up, length=SW_LEVER_L):
    """The hinge's place in that makes a straight lever `length` long reach A at OP nominal (the sheet's lever)."""
    return SW_A - math.sqrt(length ** 2 - ((SW_TOP + h_up) - SW_OP) ** 2)


def _first_break(fn, lo, hi, step=0.01):
    """The first value from lo toward hi at which fn() goes negative, or None."""
    n = int(round((hi - lo) / step))
    for i in range(n + 1):
        v = lo + (hi - lo) * i / n
        if fn(v) < 0:
            return round(v, 2)
    return None


SW_LEVER_T = 0.3                # mm stainless lever [verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-05, "t = 0.3", via cad/bought/d2f.py LEVER_T] (also the T-0180 block's)
hinge_len = tuple(sorted((hinge_in_for_length(0.0), hinge_in_for_length(HINGE_SWEEP_UP[1]))))   # 1.15 to 1.28: a 12.8 mm lever's hinge
seat_now = rd_seat(1.0, 0.5)                                         # T-0182's assumed hinge
SEAT_ROW_CASE = "lever's back clear of the case at the nose, OP 5.3 seated"
check("seated switch, read D2F, the ASSUMED hinge (1.0 in, 0.5 up): lever's back clear of the case at the nose, OP 5.3 seated (mm)",
      seat_now[SEAT_ROW_CASE], 0.0, seat_now[SEAT_ROW_CASE] < 0.0,
      f"does NOT hold: the assumed hinge contradicts the verified OT (A goes 0.55 past its trip); a 12.8 mm lever's hinge is "
      f"{hinge_len[0]:.2f} to {hinge_len[1]:.2f} in, not 1.0", down=True)
hinge_mid = sum(hinge_len) / 2
SEAT_UP_MIN = _first_break(lambda u: -min(rd_seat(hinge_mid, u).values()), HINGE_SWEEP_UP[0], HINGE_SWEEP_UP[1])  # first height that holds
SEAT_UP_MIN = round(SEAT_UP_MIN, 2) if SEAT_UP_MIN is not None else HINGE_SWEEP_UP[1]   # none holds: the row below fails
SEAT_IN_MAX = _first_break(lambda i: min(rd_seat(i, 1.0).values()), HINGE_SWEEP_IN[0], 6.0)     # first place in that breaks (past the swept range)
SEAT_IN_MAX = SEAT_IN_MAX if SEAT_IN_MAX is not None else 6.0
seat_box = [(hinge_len[0] + (hinge_len[1] - hinge_len[0]) * i / 10, SEAT_UP_MIN + (HINGE_SWEEP_UP[1] - SEAT_UP_MIN) * j / 20)
            for i in range(11) for j in range(21)]
seat_least = min(min(rd_seat(i, u).values()) for i, u in seat_box)
seat_worst_row = min(rd_seat(*min(seat_box, key=lambda iu: min(rd_seat(*iu).values()))).items(), key=lambda kv: kv[1])[0]
check(f"seated switch, read D2F, hinge swept: every seat row holds where a 12.8 mm lever's hinge can be, h_in {hinge_len[0]:.2f} to "
      f"{hinge_len[1]:.2f}, h_up {SEAT_UP_MIN:.2f} to {HINGE_SWEEP_UP[1]:.1f} (mm, least margin)", seat_least, 0.0, seat_least >= 0.0,
      f"least: {seat_worst_row}. The seat BREAKS with the hinge under h_up {SEAT_UP_MIN:.2f} (the lever's back reaches the case at the nose: "
      f"the verified OT says the real hinge is not there) or past h_in {SEAT_IN_MAX:.2f} at h_up 1.0, beyond the swept {HINGE_SWEEP_IN[1]} "
      f"({min(rd_seat(SEAT_IN_MAX, 1.0).items(), key=lambda kv: kv[1])[0]})")
# T-0287: where the seat stops holding is PINNED. The row above starts its sweep at the height just found, so it holds by
# construction and could not see a changed lever (SW_LEVER_T 0.9 moved the break from 0.64 to 2.00 and it still passed). These
# rows compare the breaks with the figures ADR-0016 Amendment 4, RECORD.md and cad/bought/d2f.py state: when one goes red,
# work out why it moved, then change the pin and those documents together.
SEAT_UP_BREAKS, SEAT_IN_BREAKS = 0.64, 2.66     # mm [derived from assumed] straight lever; the hinge's lowest height, its furthest place in
SEAT_PIN_TOL = 0.005            # mm: the sweep steps by 0.01, so any other step is a move
_seat_under, _seat_at = (min(rd_seat(hinge_mid, u).items(), key=lambda kv: kv[1]) for u in (SEAT_UP_BREAKS - 0.01, SEAT_UP_BREAKS))
check("seated switch, read D2F, hinge swept: the lowest height the seat holds at has not moved (mm up)", SEAT_UP_MIN, SEAT_UP_BREAKS,
      abs(SEAT_UP_MIN - SEAT_UP_BREAKS) < SEAT_PIN_TOL and _seat_under[1] < 0 <= _seat_at[1] and _seat_under[0] == SEAT_ROW_CASE,
      f"pinned; 0.01 lower it breaks on: {_seat_under[0]}")
_seat_in = min(rd_seat(SEAT_IN_MAX, 1.0).items(), key=lambda kv: kv[1])
check("seated switch, read D2F, hinge swept: the furthest place in the seat holds to has not moved (mm in)", SEAT_IN_MAX, SEAT_IN_BREAKS,
      abs(SEAT_IN_MAX - SEAT_IN_BREAKS) < SEAT_PIN_TOL and _seat_in[1] < 0, f"pinned; it breaks there on: {_seat_in[0]}")
HINGE_LEN_PIN = (1.15, 1.28)    # mm in: where a straight lever of the sheet's length puts its hinge, the range the sweep walks
check("seated switch, read D2F, hinge swept: where the lever's length puts the hinge has not moved (mm in, the further end)", hinge_len[1], HINGE_LEN_PIN[1],
      all(abs(v - pin) < SEAT_PIN_TOL for v, pin in zip(hinge_len, HINGE_LEN_PIN)), f"pinned: {hinge_len[0]:.2f} to {hinge_len[1]:.2f}")
HINGE_DRAWN_TOL = 0.5           # mm [assumed design value, T-0254 task] the real hinge may sit this far from the drawn one, in and up
seat_drawn = [(SW_HINGE_IN + a * HINGE_DRAWN_TOL / 5, SW_HINGE_UP + b * HINGE_DRAWN_TOL / 5) for a in range(-5, 6) for b in range(-5, 6)]
seat_drawn_least = min(min(rd_seat(i, u).values()) for i, u in seat_drawn)
check(f"seated switch, read D2F, the DRAWN hinge ({SW_HINGE_IN:.2f} in, {SW_HINGE_UP} up) and {HINGE_DRAWN_TOL} mm either way: every seat row holds (mm, least margin)",
      seat_drawn_least, 0.0, seat_drawn_least >= 0.0,
      f"least: {min(rd_seat(*min(seat_drawn, key=lambda iu: min(rd_seat(*iu).values()))).items(), key=lambda kv: kv[1])[0]}; "
      f"the drawn nose share {rd_ratio:.3f}, seated point y {rd_tip[0]:.2f} to {rd_tip[1]:.2f}")

# the lift's home switch (ADR-0020) beside the beam, and its stop in the tower
FLAT_HALF = 31.75 / 2           # mm half the beam's steel flat: ADR-0016 Amendment 3 (T-0055, PR #152), [verified] there
HS_X = (-(FLAT_HALF) - 2.0 - 5.8, -(FLAT_HALF) - 2.0)            # case across x beside the flat: -23.7 to -17.9 from the mast
HS_Y = (181.0, 181.0 + SW[0])                                      # along y, over the rear pocket row, in front of y 194
HS_SLOT = SW_OP_TOL             # mm the switch's two holes are slotted +-1.5 along z in the root block's left column [assumed design value]
HS_HOLE = 2.0                   # mm the D2F's holes [verified: cad/bought/d2f.py]
check("Z home switch: over the bins, not the corridor (mm in front of y 194)", 194.0 - HS_Y[1], 0.0, HS_Y[1] <= 194.0)
check("Z home switch: 2 mm from the flat", -(FLAT_HALF) - HS_X[1], GAP, -(FLAT_HALF) - HS_X[1] >= GAP - 1e-9)
ceil_trip = P.BEAM_BAND_MM + P.LID_CLEARANCE_MM - 1.0               # the ceiling above b when the lift is 1.0 mm over travel height: 15.9
case_mid = ceil_trip - SW_OP                                        # 9.1 nominal: the HOLES' LINE (OP's datum), where the slots are centred.
                                                                    # The case's mid stands -SW_DATUM (1.75) above it: beam_root.py draws it
                                                                    # there since T-0254 (T-0182 had centred the case on this line)
mids = (ceil_trip - SW_OP - SW_OP_TOL, ceil_trip - SW_OP + SW_OP_TOL)   # the holes' line for a switch at either end of OP +-1.5
OP_ZH_MIN = ceil_trip + SW_TOP - P.BEAM_BAND_MM                    # 5.9: the least OP whose case stays in the band once set [derived: SW_TOP, BEAM_BAND_MM, the trip 1.0 under the ceiling]
zh_case = lambda op: (ceil_trip - op - (SW[1] / 2 + SW_DATUM), ceil_trip - op + SW_TOP)   # noqa: E731  case's underside and top over b once set
for label, op in (("OP at +1.5 (8.3)", SW_OP + SW_OP_TOL), (f"OP {OP_ZH_MIN:.1f}, the least fitted (T-0228)", OP_ZH_MIN)):
    zh_lo, zh_hi = zh_case(op)
    check(f"Z home switch, read datum, {label}: case inside the band once set", zh_hi, P.BEAM_BAND_MM, zh_hi <= P.BEAM_BAND_MM + 1e-9 and zh_lo >= 0.0,
          f"holes' line b + {ceil_trip - op:.2f}; case b + {zh_lo:.2f} to b + {zh_hi:.2f}")
zh_lo, zh_hi = zh_case(SW_OP - SW_OP_TOL)
check("Z home switch, read datum, OP at -1.5 (5.3): case inside the band once set", zh_hi, P.BEAM_BAND_MM, zh_hi > P.BEAM_BAND_MM,
      f"does NOT hold: case b + {zh_lo:.2f} to b + {zh_hi:.2f}; at the trip its top is {SW_OP - SW_OP_TOL - SW_TOP:.1f} under what the lever meets, not the band's 0.9 "
      f"(lanes/fw/home_overtravel.py). Reason the Z home switch is the one of the four with the highest OP, at least {OP_ZH_MIN:.1f}", down=True)
check("Z home switch, read datum: case's top under what the lever meets at the trip, least fitted OP (mm)", OP_ZH_MIN - SW_TOP, P.LID_CLEARANCE_MM - 1.0,
      OP_ZH_MIN - SW_TOP >= P.LID_CLEARANCE_MM - 1.0 - 1e-9, "the same room fw's home budget gives the band's top")
# T-0255: OP is measured to pick the switch (B-002 step 41: OP = L - C + 5.0, two caliper readings and the click found by hand),
# so the floor the MEASURED value must clear carries the measurement's own error.
OP_MEAS = 0.10                  # mm [assumed] two caliper readings (0.02 each, S-034 reads 0.01) and the jaw stopped at the click by hand (0.05), rounded up
OP_ZH_FIT = math.ceil((OP_ZH_MIN + OP_MEAS) * 10 - 1e-6) / 10        # 6.0: fit as the Z home switch only one MEASURED at this or more
zh_lo_meas, zh_hi_meas = zh_case(OP_ZH_FIT - OP_MEAS)
check("Z home switch: a switch measured at the fitting floor, its true OP at the measurement's worst, case inside the band once set (mm)", zh_hi_meas,
      P.BEAM_BAND_MM, zh_hi_meas <= P.BEAM_BAND_MM + 1e-9,
      f"measured OP {OP_ZH_FIT:.1f} or more (L - C >= {OP_ZH_FIT - SW_TOP:.1f} in B-002 step 41, which asks 5.9 / 0.9 today); the measurement +-{OP_MEAS} [assumed]")
check("Z home switch: slotted holes inside the band (mm)", case_mid + HS_SLOT + HS_HOLE / 2, P.BEAM_BAND_MM,
      case_mid - HS_SLOT - HS_HOLE / 2 >= 0.0 and case_mid + HS_SLOT + HS_HOLE / 2 <= P.BEAM_BAND_MM,
      f"slots b + {case_mid - HS_SLOT - HS_HOLE / 2:.2f} to b + {case_mid + HS_SLOT + HS_HOLE / 2:.2f}; set with a 1.0 mm feeler on the lever, raise until it trips")
fixed_hi = (P.BEAM_BAND_MM + P.LID_CLEARANCE_MM) - (case_mid + SW_OP + SW_OP_TOL)   # unadjusted, OP +1.5: lift rise left at trip (negative: tripped already)
check("Z home switch WITHOUT adjustment, OP at +1.5: trips at travel height (mm of rise before trip)", fixed_hi, 0.0, fixed_hi < 0.0,
      "does NOT hold: reads tripped while travelling. Reason for the slots", down=True)
rise_needed_lo = (P.BEAM_BAND_MM + P.LID_CLEARANCE_MM) - (case_mid + SW_OP - SW_OP_TOL)
check("Z home switch WITHOUT adjustment, OP at -1.5: rise to trip against the room under the ceiling (mm)", rise_needed_lo, P.LID_CLEARANCE_MM,
      rise_needed_lo > P.LID_CLEARANCE_MM, "does NOT hold: the band meets the ceiling before the switch trips", down=True)
check("Z home switch: overtravel left at the ceiling once set (mm)", P.LID_CLEARANCE_MM - 1.0, SW_OT, P.LID_CLEARANCE_MM - 1.0 >= SW_OT,
      "0.9 mm between the trip and the band touching the ceiling at every OP, because the trip is set, not inherited")
check("Z home switch: releases after HOME steps down 1.0 mm (mm below the trip)", 1.0, SW_MD_MAX, 1.0 >= SW_MD_MAX - 1e-9, f"MD max. {SW_MD_MAX} [verified]")
# T-0228: the lever against the ceiling at travel height. HOME's first raise trips on whatever is over the lever wherever the
# cart is (ADR-0020), so the lever must reach the ceiling 1.0 mm above travel height everywhere; the sheet bounds its rest only
# from above (FP max. 10) and gives no pretravel, so at rest A may stand up to FP - OP over the trip, more than the 1.0 there is.
# It cannot be kept off the ceiling without holding it down to within 0.5 mm (MD) of the trip, set switch by switch: decided, it
# rides the ceiling, pressed, and the ceiling along its line has lead-ins (ICD-01 section 5, "Z home line"). T-0228 had it never
# tripped; with every ceiling term counted it may trip, never past its overtravel (T-0255, rows below; ICD-01 section 4).
ZH_A_Y = HS_Y[1] - SW_A         # 179.85: A, with the hinge toward the corridor (y 193.8) and the tip toward the front
ZH_LINE = (math.floor((ZH_A_Y - 1.0) * 10) / 10, HS_Y[0])        # 178.8 to 181: the strip of ceiling A rides along x
ZH_LEAD = 1.0                   # mm [assumed design value, T-0228] 45 degree lead-in on every x-facing edge over ZH_LINE (bins, lids, joint ribs)
ZH_GAP_MAX = SW_LEVER_W - 1.0   # mm: a gap across the line no wider than this; the 3 mm lever spans it and cannot rise into it
ZH_BRIDGE_Y = (ZH_LINE[0] - 0.5, ZH_LINE[1] + 0.5)   # 178.3 to 181.5 [assumed design value, T-0464] the bridge across position 7's opening that the lever rides
ZH_BRIDGE_T = 3.0               # mm thick: the bin's floor, its underside in the floor's own (ADR-0020 Amendment 1); drawn by T-0465
zh_ride = 1.0 - (SW_FP - OP_ZH_MIN)                                  # A at rest against the ceiling at travel, least fitted OP at FP max.
check("Z home lever at rest under the ceiling at travel height, everywhere (lid, bin above, tower stop) (mm)", zh_ride, 0.0, zh_ride < 0.0,
      f"does NOT hold: A at rest is up to {SW_FP - OP_ZH_MIN:.1f} over the trip, the ceiling 1.0. Decided (T-0228): the lever rides the ceiling; "
      "a keeper would have to hold A within 0.5 mm of each switch's own trip", known=True)
# T-0255: everything that moves the ceiling the lever rides, at the three places it rides at travel height. The trip is set
# 1.0 mm under column 0's top lid (the feeler); at travel the ceiling over A comes nearer by the lift's error, the set-up's,
# and what the ceiling itself does there. Each term is lift_tolerance.py's (one set of figures, T-0198), at A's line (y 179.85).
_lt_spec = importlib.util.spec_from_file_location("mech_lift_tolerance", Path(__file__).resolve().parent / "lift_tolerance.py")
LT = importlib.util.module_from_spec(_lt_spec)
_lt_spec.loader.exec_module(LT)     # stdlib and fw's home_overtravel only; prints nothing on import
ZH_LIFT_TOL = LT.LIFT_TOL_MM    # 0.5 mm the beam at travel height about its calibrated height [derived from assumed: ICD-01 section 4]
ZH_SETUP = sum(v for _, v, _ in LT.SET_UP)   # 0.18 mm the trip set higher than the 1.0 mm feeler leaves it [derived from assumed: lift_tolerance.py]
ZH_ROLL = 0.05                  # mm beam rolled, at the switch [assumed] lift_tolerance.py RELIEF_BIN
_lid_per_kg, _lid_own = LT.lid_sag(LT.LID_T_DRAWN)
ZH_LID_KG = min(LT.lid_limit_kg(LT.LID_T_DRAWN))   # 0.53 kg: the most the lift's budget lets a 5 mm lid carry [derived from assumed: lift_tolerance.py]
ZH_RIDE = {
    "under a bin above (every level but the top)": [
        ("lift at travel height about its calibrated height", ZH_LIFT_TOL, "[derived from assumed] ICD-01 section 4"),
        ("set-up of the switch (feeler stack, feeler, slot screws, 10 K)", ZH_SETUP, "[assumed] lift_tolerance.py SET_UP"),
        ("beam rolled", ZH_ROLL, "[assumed]"),
    ] + [(n, v, t) for n, v, t in LT.CEILING] + [
        ("bin above: its floor not flat at the lever's line", 0.10, "[assumed] printed face, lift_tolerance.py RELIEF_BIN"),
        (f"bin above tilted front to back: a seat 0.1 mm off over 247 mm, at y {ZH_A_Y:.0f}", 0.10 * ZH_A_Y / 247.0, "[derived from assumed]"),
    ],
    "under a lid (the top level), the lid loaded as far as the lift's budget allows": [
        ("lift at travel height about its calibrated height", ZH_LIFT_TOL, "[derived from assumed] ICD-01 section 4"),
        ("set-up of the switch", ZH_SETUP, "[assumed] lift_tolerance.py SET_UP"),
        ("beam rolled", ZH_ROLL, "[assumed]"),
        (LT.CEILING[0][0].replace("bin above", "top bin"), LT.CEILING[0][1], LT.CEILING[0][2]),
        ("the lid's seat on the top bin", LT.CEILING[1][1], "[assumed]"),
        ("the lid's rail seat printed low, half of it", LT.LEDGE_TOL / 2, "[assumed] lift_tolerance.py LEDGE_TOL"),
        ("lid not flat at the lever's line", 0.10, "[assumed] printed face"),
        (f"lid tilted front to back, at y {ZH_A_Y:.0f}", 0.10 * (ZH_A_Y - LT.LID_Y0) / LT.LID_SPAN, "[derived from assumed]"),
        (f"lid's own weight at y {ZH_A_Y:.0f}", LT.even_ratio(ZH_A_Y) * _lid_own, "[derived from assumed]"),
        (f"{ZH_LID_KG:.2f} kg on the lid's middle, at y {ZH_A_Y:.0f}", LT.point_ratio(ZH_A_Y) * ZH_LID_KG * _lid_per_kg, "[derived from assumed]"),
    ],
    "in the well, under the tower's tab (PARK)": [
        ("lift at travel height about its calibrated height", ZH_LIFT_TOL, "[derived from assumed] ICD-01 section 4"),
        ("set-up of the switch", ZH_SETUP, "[assumed] lift_tolerance.py SET_UP"),
        ("beam rolled", ZH_ROLL, "[assumed]"),
    ] + [(n, v, t) for n, v, t in LT.TAB_SET],
}
zh_margin = {k: 1.0 - sum(v for _, v, _ in terms) for k, terms in ZH_RIDE.items()}    # A under its trip; negative: pressed past it
zh_margin_rss = {k: 1.0 - math.sqrt(sum(v * v for _, v, _ in terms)) for k, terms in ZH_RIDE.items()}
zh_past = max(0.0, -min(zh_margin.values()))                        # the most A is pressed past its trip at travel, worst case
for place, m in zh_margin.items():
    check(f"Z home lever riding, {place}: never trips at travel, worst case (mm of A under its trip)", m, 0.0, True,
          ("holds" if m >= 0 else f"does NOT hold worst case: pressed {-m:.2f} past its trip") + f"; {zh_margin_rss[place]:.2f} root-sum-square. "
          "Not required: see the three rows that follow (T-0255 judgment call)", known=m < 0)
zh_ot_kg = ZH_LID_KG + (SW_OT + zh_margin[next(k for k in ZH_RIDE if k.startswith("under a lid"))]) / (LT.point_ratio(ZH_A_Y) * _lid_per_kg)
check("Z home lever riding: pressed past its trip at travel, worst case, inside the lever's overtravel (mm)", zh_past, SW_OT, zh_past <= SW_OT,
      f"OT min. {SW_OT} [verified]; the worst place is {min(zh_margin, key=zh_margin.get)}. Every ceiling term counted (lift_tolerance.py's), each tagged. "
      f"BREAKS with more than {zh_ot_kg:.2f} kg on a lid's middle, where the lid's own budget also ends; ADR-0018's 0.45 kg leaves "
      f"{SW_OT - zh_past + LT.point_ratio(ZH_A_Y) * (ZH_LID_KG - 0.45) * _lid_per_kg:.2f}")
# HOME's first raise starts wherever the cart is; a lever already pressed past its trip there makes Klipper's first approach stop at
# once, and its retract (homing_retract_dist) must then release it before the second approach, or "Endstop stepper_z still triggered".
_cfg = (Path(__file__).resolve().parents[2] / "simulation" / "klipper" / "config" / "machine.cfg").read_text()
_z_sec = _cfg[_cfg.index("[stepper_z]"):]
_z_sec = _z_sec[:_z_sec.index("\n[", 1)]
Z_RETRACT = float(next(ln.split(":")[1] for ln in _z_sec.splitlines() if ln.startswith("homing_retract_dist")))   # 2 [derived: machine.cfg]
check("Z home lever riding: HOME's retract releases a lever pressed at travel (mm below the trip after the retract)", Z_RETRACT - zh_past, SW_MD_MAX,
      Z_RETRACT - zh_past >= SW_MD_MAX, f"machine.cfg [stepper_z] homing_retract_dist {Z_RETRACT:g}; MD max. {SW_MD_MAX} [verified]")
# what reads the switch: only Klipper's G28 Z (machine.cfg [stepper_z] endstop_pin ^Z_STOP, [homing_override] G28 Z twice); nothing
# queries it at travel (no QUERY_ENDSTOPS, no gcode_button on Z_STOP). A trip at travel height is then read by nothing.
_z_reads = [ln.strip() for ln in _cfg.splitlines() if "Z_STOP" in ln and not ln.strip().startswith("#")]
_g28z = [ln.strip() for ln in _cfg.splitlines() if ln.strip().upper().startswith("G28") and not ln.strip().startswith("#")]
check("Z home lever riding: fw reads Z_STOP only in G28 Z, never at travel (lines in machine.cfg that read it)", len(_z_reads), 1,
      _z_reads == ["endstop_pin: ^Z_STOP"] and "QUERY_ENDSTOPS" not in _cfg.upper() and "QUERY_ENDSTOP" not in _cfg.upper(),
      f"{_z_reads}, read by Klipper only while homing; {sum('G28 Z' in g for g in _g28z)} G28 Z lines, both in [homing_override]; if fw ever reads it at travel, this row fails")
check("Z home lever riding: force on the ceiling (N)", SW_OF_MAX, 0.3, SW_OF_MAX <= 0.3,
      f"under OF max. {SW_OF_MAX} [verified]; at most {SW_OF_MAX * 0.3:.3f} N of drag along x at a friction of 0.3 [assumed]")
check("Z home lever riding: tip A over the bins, not the corridor (mm in front of y 194)", 194.0 - ZH_A_Y, 1.0, 194.0 - ZH_A_Y >= 1.0,
      f"hinge at the rear end (y {HS_Y[1]:.1f}), A at y {ZH_A_Y:.2f}; with the hinge at the front A would be at y {HS_Y[0] + SW_A:.2f}, over the corridor, where nothing is above")
# a step between two neighbouring ceilings along the line: at most what the ceiling itself contributes at one place (the lift's
# error and the set-up are the same on both sides of a seam)
ZH_FAR_NEED = (SW_FP - OP_ZH_MIN - 1.0) + max(sum(v for _, v, _ in terms) for terms in ZH_RIDE.values())   # 4.65: out of an open gap the
# free lever stands 3.1 over the plane as drawn, and that plane comes at most 1.55 nearer (T-0253; T-0228 asked 3.1 only). Drawn 4.7: block "T-0297"
zh_step = max(sum(v for n, v, _ in terms if not n.startswith(("lift at travel", "set-up", "beam rolled"))) for terms in ZH_RIDE.values())
check("Z home lever riding: lead-in at every edge across its line against the most two neighbouring ceilings can differ (mm)", ZH_LEAD, zh_step,
      ZH_LEAD >= zh_step, f"line y {ZH_LINE[0]} to {ZH_LINE[1]:.0f}; the largest step is a loaded lid beside an empty one or the tab, {zh_step:.2f}; "
      f"no gap wider than {ZH_GAP_MAX:.0f} mm across it, or both its edges lead in {ZH_FAR_NEED:.2f} mm: the free lever's rise {SW_FP - OP_ZH_MIN - 1.0:.1f} and the ceiling's worst")
# the beam's tube loop lies on the flat as a flat U (T-0055); at R 15 it was 34 mm wide on a 31.75 mm flat, 0.9 mm from this switch
loop_w = lambda r: 2 * r + TUBE_OD                                  # noqa: E731
check("beam tube loop at R 15 (Amendment 3): gap to the Z home switch (mm)", (FLAT_HALF + 2.0) - loop_w(15.0) / 2, GAP, (FLAT_HALF + 2.0) - loop_w(15.0) / 2 < GAP,
      "does NOT hold (review of #152): 0.9 mm, and it hangs off the flat. Reason for R 12.5", down=True)
check("beam tube loop: lies on the flat (mm inside each edge)", FLAT_HALF - loop_w(BEND_R["y"]) / 2, 0.0, FLAT_HALF - loop_w(BEND_R["y"]) / 2 >= 0.0,
      f"R {BEND_R['y']}, {loop_w(BEND_R['y']):.1f} mm wide, centred on the flat [assumed design value]")
check("beam tube loop: gap to the Z home switch (mm)", (FLAT_HALF + 2.0) - loop_w(BEND_R["y"]) / 2, GAP, (FLAT_HALF + 2.0) - loop_w(BEND_R["y"]) / 2 >= GAP)
# review point (4) of T-0165 (T-0182): the loop's right leg lies over the tip idler's pin at TIP. The pin is pressed up through the
# flat from the idler and stops under the flat's top, so the tube lies on flat steel with a 3 mm hole under it, and nothing stands up.
TIP_PIN_L = 10.0                # mm [cad: beam_root.py TIP_PIN_L] the 3 x 10 dowel, from the idler's underside
leg_x = (BEND_R["y"] - TUBE_OD / 2, BEND_R["y"] + TUBE_OD / 2)     # the right leg across x, centred on the flat
check("beam tube loop: right leg over the tip idler's pin (mm of overlap in x)", min(leg_x[1], TIP[0] + 1.5) - max(leg_x[0], TIP[0] - 1.5), 0.0,
      min(leg_x[1], TIP[0] + 1.5) - max(leg_x[0], TIP[0] - 1.5) > 0.0, f"leg x {leg_x[0]:.1f} to {leg_x[1]:.1f}, pin x {TIP[0] - 1.5:.1f} to {TIP[0] + 1.5:.1f}: it is over it, so the pin must not stand up")
check("beam tube loop: tip idler's pin under the flat's top, where the leg lies (mm)", (under_flat + FLAT_T) - (idl_z0 + TIP_PIN_L), 0.5,
      (under_flat + FLAT_T) - (idl_z0 + TIP_PIN_L) >= 0.5, "below flush: a pin pressed 0.5 mm proud would lift the tube by its own height; the hole under a 4 mm tube is 3 mm")
HS_STOP_X = (P.WELL_X_MM + P.PITCH_X_MM / 2) + HS_X[0] - 1.0, (P.WELL_X_MM + P.PITCH_X_MM / 2) + HS_X[1]
band_top_trip = TOP - P.LID_CLEARANCE_MM + 1.0 + max(0.0, stack - P.BEAM_BAND_MM)   # the beam loop's tube tops out inside the band since T-0164 (was 0.04 over)
HS_STOP_Y = (ZH_LINE[0], 195.0)    # mm the tab along y: from 1.0 in front of A (T-0228; was 180, 0.15 behind A) to behind the case
HS_STOP_LOW = HS_SLOT + 0.10 + sum(v for _, v, _ in LT.LID_LOCAL)   # 1.8 mm the most the tab can stand under the tower's lid: at the bottom of
                                # its slots, printed 0.1 low, that lid 0.2 high (seat, flatness) [derived from assumed] T-0460
HS_STOP_LEAD = 1.85             # mm [assumed design value, T-0460] the tab's x-facing edges lead in; was its down-adjustment alone, 1.5 (T-0228)
check("Z home stop in the tower: covers A along y (mm in front of A)", ZH_A_Y - HS_STOP_Y[0], 1.0, ZH_A_Y - HS_STOP_Y[0] >= 1.0 - 1e-9,
      f"tab y {HS_STOP_Y[0]} to {HS_STOP_Y[1]:.0f}; the old y 180 missed A by {180.0 - ZH_A_Y:.2f}")
check("Z home stop in the tower: over everything of the lift at the trip (mm)", TOP - band_top_trip, 0.5, TOP - band_top_trip >= 0.5,
      f"stop x {HS_STOP_X[0]:.1f} to {HS_STOP_X[1]:.1f}, y {HS_STOP_Y[0]} to {HS_STOP_Y[1]:.0f}, underside at z {TOP:.0f}, x edges led in {HS_STOP_LEAD} mm; it sits in a 2.4 mm recess of the tower lid. "
      "On the tower's top-rail socket, which ADR-0027 keeps")

# the footprint: the lip stands proud of the bin face (it cannot go flush: behind the face is 3 mm of wall and the 0.85 mm neck)
check("machine depth over the tray lips (mm)", bin_d + FLANGE_T, 251.0, bin_d + FLANGE_T <= 251.0, "247 elsewhere at the front")
check("machine depth, lip to a joint-frame post (mm)", bin_d + FLANGE_T + 3.0, 254.0, bin_d + FLANGE_T + 3.0 <= 254.0,
      "the box the machine needs on a shelf; the post stands 3 mm proud at the back (ADR-0027)")

print()
for name, value, limit, verdict, note in rows[_rows_from:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
print(f"tray hold: one magnet pair a tray at z {TRAY_MAG_Z}, {gap_mag:.1f} mm apart, {pull:.2f} N; pull-out about "
      f"{(pull + FRICTION_TRAY * TRAY_KG_FULL * g) / g * 1000:.0f} g; lip {FLANGE_T} mm, y {-IO_SHELL - FLANGE_T:.0f} to {-IO_SHELL:.0f}, to z {FLANGE_TOP:.0f}")
print(f"seated switch: D2F fixed in the lintel, case x centre + {sw_x0:.2f} to + {sw_x0 + SW[0]:.2f}, y {case_y0:.2f} to {case_y1:.2f}, z {sw_z0:.1f} to {sw_z1:.1f}; "
      f"lug shaft y {pocket_y1:.2f} to {shaft[0]:.2f}, z {shaft[1]:.1f} to {IO_SOLID_TO:.0f}; window and plug x + {pocket_x[0]:.2f} to + {pocket_x[1]:.2f}, z {win[0]:.1f} to {win[1]:.1f}, "
      f"plug y -3 to {PLUG_IN}, hole {PLUG_HOLE:.1f} at x + {press_x:.2f}; A trips at y {rd_trip[0]:.2f} to {rd_trip[1]:.2f}; "
      f"nose at x + {press_x:.2f}, z {sw_zc:.1f}, an M2 x {NOSE_RD[1]:g} with its seated point at y {rd_tip[0]:.2f} to {rd_tip[1]:.2f} (T-0228, drawn by T-0254), "
      f"boss {BOSS_D} across to y {boss_end:.2f}; lever hinge {SW_HINGE_IN:.2f} in, {SW_HINGE_UP} up")
print(f"Z home switch: x {HS_X[0]:.1f} to {HS_X[1]:.1f} from the mast, y {HS_Y[0]:.0f} to {HS_Y[1]:.1f}, hinge at y {HS_Y[1]:.1f}, A at y {ZH_A_Y:.2f}; holes' line b + {case_mid:.2f} "
      f"nominal, slotted +-{HS_SLOT}; case b + {zh_case(SW_OP)[0]:.2f} to b + {zh_case(SW_OP)[1]:.2f} nominal (T-0182 drew b + {case_mid - SW[1] / 2:.2f} to b + {case_mid + SW[1] / 2:.2f}); "
      f"fit the switch with the highest OP, at least {OP_ZH_MIN:.1f}; lever rides the ceiling along y {ZH_LINE[0]} to {ZH_LINE[1]:.0f}, lead-ins {ZH_LEAD} mm; "
      f"stop in the tower at x {HS_STOP_X[0]:.1f} to {HS_STOP_X[1]:.1f}, y {HS_STOP_Y[0]} to {HS_STOP_Y[1]:.0f} (bin frame), underside in the ceiling plane z {TOP:.0f}")
print(f"seated switch with the READ D2F (T-0228): A trips at y {rd_trip[0]:.2f} to {rd_trip[1]:.2f}, at rest no further out than y {rd_free_y:.2f}; the nose presses {rd_ratio:.3f} of A's travel; "
      f"M2 x 8 nose (was M2 x 6) seated point y {rd_tip[0]:.2f} to {rd_tip[1]:.2f} (T-0182's M2 x 6: 1.22 to 3.25), set with a {TRIP_OUT_RD} mm feeler (was {TRIP_OUT}); "
      f"window to x + {pocket_x_rd[1]:.2f}, lug shaft half-width {rd_shaft_x:.2f} (cad's _switch_room())")
# ---- T-0166 (ADR-0027): the wall that grows by columns: riding track motor, pinion, rack, cap, joint frame, cable loop ----
# Frame as above. N is the number of bin columns (2 = the starter, 3 = the MVP, 4 = the most one starter serves).
# Nothing here is drawn yet (cad, T-0167) and nothing is measured; B-006 (proposed) measures the rack and the seam.
# The drawn machine above (800 mm rails, 50 mm cap, belt) is left as it is until cad redraws it; this block is the
# envelope cad draws the new pieces to. `x` of a riding part is measured from the mast centre, + toward the cap.
_rows_0027 = len(rows)
N_COLS = (2, 3, 4)
MODULE = 1.0
PIN_T, PIN_FACE, PIN_LEN, PIN_OD = 20, 10.0, 20.0, 22.0   # KHK SS1-20A: 20 teeth, face 10, overall 20 (hub 10), outside 22 [verified: https://www.zoro.com/khk-usa-steel-spur-gears-ss1-20a/i/G604669976, 2026-12-05, via ADR-0027]
PIN_R = MODULE * PIN_T / 2                                # 10 mm pitch radius [derived]
RACK_TEETH = 69                                           # teeth in one 216 mm base (ADR-0027 section 1)
RACK_PITCH = bin_w / RACK_TEETH                           # 3.1304 mm
# The track motor. S-026 (48 mm body) cannot stand upright anywhere the rack can be reached (checks below), so the
# track gets the 39 mm motor of the same maker and frame. The lift keeps S-026.
TM_LEN, TM_SHAFT = 39.0, 24.0   # mm StepperOnline 17HS15-1504S1: body 42 x 42 x 39, shaft 5 x 24 with a 15 mm flat [verified: https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-63-74oz-in-1-5a-42x42x39mm-4-wires-w-1m-cable-connector-17hs15-1504s1, 2026-12-05]
TM_NM, TM_KG, TM_AMP = 0.45, 0.28, 1.5   # N m holding, kg, A per phase [verified: same page, 2026-12-05]; $9.13, 52 in stock in China, no US price shown
FLOOR_Z = -trough               # -67: inside floor of a base
FLOOR_GAP = 1.0                 # mm [assumed design value] between the shaft's end and the floor (the shaft turns; nothing passes under it)
LIFT_MOTOR_Y = (depth + clear / 2 - MOTOR_SQ / 2, depth + clear / 2 + MOTOR_SQ / 2)   # 196.35 to 238.65: the lift motor's sweep, from z -64 (cad/parts/retriever_envelope.py)
SADDLE_Y1 = TRACK_Y + 12.0      # 177: back of the track rail's saddles [cad: bin_shell.py SADDLE_W 24]
WHEEL_Z0 = -11.0 - RAIL / 2 - 10.2 / 2    # -26.1: underside of the cart's wheels [cad: retriever_envelope.py, WHEEL_T assumed]
RACK_TIP_Y = 194.0              # mm [assumed design value] tooth tips, on the curb's rear face, facing the corridor
CURB_Y0 = 180.0                 # mm [assumed design value] the curb's front face
CURB_TOP = FLOOR_Z + FLOOR_GAP + PIN_FACE + 2.0           # -54: curb 13 mm high; teeth from the floor to the top, 12 mm for a 10 mm pinion
PITCH_LINE_Y = RACK_TIP_Y - MODULE                        # 193
PRESSURE_DEG = 20.0             # degrees: standard basic rack, the KHK SS series' form [assumed] (cad draws the rack to it, T-0167)
BACKLASH_NOM = 0.45             # mm [assumed design value] drawn into the centre distance; was "about 0.25" in ADR-0027
TM_Y0 = PITCH_LINE_Y + PIN_R                              # 203: the axis for full-size teeth with NO backlash (ICD-01's figure before T-0189)
CENTRE_OPEN = BACKLASH_NOM / (2 * math.tan(math.radians(PRESSURE_DEG)))   # 0.62: the centre distance opened to give that backlash
TM_Y = TM_Y0 + CENTRE_OPEN                                # 203.62: the motor's and pinion's axis (T-0189; cad/parts/_rack.py AXIS_Y_FOR_BACKLASH)
TM_X0 = mot_x0 + R11_SQ + GAP                             # 64.7: the motor's near side, 2 mm past the reach motor (Amendment 3)
TM_XC = TM_X0 + MOTOR_SQ / 2                              # 85.85: axis, from the mast centre
TM_X1 = TM_X0 + MOTOR_SQ                                  # 107.0: the retriever's new overhang on the cap side (was 76.8)
TM_TIP_Z = FLOOR_Z + FLOOR_GAP                            # -66: shaft end, pointing down
TM_FACE_Z = TM_TIP_Z + TM_SHAFT                           # -42: motor face; the pinion (teeth -65 to -55, hub above) hangs below it
TM_TOP_Z = TM_FACE_Z + TM_LEN                             # -3
under_bins = trough - FLOOR_GAP - GAP                     # 64: floor to the bins' underside, less the two gaps

check("0027 track motor: body + shaft upright under the bins (mm)", TM_LEN + TM_SHAFT, under_bins, TM_LEN + TM_SHAFT <= under_bins,
      f"17HS15-1504S1; top at z {TM_TOP_Z:.0f}, {-TM_TOP_Z:.0f} mm under the bins")
check("0027 track motor: S-026 (48 mm) upright under the bins", MOTOR_LEN + TM_SHAFT, under_bins, MOTOR_LEN + TM_SHAFT > under_bins,
      "does NOT fit, on any side of the mast: reason the track motor is the 39 mm one", down=True)
# The lift motor bounds the RACK, which is fixed (tips at y 194.35 or less), not the riding axis: the axis is the rack's
# pitch line + the pitch radius + the backlash's opening. ADR-0027 Amendment 1 wrote this bound as "axis 203.35 or less"
# with no backlash; T-0189 restates it on the rack. Furthest back the axis could be, at this backlash:
axis_y_max = LIFT_MOTOR_Y[0] - GAP - MODULE + PIN_R + CENTRE_OPEN   # 203.97
check("0027 track motor's axis: inside the bound the lift motor sets on the rack (mm)", axis_y_max - TM_Y, 0.0, axis_y_max - TM_Y >= -1e-9,
      f"axis y {TM_Y:.2f}; rack tips at {RACK_TIP_Y:.0f} may go back to {LIFT_MOTOR_Y[0] - GAP:.2f}")
check("0027 track motor: could its body stand wholly in the corridor (front face behind y 194)", axis_y_max - MOTOR_SQ / 2, depth, axis_y_max - MOTOR_SQ / 2 < depth,
      "does NOT: any NEMA 17 on this pinion reaches under the bins, so its height is limited there. Growing the cap alone (ADR-0027 clause 5) could not fix S-026", down=True)
check("0027 track motor: room under the reach motor at the lowest pick (mm)", mot_bottom - GAP - TM_TIP_Z, TM_LEN + TM_SHAFT, mot_bottom - GAP - TM_TIP_Z < TM_LEN + TM_SHAFT,
      "does NOT fit under it: so the motor stands beyond the reach motor and the cap grows", down=True)
check("0027 track motor: clear of the reach motor along the wall (mm)", TM_X0 - (mot_x0 + R11_SQ), GAP, TM_X0 - (mot_x0 + R11_SQ) >= GAP - 1e-9)
check("0027 track motor: clear of the track rail's saddles (mm)", TM_Y - MOTOR_SQ / 2 - SADDLE_Y1, GAP, TM_Y - MOTOR_SQ / 2 - SADDLE_Y1 >= GAP)
check("0027 track motor: clear of the back cover (mm)", (depth + clear) - (TM_Y + MOTOR_SQ / 2), GAP, (depth + clear) - (TM_Y + MOTOR_SQ / 2) >= GAP)
check("0027 track motor: top under the bins (mm)", -TM_TOP_Z, GAP, -TM_TOP_Z >= GAP, f"it is under the rear pocket row from y {TM_Y - MOTOR_SQ / 2:.2f} to 194")
check("0027 rack curb: tooth tips clear of the lift motor's sweep (mm)", LIFT_MOTOR_Y[0] - RACK_TIP_Y, GAP, LIFT_MOTOR_Y[0] - RACK_TIP_Y >= GAP,
      "the curb is in front of the corridor, where only the wheels pass above it")
check("0027 rack curb: top under the cart's rear wheels (mm)", WHEEL_Z0 - CURB_TOP, GAP, WHEEL_Z0 - CURB_TOP >= GAP)
check("0027 rack curb: front face behind the saddles (mm)", CURB_Y0 - SADDLE_Y1, GAP, CURB_Y0 - SADDLE_Y1 >= GAP)
check("0027 rack curb: plastic behind the tooth roots (mm)", RACK_TIP_Y - 2.25 * MODULE - CURB_Y0, 8.0, RACK_TIP_Y - 2.25 * MODULE - CURB_Y0 >= 8.0)
check("0027 pinion: front edge clear of the saddles (mm)", TM_Y - PIN_OD / 2 - SADDLE_Y1, GAP, TM_Y - PIN_OD / 2 - SADDLE_Y1 >= GAP)
check("0027 pinion: overall length on the shaft (mm)", PIN_LEN, TM_SHAFT - 2.0, PIN_LEN <= TM_SHAFT - 2.0, "2 mm for the motor's boss")

# the pinion on rack over the whole travel; the cap carries a rack stub and grows
STRIKER_GAP = 5.0               # mm [assumed] ADR-0027 section 6: wall-end switch lever to the striker with the mast at the last column
# T-0180: the farthest the cart can ever go past the trip is a hard stop (the track motor's mount on a stop face in the
# cap), STOP_PAST mm on, set at assembly with a gauge (block "T-0180" below); at the stop the motor's body is still
# STOP_CLEAR from the cap's inner wall. T-0166 had 1.0 mm of travel after the trip plus GAP 2.0 to the wall: the same 3.0.
STOP_PAST = 2.5                 # mm [assumed design value] the trip to the hard stop
STOP_CLEAR = 0.5                # mm [assumed design value] the motor's body to the cap's inner wall with the cart on the hard stop
HOME_OVER = 3.0                 # mm travel left of the well while homing, at most: the stop post holds the cart inside it (block "T-0373" below) [assumed design value]
MESH_HALF = 2 * RACK_PITCH      # rack wanted each side of the pinion's axis: two teeth
STUB_TEETH = 22                 # teeth of the rack stub on the cap's base [assumed design value]
STUB_L = STUB_TEETH * RACK_PITCH                          # 68.9 mm
CAP_W_0027 = 82.0               # mm the end cap's new width [assumed design value]; was 50 (params.py ENCLOSURE_ENDCAP_MM, which sim and cad change)
pin_home = -well_from_edge - HOME_OVER + TM_XC            # 45.85: the pinion's axis at home, over base 1
check("0027 pinion on rack at home: axis less two teeth, from the first base's left edge (mm)", pin_home - MESH_HALF, 0.0, pin_home - MESH_HALF >= 0.0,
      "the tower base needs no rack")
for n in N_COLS:
    face = n * bin_w
    pin_far = face - P.PITCH_X_MM / 2 + STRIKER_GAP + STOP_PAST + TM_XC
    check(f"0027 pinion on rack at the hard stop, {n} columns: past the last face (mm)", pin_far + MESH_HALF - face, STUB_L, pin_far + MESH_HALF - face <= STUB_L,
          f"on the cap's stub; {STUB_L - (pin_far + MESH_HALF - face):.1f} mm spare")
    check(f"0027 pinion at the hard stop, {n} columns, with NO stub on the cap", pin_far - face, 0.0, pin_far - face > 0.0, "runs OFF the rack: reason for the stub", down=True)
cap_need_0027 = TM_X1 - P.PITCH_X_MM / 2 + STRIKER_GAP + STOP_PAST + STOP_CLEAR + P.ENCLOSURE_SHELL_MM
check("0027 end cap width needed (mm)", cap_need_0027, CAP_W_0027, cap_need_0027 <= CAP_W_0027 + 1e-9,
      f"was {P.ENCLOSURE_ENDCAP_MM:.0f}: a HEADLINE change (T-0166). T-0180 keeps 82: the motor stands {STOP_CLEAR} mm off the wall at the hard stop")
check("0027 end cap: rack stub inside it (mm)", STUB_L, CAP_W_0027 - P.ENCLOSURE_SHELL_MM, STUB_L + GAP <= CAP_W_0027 - P.ENCLOSURE_SHELL_MM)
check("0027 end cap prints (mm)", CAP_W_0027, 250, CAP_W_0027 <= 250)
check("0027 tower width needed: unchanged (mm)", tower_need, P.ENCLOSURE_TOWER_MM, tower_need <= P.ENCLOSURE_TOWER_MM, "nothing new rides on the tower side")
WHEEL_X = KP_ROW                # 20.0 mm: a wheel's axle from the mast centre along the wall, the plate's outer rows (T-0318, T-0336; was 22.5)
on_rail = P.PITCH_X_MM / 2 - STRIKER_GAP - STOP_PAST - WHEEL_X
check("0027 cart wheels still on the track rail at the hard stop: rail left past the axle (mm)", on_rail, 5.0, on_rail >= 5.0, "rails end flush with the last column")
width_0027 = {n: P.ENCLOSURE_TOWER_MM + n * bin_w + CAP_W_0027 for n in N_COLS}
travel_0027 = {n: n * bin_w - P.PITCH_X_MM / 2 + well_from_edge for n in N_COLS}
check("0027 track travel at 3 columns against the twin (mm)", travel_0027[3], P.TRAVEL_X_MM, abs(travel_0027[3] - P.TRAVEL_X_MM) < 0.01)
strike_0027 = {n: travel_0027[n] + STRIKER_GAP for n in N_COLS}

# the drive: resolution, torque, and the mesh across a seam
rot_dist_x = PIN_T * RACK_PITCH                           # 62.61 mm a turn
step_x = rot_dist_x / (200 * 16)
check("0027 track step against the placing budget (mm)", step_x, 0.75, step_x <= 0.75 / 20)
TRACK_KG = 2.5 + TM_KG + 0.03   # kg moved along the wall: 2.5 [assumed] ADR-0003, plus the riding motor [verified] and pinion [assumed]
TRACK_DRAG_N = 3.0              # N [assumed] wheels, the cable loop sliding in its lane, the pinion's own friction; B-006 and B-002 stage 2
need_x = TRACK_KG * REACH_ACCEL / 1000.0 + TRACK_DRAG_N
have_x = TM_NM * SPEED_TORQUE / (PIN_R / 1000.0)
check("0027 track drive: force margin at speed", have_x / need_x, 2.0, have_x / need_x >= 2.0,
      f"needs {need_x:.1f} N at {REACH_ACCEL:.0f} mm/s2, has {have_x:.1f} N at {SPEED_TORQUE} of holding torque; stall {TM_NM / (PIN_R / 1000.0):.0f} N")
SEAM_TOL = 0.15                 # mm [assumed] ADR-0027: tooth spacing across a seam; B-006 measures
CENTRE_TOL = 0.2                # mm [assumed] ADR-0027: rail in its saddles against the curb on the same base
WHEEL_PLAY = 0.05               # mm [assumed] play at one wheel row
WHEEL_SPAN_X = 2 * WHEEL_X      # 40 mm between the wheel rows along the wall
yaw_give = WHEEL_PLAY * TM_XC / WHEEL_SPAN_X              # the cart turning in its wheel play, seen at the pinion
arm_len = TM_XC - PLATE / 2                               # 53.35: the motor's mount reaching out from the cart
sep_n = need_x * math.tan(math.radians(PRESSURE_DEG))              # the mesh pushing pinion and rack apart
arm_give = sep_n * arm_len ** 3 / (3 * (E_PLA / CREEP) * (6 * 15 ** 3 / 12))   # a printed 15 x 6 mm arm as the worst mount [assumed]
centre_err = CENTRE_TOL + yaw_give + arm_give
lash_swing = 2 * math.tan(math.radians(PRESSURE_DEG)) * centre_err
lash_lo, lash_hi = BACKLASH_NOM - lash_swing, BACKLASH_NOM + lash_swing
pitch_drift = 2 * (math.pi * MODULE - RACK_PITCH)         # the rack is 0.36 % short of the pinion's pitch: over two teeth in mesh
check("0027 mesh across a seam: least backlash against the seam's tooth-spacing error (mm)", lash_lo, SEAM_TOL + pitch_drift, lash_lo >= SEAM_TOL + pitch_drift,
      f"so the pinion cannot bind at a seam {SEAM_TOL} mm out; backlash {lash_lo:.2f} to {lash_hi:.2f} (centre distance +-{centre_err:.2f})")
ARRIVE_REPEAT = 0.05            # mm [assumed] repeatability when always arriving from the same side
place_x = step_x + ARRIVE_REPEAT + SEAM_TOL + pitch_drift
# T-0189: the drawn backlash comes from the axis, and only from it (cad draws full-size teeth: thinning them by 0.45
# leaves 0.39 mm tips, under one line of a 0.4 mm nozzle). Check the axis gives it, the pinion's tips clear the rack's
# roots at the closest centre distance, and the old axis y 203 would bind.
lash_drawn = 2 * (TM_Y - TM_Y0) * math.tan(math.radians(PRESSURE_DEG))
check("T-0189 mesh: backlash given by the drawn axis (mm)", lash_drawn, BACKLASH_NOM, abs(lash_drawn - BACKLASH_NOM) < 1e-6,
      f"axis y {TM_Y:.2f} = pitch line {PITCH_LINE_Y:.0f} + {PIN_R:.0f} + {CENTRE_OPEN:.2f}")
tip_clear = (TM_Y - centre_err - PIN_OD / 2) - (RACK_TIP_Y - 2.25 * MODULE)
check("T-0189 mesh: pinion tips over the rack's roots at the closest centre distance (mm)", tip_clear, 0.25 * MODULE, tip_clear >= 0.25 * MODULE,
      f"{(TM_Y - PIN_OD / 2) - (RACK_TIP_Y - 2.25 * MODULE):.2f} nominal; the standard 0.25 m clearance")
lash_old = 2 * math.tan(math.radians(PRESSURE_DEG)) * (-centre_err)
check("T-0189 mesh with the axis at y 203 (no backlash drawn): least backlash (mm)", lash_old, SEAM_TOL + pitch_drift, lash_old < SEAM_TOL + pitch_drift,
      "does NOT hold: the pinion jams at the closest centre distance. Reason the axis is 203.62", down=True)
check("0027 placing along the wall, one-sided arrival, a seam re-made and not recalibrated (mm)", place_x, 0.75, place_x <= 0.75,
      "inside ICD-01's +-0.75")
check("0027 placing along the wall WITHOUT one-sided arrival (mm)", place_x + lash_hi, 0.75, place_x + lash_hi > 0.75,
      "does NOT hold: arriving from one side is a requirement on fw and app, not an option", down=True)
wheel_n = (need_x * (PITCH_LINE_Y - TRACK_Y) + sep_n * TM_XC) / WHEEL_SPAN_X
check("0027 drive's turning moment on the cart: force at a wheel row (N)", wheel_n, 50.0, wheel_n <= 50.0, "[assumed limit]; the pinion is 28 mm behind the rail and 86 mm along it")

# the joint frame: one printed L per column seam (ADR-0027 section 2)
POST_T, POST_W, POST_H = 6.0, 20.0, 200.0   # mm [assumed design value] post: 3 mm in the back covers' plane (y 241 to 244) and 3 mm proud of it
STRUT_T, STRUT_W = 5.0, 20.0                # mm strut in the lids' thickness (ADR-0018 as drawn: 5 mm)
FRAME_Y = (-2.0, depth + clear + P.ENCLOSURE_SHELL_MM + (POST_T - 3.0))   # -2 (1 mm back from the front face) to 247
FRAME_Z = (0.0, P.BLOCKS_HIGH * P.PITCH_Z_MM + STRUT_T)                   # 0 (the base's rear wall) to 205
check("0027 joint frame prints in one piece: front to back (mm)", FRAME_Y[1] - FRAME_Y[0], 250, FRAME_Y[1] - FRAME_Y[0] <= 250 - 1.0,
      "1 mm inside the A1 design limit; two pieces since T-0332, each shorter")
check("0027 joint frame prints in one piece: height (mm)", FRAME_Z[1] - FRAME_Z[0], 250, FRAME_Z[1] - FRAME_Z[0] <= 250 - 1.0)
TOP_LOAD_KG = 5.0               # kg on a lid's rear edge right over a post: ADR-0018's figure (T-0153 restates it as about 2)
post_n = (TOP_LOAD_KG + 0.332 + 0.1) * g                  # + one lid's worth of rear edges (332 g, T-0124) and 216 mm of rail [assumed 0.1 kg]
def post_buckle_n(t, channel=None, pocket=None):
    """N a post t deep carries: Euler's column, pinned both ends, creep modulus (the careful reading). `channel` (wide, deep) is the wires' groove down its
    front, `pocket` the plug's room in its foot, as cad's `plug_pocket()` cuts it: (wide, deep, tall), its sole, the left edge's lip (along x, behind the
    front) and the side toward the middle at 45 degrees. By Timoshenko's energy method with the sine for the shape, as cad's own test on the solid takes it.
    The three bars over the pocket are not counted."""
    def second_moment(cut, n=600):                                          # mm4 about the section's own middle; cut(y): mm of width gone, y from the front
        a = [((k + 0.5) * t / n, POST_W - cut((k + 0.5) * t / n)) for k in range(n)]
        mid = sum(y * w for y, w in a) / sum(w for _, w in a)
        return sum(w * ((y - mid) ** 2 + (t / n) ** 2 / 12) for y, w in a) * t / n
    along = second_moment(lambda y: channel[0] if channel and y < channel[1] else 0.0)
    foot, room = along, (0.0, 0.0)
    if pocket:
        (wide, deep, tall), sole, lip = pocket
        foot, room = second_moment(lambda y: wide + deep - y - (lip[0] if y > lip[1] else 0.0) if y < deep else 0.0), (sole, sole + tall)
    zs = [(k + 0.5) * POST_H / 400 for k in range(400)]
    weak = sum(2 / 400 * math.sin(math.pi * z / POST_H) ** 2 / (foot if room[0] < z < room[1] else along) for z in zs)
    return math.pi ** 2 * (E_PLA / CREEP) / weak / POST_H ** 2
POST_CUT = (lambda c: {"channel": (c["CH_W"]["post"], c["CH_DEEP"]), "pocket": (c["PLUG_POCKET"], c["PLUG_SOLE"], c["PLUG_LIP"])})(cad_part("bin_shell.py")[1])
post_full, post_drawn = post_buckle_n(POST_T), post_buckle_n(POST_T, **POST_CUT)     # 133, 114 N; the channel (T-0270) and the pocket (T-0309) are counted since T-0607
check("0027 joint frame post: buckling load over 5 kg on top, times", post_drawn / post_n, 2.0, post_drawn / post_n >= 2.0,
      f"{post_drawn:.0f} N against {post_n:.0f} N, with the wires' channel and the plug's pocket as drawn; {post_full / post_n:.2f} times as a plain bar")
check("0027 joint frame post as a plain 3 mm strip", post_buckle_n(3.0) / post_n, 2.0, post_buckle_n(3.0) / post_n < 2.0,
      f"does NOT carry it ({post_buckle_n(3.0):.0f} N): reason the post stands 3 mm proud of the back covers", down=True)
check("0027 machine depth at a post (mm)", FRAME_Y[1] + P.ENCLOSURE_SHELL_MM, 250, FRAME_Y[1] + P.ENCLOSURE_SHELL_MM <= 250, "247 elsewhere")
vary_0027 = max(vary, max(guide_new.values()) - min(guide_new.values()))
strut_len = MAST_Y                                         # bin front to the rail's centre
front_give = shelf_mm_per_n / stiffer_used * CREEP         # the bin fronts with land webs, after creep (as ADR-0027 section 2)
strut_give = strut_len / ((E_PLA / CREEP) * STRUT_T * STRUT_W)
frame_give = front_give + strut_give
# One give rule (T-0180), the one ADR-0016 Amendment 2 already states for the mast (ruling T-0164) and part 11 applies:
# the part of the give that is the same at every visit (rows, the touch force itself) may use all of TH-H2, because
# touch calibration takes it out; the part that is noise (the trip-force spread TRIP_SCATTER_N) must stay under half.
# T-0166 held the whole give to half. ADR-0027 replaces the one 800 mm rail of part 11 with pieces on joint frames,
# so these two rows are the follower's give as it will be built; part 11's rows stay as the record of the 800 mm rail.
span_starter = bin_w - (rail_x0 + SOCKET_L / 2)            # tower socket's centre to the first frame
piece_give = max(bin_w, span_starter) ** 3 / (48 * E_ALU * RAIL_I)
give_0027 = frame_give + piece_give                        # mm per N at the mast top, mid-span of the longest piece
rep_0027 = vary_0027 * give_0027 * arm
scat_0027 = TRIP_SCATTER_N * (TRACK_Y - P.FRONT_ROW_Y_BIN_MM) / GUIDE_H * give_0027 * arm
check("0027 top rail on joint frames: repeatable cup height change (um)", rep_0027 * 1000, TOUCH_SD * 1000, rep_0027 < TOUCH_SD,
      f"all of TH-H2 (one rule, T-0164 and T-0180); {vary_0027 * frame_give * arm * 1000:.1f} of it the frame ({front_give * 1000:.1f} um/N bin fronts + "
      f"{strut_give * 1000:.1f} strut), the rest the piece, longest span {max(bin_w, span_starter):.0f} mm; the same at 2, 3 and 4 columns. Clip joint and lintel not in it: B-005")
check("0027 top rail on joint frames: scatter at a touch (um)", scat_0027 * 1000, TOUCH_SD * 1000 / 2, scat_0027 < TOUCH_SD / 2,
      f"{TRIP_SCATTER_N} N of trip-force spread; half of TH-H2, as part 11 and the beam (part 13)")
RAIL_STARTER, RAIL_ADDON = bin_w * 2 - rail_x0, bin_w     # 543 and 216 mm
check("0027 rail pieces: starter (mm)", RAIL_STARTER, 543.0, abs(RAIL_STARTER - 543.0) < 0.01)

# the cable loop in the starter's floor, one chain for 2, 3 and 4 columns (ADR-0027 section 4)
LOOP_FIX_X = cad_part("bin_shell.py")[1]["LOOP_FIX_X"]   # 416 mm [assumed design value] fixed end, 16 mm inside the starter's right face: read from cad (T-0406; was 425, typed here)
LANE_FIX_Y, LANE_MOVE_Y = (85.0, 100.0), (138.0, 153.0)   # mm [assumed design value] floor lanes: fixed run, moving run. Their outer edges are the room kept clear; the runs as drawn lie at y 94.2 and 143.4 in it
_env = cad_part("retriever_envelope.py")[1]
LOOP_R = (_env["LOOP_LANE_Y"] - cad_part("bin_shell.py")[1]["LOOP_FIX_Y"]) / 2     # 24.6: half the distance between the two drawn runs (T-0445; was 26.5 from the lanes)
LOOP_ENDS, LOOP_HALF_H = 20.0, 7.5   # mm one end link, straight and held, at each end of the chain; half the chain's height across its bend [verified: cad/bought/drag_chain.py's pages, via T-0445]
LOOP_ARM_X = _env["LOOP_ARM_X"]    # (43, 60) mm the arm along the wall, from the mast centre toward the cap: between the cart plate and the track motor. Read from cad
LOOP_MOUTH_X = _env["LOOP_MOUTH_X"]   # 61 mm the chain's moving end as drawn, 1 past the arm (was taken as 44, T-0393)
CHAIN_LEN = 600.0               # mm [assumed design value]; S-039 is 1 m
LOOP_MARGIN = 5.0               # mm [assumed] the bend's outside to the tower base's end wall
def loop_bend_x(x_move, length=CHAIN_LEN):
    """x where the bend starts (its straight runs end), for the moving end at x_move."""
    return (LOOP_FIX_X + x_move + math.pi * LOOP_R - length) / 2
check("0027 cable loop radius against the chain's rated radius (mm)", LOOP_R, CHAIN_RATED_BEND, LOOP_R >= CHAIN_RATED_BEND and LOOP_R >= TUBE_RATED_BEND)
check("0027 cable loop: moving lane in front of the saddles, clear of curb and motor (mm)", SADDLE_Y1 - 24.0 - LANE_MOVE_Y[1], 0.0, LANE_MOVE_Y[1] <= SADDLE_Y1 - 24.0 and LANE_MOVE_Y[1] < CURB_Y0)
check("0027 cable loop: arm between the cart plate and the track motor (mm)", TM_X0 - LOOP_ARM_X[1], GAP, PLATE / 2 + GAP <= LOOP_ARM_X[0] and LOOP_ARM_X[1] + GAP <= TM_X0,
      "a 17 mm arm at y 136 to 151, in front of the rail; the reach motor is behind it in the corridor")
home_move = -well_from_edge - HOME_OVER + LOOP_MOUTH_X
bend_home = loop_bend_x(home_move)
loop_left = bend_home - LOOP_R - LOOP_HALF_H              # -74.96: the bend's outside at homing's farthest
check("0027 cable loop at home: bend left of the moving end link (mm)", home_move - LOOP_ENDS - bend_home, 0.0, bend_home <= home_move - LOOP_ENDS)
check("0027 cable loop at home: bend inside the tower base (mm)", loop_left - wall_x0, LOOP_MARGIN, loop_left - wall_x0 >= LOOP_MARGIN)
slide = {}
for n in N_COLS + (5,):
    far_move = n * bin_w - P.PITCH_X_MM / 2 + STRIKER_GAP + STOP_PAST + LOOP_MOUTH_X
    bend_far = loop_bend_x(far_move)
    slide[n] = far_move - bend_far
    if n in N_COLS:
        check(f"0027 cable loop at the hard stop, {n} columns: bend short of the fixed end link (mm)", LOOP_FIX_X - LOOP_ENDS - bend_far, 0.0, bend_far <= LOOP_FIX_X - LOOP_ENDS,
              f"moving run lying in its lane: {slide[n]:.0f} mm")
    else:
        check("0027 cable loop at 5 columns", LOOP_FIX_X - LOOP_ENDS - bend_far, 0.0, bend_far > LOOP_FIX_X - LOOP_ENDS, "does NOT reach: one starter serves at most four columns", down=True)
chain_lo = max(LOOP_FIX_X - home_move, (4 * bin_w - P.PITCH_X_MM / 2 + STRIKER_GAP + STOP_PAST + LOOP_MOUTH_X) - LOOP_FIX_X) + math.pi * LOOP_R + 2 * LOOP_ENDS
chain_hi = LOOP_FIX_X + home_move + math.pi * LOOP_R - 2 * (wall_x0 + LOOP_MARGIN + LOOP_R + LOOP_HALF_H)
check("0027 cable loop: 600 mm chain inside the range that serves 2 to 4 columns (mm)", CHAIN_LEN, chain_hi, chain_lo <= CHAIN_LEN <= chain_hi, f"{chain_lo:.0f} to {chain_hi:.0f}")

# ---- T-0180: the wall-end switch on the cart, the striker in the cap, the hard stop ----------------------------------
# The switch is register row S-015's D2F hinge-lever switch (part 14's constants). It rides BEHIND the track motor, in
# the trough keep-out that the cart sweeps along every base (ICD-01 section 6), lever toward the cap; nothing fixed in a
# base stands there. Case on edge: its 6.5 mm (lever side) along x, its 12.8 mm length up z with the lever's hinge at
# the top, its 5.8 mm (the mounting holes' axis) along y, two M2 screws along y into a web on the motor's mount, in holes
# slotted along x. The striker is a printed LEAF standing on the cap base's floor: the lever trips on it, and past the
# lever's guaranteed overtravel (0.55 mm) the leaf bends instead of the lever. The cart can never go further than the
# HARD STOP, the motor's mount meeting a stop face on the cap base, STOP_PAST after the trip; the switch is set in its
# slots on the bench, by calipers, so it trips that far before the stop (T-0330; T-0180's 2.5 mm hex key in the cap cannot
# be used: no key reaches the switch's screws there, T-0305).
# x is from the mast centre (+ toward the cap) for the cart, and in the bin frame for the cap's parts at N columns.
# SW_OF_MAX (0.25 N) is part 14's, read from the same sheet [verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-09, via finding T-0129]
LEVER_YIELD = 205.0             # MPa [assumed] 304 stainless annealed, the softest temper it could be; the sheet names no temper
WE_Y = 233.0                    # mm [assumed design value] the case's centre across its 5.8 mm, behind the motor
WE_TOP_Z = -2.0                 # mm the case's top end, GAP under the bins' plane (it runs under the corridor, not the bins)
WEB_T = 3.0                     # mm [assumed design value] the mount's web the case is screwed to, in front of it
M2_HEAD = 1.3                   # mm [assumed] a low M2 head standing behind the case
SET_TOL = 0.2                   # mm the trip set too LATE by at most this (nearer the stop): the bench setting's budget below, 0.19, rounded up; was [assumed] for a hex key
# T-0330: the bench setting. On the cap base, from one rule across its joint face, the calipers' rod reads the leaf's face at the
# lever's height and the stop face: D (9.0 drawn). On the mount, from one rule flat on the motor's far side, it reads the plate's far
# edge (the bumper) and the lever at its click: that difference is made D - 2.5. A rule's thickness and the calipers' zero cancel.
SET_READ = 4 * 0.02             # mm [assumed] four rod readings, each repeating to +-0.02 (B-006's calipers row)
SET_SQUARE = 30.0 * 0.002       # mm [assumed] lever and bumper are 30 mm apart in height: 1 mrad for the motor's side under the rule, 1 for the mount as it hangs in the wall
SET_ACCEPT = 0.05               # mm [assumed design value] read again with the screws tight; outside this either way, set it again
SET_OVERRUN = 0.03              # mm [assumed] the rod run on past the click: the lever reads deeper than it trips, so it trips early, never late
SET_TOUCH_N = 0.02              # N [assumed] the rod's push on the leaf (2 g), which bends it away: D reads short, so the trip is early, never late
SET_LATE = SET_READ + SET_SQUARE + SET_ACCEPT
LEAF_SEAT_TOL = 0.3             # mm [assumed] leaf face to stop face, both printed in the cap base: taken up by the slots
LEAF_TOP = -10.0                # mm [assumed design value] the leaf's top; it stands from the cap base's floor (z -67)
E_SPREAD = 0.3                  # [assumed] PLA's modulus taken 30 % either side of E_PLA (printing, temperature, material)
LAYER_MPA = 20.0                # MPa [assumed] PLA across its layers; the leaf stands up, so it bends across them
RUN_ON = 0.2                    # mm [assumed] margin on the search's stop for the cart's own spring and a late reading
MW_STEP = 0.5                   # mm MEASURE_WALL's step: it stops at most this far past the trip [derived: finding T-0169, machine.cfg wall_step]
MW_SPEED = 40.0                 # mm/s its stepping speed [assumed: machine.cfg stepper_x homing_speed]; travel 200 mm/s (f_xy 12000)
MW_TRAVEL = 200.0
WE_WIN = P.WALL_REMAINDER_FAULT_MM   # 10: MEASURE_WALL looks for the trip this far either side of each nominal (ICD-03, T-0169)

case_z = (WE_TOP_Z - SW[0], WE_TOP_Z)                      # -14.8 to -2
case_y = (WE_Y - SW[2] / 2, WE_Y + SW[2] / 2)              # 230.1 to 235.9
web_y0 = case_y[0] - WEB_T
lever_w = SW_LEVER_W * SW_LEVER_T ** 2 / 6
check("T-0180 wall-end switch: behind the track motor (mm)", case_y[0] - WEB_T - (TM_Y + MOTOR_SQ / 2), GAP, web_y0 - (TM_Y + MOTOR_SQ / 2) >= GAP,
      f"web y {web_y0:.1f} to {case_y[0]:.1f}, case y {case_y[0]:.1f} to {case_y[1]:.1f}")
check("T-0180 wall-end switch: screw heads in front of the base's rear wall (mm)", (depth + clear) - (case_y[1] + M2_HEAD), GAP, (depth + clear) - (case_y[1] + M2_HEAD) >= GAP,
      "the cart's mast foot comes to 239; the switch is at x +88 to +101, beside it")
check("T-0180 wall-end switch: under the bins' plane, in the trough keep-out (mm)", -case_z[1], GAP, -case_z[1] >= GAP and case_z[0] > -64.0,
      f"case z {case_z[0]:.1f} to {case_z[1]:.1f}; ICD-01 section 6: nothing fixed behind y 128 above z -64 in any base")
check("T-0180 a rigid striker: the lever pushed past its overtravel at the hard stop (mm)", STOP_PAST + SET_TOL, SW_OT, STOP_PAST + SET_TOL > SW_OT,
      "does NOT hold: reason the striker is a leaf", down=True)
check("T-0180 a rigid striker with the stop at the lever's overtravel: room for the search (mm)", SW_OT - SET_TOL, MW_STEP + RUN_ON, SW_OT - SET_TOL < MW_STEP + RUN_ON,
      "does NOT hold: the lever alone cannot take the search's 0.5 mm step. Reason for the leaf", down=True)
# The leaf is sized for the READ lever (T-0228): A is SW_A = 13.95 from the hinge end, 1.15 past the case's far end. T-0255 re-sized
# it, cad draws it from the WE_RD_* names (T-0254), and T-0297 retired the names and rows of T-0180's own leaf (2.0 x 8 mm, a
# 10.8 mm lever, datum +94.0, slots +-3.0): its figures stay as the first try below, where it fails.
rd_we_tip_z = WE_TOP_Z - SW_A                              # -15.95: A, where the lever meets the leaf


def we_leaf(t, b, datum_x, slot, stop_past, bench=False, tip_z=rd_we_tip_z):
    """The rows for a leaf t (along x) by b (along y) standing from the floor to the lever's tip at tip_z, the switch's
    datum at datum_x slotted +-slot, the hard stop stop_past after the trip; `bench`: set by calipers (T-0330), so the trip can be
    `early` by more than SET_TOL, else by SET_TOL as T-0180's hex key was taken. Returns {row: (value, limit, ok)} and figures."""
    length = tip_z - FLOOR_Z
    k = 3 * E_PLA * (b * t ** 3 / 12) / length ** 3
    k_lo, k_hi = k * (1 - E_SPREAD), k * (1 + E_SPREAD)
    pre = SW_OF_MAX / k_lo
    arm = SW_A - SW[0] / 2
    f_max = LEVER_YIELD * lever_w / arm
    early = SET_LATE + SET_OVERRUN + SET_TOUCH_N / k_hi if bench else SET_TOL     # with the stiffest leaf, which is what loads the lever most
    f_stop = SW_OF_MAX + k_hi * (stop_past + early - SW_OT)
    need = (-SW_OP_TOL - LEAF_SEAT_TOL, SW_OP_TOL + LEAF_SEAT_TOL + pre)
    room = stop_past - SET_TOL - pre
    trip_x = datum_x + SW_OP
    mpa = 6 * f_stop * length / (b * t ** 2)
    rows_ = {
        "free lever inside the retriever's overhang (mm)": (datum_x + need[1] + SW_FP, TM_X1, datum_x + need[1] + SW_FP <= TM_X1 + 1e-9),
        "slots take every setting (mm either way)": (max(-need[0], need[1]), slot, max(-need[0], need[1]) <= slot),
        "clear of the drop bracket and the reach motor (mm)": (datum_x + need[0] - SW[1] / 2 - (mot_x0 + R11_SQ), GAP,
                                                              datum_x + need[0] - SW[1] / 2 - (mot_x0 + R11_SQ) >= GAP),
        "leaf's bend before the trip inside the slots' reach (mm)": (pre, slot - SW_OP_TOL - LEAF_SEAT_TOL, pre <= slot - SW_OP_TOL - LEAF_SEAT_TOL),
        "force on the lever with the cart on the hard stop (N)": (f_stop, f_max / 1.2, f_stop <= f_max / 1.2),
        "leaf's stress at the hard stop, across its layers (MPa)": (mpa, LAYER_MPA / 1.5, mpa <= LAYER_MPA / 1.5),
        "room from the trip to the hard stop, least, against the search's stop (mm)": (room, MW_STEP + RUN_ON, room >= MW_STEP + RUN_ON),
        "leaf covers the lever across y (mm each side)": ((b - SW_LEVER_W) / 2, 1.5, (b - SW_LEVER_W) / 2 >= 1.5),
        "leaf clear of the track motor across y (mm)": ((WE_Y - b / 2) - (TM_Y + MOTOR_SQ / 2), GAP, (WE_Y - b / 2) - (TM_Y + MOTOR_SQ / 2) >= GAP),
        "leaf stands over the lever's tip (mm)": (LEAF_TOP - tip_z, 2.0, LEAF_TOP - tip_z >= 2.0),
    }
    for n in N_COLS:
        face = n * bin_w
        trip_mast = face - P.PITCH_X_MM / 2 + STRIKER_GAP
        leaf_back = trip_mast + trip_x + t + pre + stop_past + (SET_LATE + SET_OVERRUN + SET_TOUCH_N / k_lo if bench else SET_TOL) - SW_OT
        inner = face + CAP_W_0027 - P.ENCLOSURE_SHELL_MM
        tol = n * P.SEAM_TOLERANCE_MM + lash_hi + SET_TOL + pre
        rows_[f"leaf at {n} columns, bent as far as it goes, short of the cap's wall (mm)"] = (inner - leaf_back, GAP, inner - leaf_back >= GAP)
        rows_[f"the trip at {n} columns against MEASURE_WALL's window (mm)"] = (tol, WE_WIN, tol <= WE_WIN - 5.0)
        rows_[f"hard stop at {n} columns: motor clear of the cap's wall (mm)"] = (inner - (trip_mast + stop_past + TM_X1), STOP_CLEAR,
                                                                                    inner - (trip_mast + stop_past + TM_X1) >= STOP_CLEAR - 1e-9)
    return rows_, {"k": k, "k_lo": k_lo, "k_hi": k_hi, "pre": pre, "f_stop": f_stop, "f_max": f_max, "room": room, "trip_x": trip_x,
                   "length": length, "mpa": mpa, "early": early}


WE_RD_LEAF_T, WE_RD_LEAF_B = 1.8, 8.0   # mm [assumed design value, T-0255] the leaf for the read lever: 1.8 thick (along x), 8 wide (y 229 to 237)
WE_RD_DATUM_X = 93.7            # mm [assumed design value, T-0255] the switch's datum from the mast (T-0180: 94.0): the softer leaf bends further before the trip
WE_RD_SLOT = 3.2                # mm [assumed design value, T-0255] the holes slotted this far either way (T-0180: 3.0)
WE_RD_STOP_PAST = STOP_PAST     # 2.5 mm: the hard stop stays where cad drew it (the cap and its stop face unchanged)
WE_RD_TRIP_X = WE_RD_DATUM_X + SW_OP   # 100.5: where A is when it trips, the mast at the trip
T0180 = (94.0, 3.0)             # mm: the datum and slots of T-0180's design, the record the tries below start from
we_tries = [("T-0180 as sized", 2.0, 8.0, *T0180, STOP_PAST)] + \
           [(f"T-0228 tried {t} x {b:g}", t, b, *T0180, STOP_PAST) for t, b in ((2.0, 6.0), (1.8, 8.0), (1.8, 6.0), (2.0, 5.0))] + \
           [("a 2.0 mm hex key's stop, 2.0 x 8", 2.0, 8.0, *T0180, 2.0),
            ("a 2.0 mm hex key's stop, 2.0 x 7.5", 2.0, 7.5, *T0180, 2.0),
            ("1.8 x 8, datum 93.7, slots +-3.2 (chosen)", WE_RD_LEAF_T, WE_RD_LEAF_B, WE_RD_DATUM_X, WE_RD_SLOT, WE_RD_STOP_PAST, True)]
we_try_out = []
for label, t, b, dx, sl, sp, *bench in we_tries:
    r_, f_ = we_leaf(t, b, dx, sl, sp, *bench)
    bad = [k for k, (v, lim, ok) in r_.items() if not ok]
    we_try_out.append((label, f_, bad))
check("T-0255 no change of the leaf's section alone (T-0228's four tries) satisfies every row with the read lever", sum(1 for lb, f_, bad in we_try_out[1:5] if not bad), 0,
      all(bad for lb, f_, bad in we_try_out[1:5]), "; ".join(f"{lb}: fails {bad[0]}" for lb, f_, bad in we_try_out[1:5] if bad), down=True)
we_rd_rows, we_rd = we_leaf(WE_RD_LEAF_T, WE_RD_LEAF_B, WE_RD_DATUM_X, WE_RD_SLOT, WE_RD_STOP_PAST, bench=True)
for name, (v, lim, ok) in we_rd_rows.items():
    check(f"T-0255 leaf for the read lever: {name}", v, lim, ok, "")
# T-0287: the rows above take the leaf's bend at the lever's tip A. Over A the leaf is unloaded and straight, so its free end
# goes further by its slope there: for a cantilever pushed at a, v(L) = v(a) x (1 + 3 (L - a) / (2 a)).
WE_RD_FREE_L = LEAF_TOP - FLOOR_Z                                   # 57: the leaf's whole height
we_rd_early_lo = SET_LATE + SET_OVERRUN + SET_TOUCH_N / we_rd["k_lo"]   # 0.33: the trip early at most with the softest leaf, which is the one that bends furthest
we_rd_bend = we_rd["pre"] + WE_RD_STOP_PAST + we_rd_early_lo - SW_OT    # 3.64: its bend at A with the cart on the hard stop (3.51 before T-0330)
we_rd_free_more = we_rd_bend * 1.5 * (WE_RD_FREE_L - we_rd["length"]) / we_rd["length"]     # 0.61 further at the free end
we_rd_wall_a = we_rd_rows[f"leaf at {N_COLS[0]} columns, bent as far as it goes, short of the cap's wall (mm)"][0]
check("T-0287 leaf for the read lever: its FREE END, bent as far as it goes, short of the cap's wall (mm)", we_rd_wall_a - we_rd_free_more, GAP,
      we_rd_wall_a - we_rd_free_more >= GAP, f"{we_rd_wall_a:.2f} at the lever's tip ({we_rd['length']:.2f} over the floor); the free end, {WE_RD_FREE_L:.0f} up, "
      f"bends {we_rd_free_more:.2f} further than the {we_rd_bend:.2f} there; the same at 2, 3 and 4 columns")
STOP_AREA = 8.0 * 8.0           # mm2 [assumed design value] the mount's bumper on the stop face
check("T-0180 hard stop: the track motor's stall on the stop face (MPa)", TM_NM / (PIN_R / 1000.0) / STOP_AREA, LAYER_MPA / 4,
      TM_NM / (PIN_R / 1000.0) / STOP_AREA <= LAYER_MPA / 4, f"{TM_NM / (PIN_R / 1000.0):.0f} N at full current on {STOP_AREA:.0f} mm2; the stop is pushed in compression")
ke = {v: 0.5 * TRACK_KG * (v / 1000.0) ** 2 * 1000 for v in (MW_SPEED, MW_TRAVEL)}
check("T-0180 hard stop met at the search's speed: energy (mJ)", ke[MW_SPEED], 5.0, ke[MW_SPEED] <= 5.0, "a dead switch or a missing leaf ends here: a stall, steps lost, so HOME after")
check("T-0180 hard stop met at travel speed: energy (mJ)", ke[MW_TRAVEL], 5.0, ke[MW_TRAVEL] > 5.0,
      "does NOT hold: the cart must never run at travel speed where the stop can be (fw, T-0223: an unmeasured wall, a dead switch)", known=True)

# ---- T-0373: the X home switch, what presses it and what holds it ----------------------------------------------------
# The same D2F as at the wall's end and set the same way up, but fixed in the tower base: on edge, hinge at the TOP, lever's tip A
# DOWN, lever toward the cart. The striker is the bought cart plate's left edge, so nothing is added to the cart. The plate is only
# 3 mm thick and A stands 1.15 past the case's end, so at the right height the plate meets the lever and never the case.
# What holds it is a printed STEM: two legs standing on the tower base's floor, one each side of the groove its wires come in, a
# solid head on them and on that a 3 mm WEB with the switch's two slots. The stem bends once the trip is past. The web's edge
# beside the lever is a NIB that the plate meets HOME_NIB after the trip: from there the plate pushes the nib and not the lever.
# A STOP POST in front of the track rail stops the plate itself, if the switch never trips, before the lift motor reaches the wall.
# x is in the bin frame, the mast at -well_from_edge (-37) when the switch trips. All printed sizes are [assumed design value]s.
_x_sec = re.search(r"^\[stepper_x\]\n(.*?)(?=^\[)", (Path(__file__).resolve().parents[2] / "simulation" / "klipper" / "config" / "machine.cfg").read_text(), re.M | re.S).group(1)
XH_SPEED, XH_TURN = (float(re.search(rf"^{key}:\s*([\d.]+)", _x_sec, re.M).group(1)) for key in ("homing_speed", "rotation_distance"))   # 40 mm/s, 62.61 mm [read from machine.cfg]
XH_LEG_T, XH_LEG_W, XH_LEG_GAP = 2.4, 6.0, 4.0    # mm a leg along x (it bends this way), along y, and the gap the groove's wires rise in
XH_STEM_X = -75.0               # mm the legs' middle
XH_Y = 185.5                    # mm the legs' and the web's middle: cad's groove (bin_shell.py XHOME)
XH_WEB_T = WEB_T                # 3 mm, as the wall-end switch's web: the same M2 x 10 and nut
XH_NIB_X = -69.7                # mm the nib's face, the stem unbent
XH_NIB_Z = (-11.5, -5.0)        # mm the nib, over and under all of the plate's edge
HOME_NIB = P.CARD_THICKNESS_MM   # 0.305 mm the plate meets the nib this far after the trip: set with a strip of a Magic card between them, behind the lever (its room: home_strip.py, T-0393) [verified: simulation/twin/params.py, a card's thickness]
XH_SET_TOL = 0.10               # mm [assumed] that setting: the card's own +-0.01, the click overrun by 0.03, the screws as they tighten 0.05
XH_A_Z = -7.3                   # mm the lever's tip A
XH_SLOT = 1.8                   # mm the two holes are slotted this far either way along x
XH_POST_X = -72.2               # mm the stop post's face
XH_POST_Y = (136.0, 150.0)      # mm the post along the plate's edge, in front of the rail
XH_POST_D = 18.0                # mm the post through x under z -48, where the cable loop's room begins and its face stands back
XH_PRINT = 0.3                  # mm [assumed] nib face to post face, both printed in the tower base (LEAF_SEAT_TOL's figure)
XH_PLATE_Z_TOL = 0.3            # mm [assumed] the cart plate higher or lower than drawn over the tower base's floor: saddles, rail, wheels, spacers. B-002 step 45 reads the plate

xh_edge = -well_from_edge - KP_SIDE / 2                              # -69.75: the plate's left edge at the well
_xh_i = 2 * XH_LEG_W * XH_LEG_T ** 3 / 12


def xh_k(z, spread=0.0):
    """N/mm the stem gives, pushed at height z; its solid head and web are taken as no stiffer than the legs."""
    return 3 * E_PLA * (1 + spread) * _xh_i / (z - FLOOR_Z) ** 3


xh_pre = (SW_RF_MIN / xh_k(XH_A_Z, E_SPREAD), SW_OF_MAX / xh_k(XH_A_Z, -E_SPREAD))   # the stem's bend when the lever trips, least and most
xh_trip_edge = tuple(XH_NIB_X - pre + HOME_NIB for pre in xh_pre)     # the plate's edge at the trip
XH_DATUM_X = XH_NIB_X + HOME_NIB - SW_OP                              # -76.195: the holes' line for a switch at the nominal OP
XH_CASE_Z = (XH_A_Z + SW_A - SW[0], XH_A_Z + SW_A)                    # -6.15 to 6.65
XH_WEB_Y = (XH_Y - XH_WEB_T / 2, XH_Y + XH_WEB_T / 2)                 # 184 to 187
XH_CASE_Y = (XH_WEB_Y[0] - SW[2], XH_WEB_Y[0])                        # 178.2 to 184: in front of the web, its screws driven from the front
XH_LEGS_Y = ((XH_Y - XH_LEG_GAP / 2 - XH_LEG_W, XH_Y - XH_LEG_GAP / 2), (XH_Y + XH_LEG_GAP / 2, XH_Y + XH_LEG_GAP / 2 + XH_LEG_W))   # 177.5 to 183.5, 187.5 to 193.5

# how far the cart runs on after the trip: Klipper halts a homing move, it does not slow it (lanes/fw/home_overtravel.py's reading and ranges)
_ht = LT.H
xh_step = XH_TURN / 200                                               # 0.313 mm a full step
xh_run = {v: v * (1 / (3200 / XH_TURN * v) + (_ht.SAMPLES - 1) * _ht.SAMPLE_S + _ht.BOUNCE_S) + _ht.RANGES["rotor_steps"][1] * xh_step
          + v / (2 * math.pi * _ht.RANGES["mode_hz"][0]) for v in (XH_SPEED, 10.0)}
check("T-0373 X home: the cart's run past the trip on the lever alone, at the homing speed (mm)", xh_run[XH_SPEED], SW_OT, xh_run[XH_SPEED] > SW_OT,
      f"does NOT hold with a rigid seat: {XH_SPEED:g} mm/s from machine.cfg, 1 ms of bounce, 2 full steps of rotor run-on, a {_ht.RANGES['mode_hz'][0]:g} Hz mode. Reason the seat bends", down=True)
check("T-0373 X home: the same at 10 mm/s (mm)", xh_run[10.0], SW_OT, xh_run[10.0] > SW_OT,
      f"does NOT hold either: two full steps are {2 * xh_step:.2f} by themselves, so a slower approach is no answer", down=True)
xh_lever = HOME_NIB + XH_SET_TOL
check("T-0373 X home: the lever pushed past its trip, at most, however far the cart runs (mm)", xh_lever, SW_OT, xh_lever <= SW_OT - 0.1,
      "the nib takes the plate from there; as the stem leans, A leans away from the plate faster than the nib's lower edge does")
check("T-0373 X home: the lever trips before the plate meets the nib (mm)", HOME_NIB - XH_SET_TOL, 0.1, HOME_NIB - XH_SET_TOL >= 0.1)
xh_room = xh_trip_edge[1] - XH_POST_X - XH_PRINT
check("T-0373 X home: trip to the stop post, least, against the cart's run (mm)", xh_room, xh_run[XH_SPEED], xh_room >= xh_run[XH_SPEED] + 0.2,
      "softest stem, highest operating force, nib and post printed 0.3 nearer")
xh_bend = XH_NIB_X - XH_POST_X + XH_PRINT                             # 2.8: the stem's bend with the plate on the post
xh_low = CART_PLATE_Z[0] - FLOOR_Z                                    # 57.5: pushed at the plate's lower edge, the shortest arm
xh_f = xh_k(CART_PLATE_Z[0], E_SPREAD) * xh_bend
xh_mpa = xh_f * xh_low * (XH_LEG_T / 2) / _xh_i
check("T-0373 X home: the legs' stress with the plate on the post, across their layers (MPa)", xh_mpa, LAYER_MPA / 1.5, xh_mpa <= LAYER_MPA / 1.5,
      f"{xh_f:.2f} N on the nib; at a homing trip {xh_mpa * (xh_pre[1] + xh_run[XH_SPEED]) / xh_bend:.1f} at most")
# heights: the plate must meet A and pass under the case's end. The stem leans away from the cart, which lifts what stands to the right of it.
xh_rise = 1.5 * xh_bend / xh_low * (XH_NIB_X - XH_STEM_X)
check("T-0373 X home: the lever's tip A under the plate's top, plate low and stem bent to the post (mm)", CART_PLATE_Z[1] - XH_PLATE_Z_TOL - (XH_A_Z + xh_rise), 0.0,
      XH_A_Z + xh_rise <= CART_PLATE_Z[1] - XH_PLATE_Z_TOL, f"A at z {XH_A_Z}, rising {xh_rise:.2f}; the plate's edge z {CART_PLATE_Z[0]:.1f} to {CART_PLATE_Z[1]:.1f}")
check("T-0373 X home: A over the plate's underside, plate high (mm)", XH_A_Z - (CART_PLATE_Z[0] + XH_PLATE_Z_TOL), 1.0, XH_A_Z - (CART_PLATE_Z[0] + XH_PLATE_Z_TOL) >= 1.0)
check("T-0373 X home: the case's lower end over the plate's top, plate high (mm)", XH_CASE_Z[0] - (CART_PLATE_Z[1] + XH_PLATE_Z_TOL), 0.0,
      XH_CASE_Z[0] >= CART_PLATE_Z[1] + XH_PLATE_Z_TOL, "so the plate passes under the case at every operating point: nothing on the cart touches it")
check("T-0373 X home: the nib covers the plate's edge (mm over and under it)", min(XH_NIB_Z[1] - CART_PLATE_Z[1], CART_PLATE_Z[0] - XH_NIB_Z[0]), XH_PLATE_Z_TOL,
      min(XH_NIB_Z[1] - CART_PLATE_Z[1], CART_PLATE_Z[0] - XH_NIB_Z[0]) >= XH_PLATE_Z_TOL)
check("T-0373 X home: slots take the operating point's spread (mm either way)", SW_OP_TOL + XH_SET_TOL, XH_SLOT, SW_OP_TOL + XH_SET_TOL <= XH_SLOT)
# along the plate's edge (y) and against what passes
check("T-0373 X home: the lever and the nib inside the plate's edge along y (mm)", min(XH_CASE_Y[0] - (TRACK_Y - KP_SIDE / 2), TRACK_Y + KP_SIDE / 2 - XH_WEB_Y[1]), 5.0,
      min(XH_CASE_Y[0] - (TRACK_Y - KP_SIDE / 2), TRACK_Y + KP_SIDE / 2 - XH_WEB_Y[1]) >= 5.0, "5: clear of the plate's corners, whose radius is not read")
check("T-0373 X home: the stem in front of the lift motor's and its shelf's sweep (mm)", LIFT_MOTOR_Y[0] - XH_LEGS_Y[1][1], GAP, LIFT_MOTOR_Y[0] - XH_LEGS_Y[1][1] >= GAP)
check("T-0373 X home: the switch and the stem behind the track rail (mm)", XH_LEGS_Y[0][0] - (TRACK_Y + RAIL / 2), GAP, min(XH_LEGS_Y[0][0], XH_CASE_Y[0]) - (TRACK_Y + RAIL / 2) >= GAP)
xh_wheel = WHEEL_X + WHEEL_OD / 2                                     # 31.95: a wheel's outside, from the mast
xh_stop_mast = XH_POST_X - XH_PRINT + KP_SIDE / 2                     # -39.75: the mast with the plate on the post, the post printed 0.3 back
check("T-0373 X home: a rear wheel clear of the legs, plate on the post, the legs taken as unbent (mm)", xh_stop_mast - xh_wheel - (XH_STEM_X + XH_LEG_T / 2), GAP,
      xh_stop_mast - xh_wheel - (XH_STEM_X + XH_LEG_T / 2) >= GAP, "they bend the same way the wheel comes")
# the post: a switch that never trips (welded shut) ends here, the motor stalling
xh_stall = TM_NM / (PIN_R / 1000.0)
xh_post_w = XH_POST_Y[1] - XH_POST_Y[0]
xh_post_l = CART_PLATE_Z[1] - FLOOR_Z
xh_post_mpa = 6 * xh_stall * xh_post_l / (xh_post_w * XH_POST_D ** 2)
xh_post_give = xh_stall * xh_post_l ** 3 / (3 * E_PLA * (1 - E_SPREAD) * xh_post_w * XH_POST_D ** 3 / 12)
check("T-0373 stop post: the track motor's stall on it (MPa)", xh_post_mpa, LAYER_MPA / 1.5, xh_post_mpa <= LAYER_MPA / 1.5, f"{xh_stall:.0f} N at full current; it gives {xh_post_give:.2f} mm")
xh_wall = xh_stop_mast - xh_post_give - half - wall_x0
check("T-0373 stop post: the lift motor short of the tower's wall, stalled on it (mm)", xh_wall, 0.1, xh_wall >= 0.1,
      f"without it a dead switch ends with the lift motor on the wall, {-well_from_edge - half - wall_x0:.1f} mm past the well")
check("T-0373 stop post: the cart inside the sweep every other check takes (HOME_OVER, mm)", -well_from_edge - (xh_stop_mast - xh_post_give), HOME_OVER,
      -well_from_edge - (xh_stop_mast - xh_post_give) <= HOME_OVER, "HOME_OVER was an assumption; the post makes it a limit")
xh_zero = max(abs(e - xh_edge) for e in xh_trip_edge) + XH_PRINT
check("T-0373 X home: the machine's zero off the well's middle, as built and not adjusted (mm)", xh_zero, 1.0, xh_zero <= 1.0,
      "the stem's stiffness, the operating force, where the nib is printed; a fixed offset, which calibration takes up [assumed limit]")

# the follower's load with the track motor riding the cart (T-0164 left it out)
tm_guide = TM_KG * g * (TM_Y - TRACK_Y) / GUIDE_H          # the motor stands 38 mm behind the track rail: it tips the mast top back
guide_0027 = {k: v + tm_guide for k, v in guide_new.items()}
foll_lo, foll_hi = min(guide_0027.values()) - accel_drawn, max(guide_0027.values()) + accel_drawn   # T-0203: drawn head
check("T-0180 follower load with the track motor, smallest with acceleration (N, backward)", foll_lo, 0.5, foll_lo > 0.5,
      f"{foll_lo:.2f} to {foll_hi:.2f} N working (was {min(guide_new.values()) - accel_drawn:.2f} to {max(guide_new.values()) + accel_drawn:.2f} without it); +{tm_guide:.2f} N everywhere, so the working change is unchanged")
check("T-0180 follower load with the track motor against one MR52ZZ's rating", foll_hi, BRG_STATIC_N, foll_hi * 10 <= BRG_STATIC_N)
# T-0203: part 11's load rows again for the machine as drawn: the 27 g head (T-0060) and its carriage, the NEMA 11 reach,
# the new beam and the riding track motor. A lighter head pushes the mast top back harder, so these are the larger loads.
land_min_drawn = foll_hi * E_STAR / (math.pi * BRG_OD / 2) / (1.6 * ALU_YIELD) ** 2
bed_in_drawn = max(0.0, land_min_drawn - LIP_LAND)
BACKSTOP = cad_part("mast_cap.py")[1]["BACKSTOP"]   # 0.3 mm [assumed design value] the tongue's rear face in front of the lip: read from cad, the one value (T-0286; was typed 0.2 here)
check("11 as drawn (T-0203): roller on the slot lip, bedding-in, the part 11 target of 0.1 (mm)", bed_in_drawn, 0.1, bed_in_drawn > 0.1,
      f"does NOT hold: a land of {land_min_drawn:.2f} mm carries {foll_hi:.2f} N (part 11 had {work_n:.2f} N with 150 g and no track motor). Once, before calibration; see the next row", known=True)
check("11 as drawn (T-0203): bedding-in against the backstop tongue's gap, at the travel's ends (mm)", bed_in_drawn, BACKSTOP, bed_in_drawn <= BACKSTOP - 0.04,
      f"the tongue rides the lip the roller has bedded, so its gap stays {BACKSTOP} except where it overhangs the roller's track at the "
      f"two ends of travel: {BACKSTOP - bed_in_drawn:.2f} mm left there. B-003 measures the land")
check("11 as drawn (T-0203): pin's printed seat, working (MPa)", pin_seat_mpa(foll_hi), 5.0, pin_seat_mpa(foll_hi) <= 5.0, "PLA, sustained [assumed limit]")
check("11 as drawn (T-0203): smallest load against what cover_check.py takes (N)", foll_lo, 1.7, foll_lo >= 1.7,
      "lanes/mech/cover_check.py FOLLOWER_LOAD_N copies 1.7 as the least the follower carries: still on the safe side")

# what may stand in the trough: nothing. The 24 V jack ADR-0027 put on base 2's rear wall is 38 mm deep.
JACK_DEPTH = 38.0               # mm [assumed] ADR-0027 section 5
behind_cart = (depth + clear) - (MAST_Y + RAIL / 2)       # 2: back cover's inner face to the mast foot and drop bracket
check("0027 a 38 mm jack on a base's rear wall, behind the cart", JACK_DEPTH, behind_cart, JACK_DEPTH > behind_cart,
      "does NOT fit: the cart sweeps to 2 mm from the rear wall along every base. The jack goes on the tower base's left end wall, in front of y 85 (elec, T-0071; T-0089)", down=True)

print()
for name, value, limit, verdict, note in rows[_rows_0027:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
print(f"ADR-0027 track drive: 17HS15-1504S1 (39 mm) upright, shaft down, axis x +{TM_XC:.2f} from the mast, y {TM_Y:.2f} (backlash {BACKLASH_NOM}); body x +{TM_X0:.1f} to +{TM_X1:.1f}, "
      f"y {TM_Y - MOTOR_SQ / 2:.2f} to {TM_Y + MOTOR_SQ / 2:.2f}, z {TM_FACE_Z:.0f} to {TM_TOP_Z:.0f}; shaft end z {TM_TIP_Z:.0f}; pinion teeth z {TM_TIP_Z + 1:.0f} to {TM_TIP_Z + 1 + PIN_FACE:.0f}")
print(f"rack: {RACK_TEETH} teeth in {bin_w:.0f} mm, pitch {RACK_PITCH:.4f} ({(1 - RACK_PITCH / (math.pi * MODULE)) * 100:.2f} % under the pinion's); curb y {CURB_Y0:.0f} to the tips at {RACK_TIP_Y:.0f}, "
      f"pitch line y {PITCH_LINE_Y:.0f}, z {FLOOR_Z:.0f} to {CURB_TOP:.0f}; cap stub {STUB_TEETH} teeth = {STUB_L:.1f} mm; rotation_distance {rot_dist_x:.2f}, {step_x * 1000:.1f} um a microstep")
print("widths: tower {:.0f} + N x {:.0f} + cap {:.0f}: ".format(P.ENCLOSURE_TOWER_MM, bin_w, CAP_W_0027)
      + ", ".join(f"{n} columns {width_0027[n]:.0f} mm, travel {travel_0027[n]:.0f}, striker at {strike_0027[n]:.0f}" for n in N_COLS)
      + f"; rails {RAIL_STARTER:.0f} mm in the starter and {RAIL_ADDON:.0f} mm per add-on")
print(f"joint frame: {FRAME_Y[1] - FRAME_Y[0]:.0f} x {FRAME_Z[1] - FRAME_Z[0]:.0f} mm L, {STRUT_W:.0f} wide; post {POST_W:.0f} x {POST_T:.0f} buckles at {post_drawn:.0f} N "
      f"(x{post_drawn / post_n:.1f} over {TOP_LOAD_KG:.0f} kg, x{post_drawn / ((2.0 + 0.432) * g):.1f} over 2 kg); give {frame_give * 1000:.1f} um/N, "
      f"{vary_0027 * frame_give * arm * 1000:.1f} um at the cup for a working change of {vary_0027:.2f} N")
print(f"wall-end switch: D2F on edge behind the track motor, case y {case_y[0]:.1f} to {case_y[1]:.1f}, z {case_z[0]:.1f} to {case_z[1]:.1f}, tip A at z {rd_we_tip_z:.2f}, {we_rd['length']:.2f} mm over the cap's floor; "
      f"leaf {WE_RD_LEAF_T} x {WE_RD_LEAF_B:g} mm, k {we_rd['k_lo']:.3f} to {we_rd['k_hi']:.3f} N/mm, bends up to {we_rd['pre']:.2f} before the trip; datum x +{WE_RD_DATUM_X} "
      f"slotted +-{WE_RD_SLOT}, trips at x +{WE_RD_TRIP_X:.1f}; hard stop {WE_RD_STOP_PAST} past the trip (set on the bench by calipers, T-0330): lever {we_rd['f_stop']:.2f} N there "
      f"against {we_rd['f_max'] / 1.2:.2f} ({we_rd['f_max']:.2f} yields it); leaf {we_rd['mpa']:.1f} MPa; MEASURE_WALL must stop within {we_rd['room'] - RUN_ON:.2f}; "
      + ", ".join(f"leaf face x {n * bin_w - P.PITCH_X_MM / 2 + STRIKER_GAP + WE_RD_TRIP_X:.1f} at {n} columns" for n in N_COLS))
print(f"X home switch: D2F on edge, hinge up, lever toward the cart, its holes' line x {XH_DATUM_X:.2f} +-{XH_SLOT}, case y {XH_CASE_Y[0]:.1f} to {XH_CASE_Y[1]:.1f}, z {XH_CASE_Z[0]:.2f} to {XH_CASE_Z[1]:.2f}, "
      f"tip A z {XH_A_Z}; pressed by the cart plate's left edge (x {xh_edge:.2f} at the well). Stem: two legs {XH_LEG_T} x {XH_LEG_W:g} mm at x {XH_STEM_X:g}, y {XH_LEGS_Y[0][0]} and {XH_LEGS_Y[1][0]} on, from the floor; "
      f"k {xh_k(XH_A_Z, -E_SPREAD):.3f} to {xh_k(XH_A_Z, E_SPREAD):.3f} N/mm at A, bends {xh_pre[0]:.2f} to {xh_pre[1]:.2f} before the trip; nib face x {XH_NIB_X}, met {HOME_NIB} after it; "
      f"stop post face x {XH_POST_X}, y {XH_POST_Y[0]:g} to {XH_POST_Y[1]:g}")
print("  tries: " + "; ".join(f"{lb}: lever {f_['f_stop']:.2f} N, bend {f_['pre']:.2f}, " + ("holds" if not bad else "fails " + ", ".join(bad))
                              for lb, f_, bad in we_try_out))
print(f"follower load with the track motor riding at y {TM_Y:.2f}: {foll_lo:.2f} to {foll_hi:.2f} N, always backward")
print(f"cable loop: fixed end x {LOOP_FIX_X:.0f}, radius {LOOP_R}, chain {CHAIN_LEN:.0f} mm (works from {chain_lo:.0f} to {chain_hi:.0f}); bend at home reaches x {loop_left:.0f}; "
      + "moving run in its lane at the striker: " + ", ".join(f"{n} columns {slide[n]:.0f} mm" for n in N_COLS))
# ---- T-0246: what review left in T-0203's reach motor mount and cart bridge (ADR-0016 Amendment 3, C7) ---------------
# Same frames as block T-0203: x from the mast, y from the front of the pockets, z from b for what rides the lift and
# absolute (from the bins' underside) for what rides the cart. Every row fails if the figure it guards gets worse.
_rows_0246 = len(rows)
PRINT_MPA = 10.0                # MPa PLA or PETG, sustained [assumed limit], as every printed-part row above
EDGE_HEAD = 1.0                 # mm [assumed] least plastic between a countersink's rim (or a hole) and an edge
CSK_CLEAR = 0.3                 # mm [assumed] a printed countersink cut this much wider than the head's largest diameter
# Heads, read from the standards' tables or a maker's page that prints them (T-0203 had assumed them)
M3_CSK_DK, M3_CSK_K = 6.72, 1.86    # mm ISO 10642 M3: dk theoretical max, k max [verified: https://engineersedge.com/hardware/bs_en_iso_10642_14583.htm, 2026-12-13; https://accu-components.com/us/countersunk-socket-head-screws/5425-SSK-M3-12-A2 "6.72 mm", "1.86 mm"]
M25_CSK_DK, M25_CSK_K = 4.7, 1.5    # mm ISO 7046-1 (DIN 965) M2.5: dk max, k [verified: https://accu-components.com/us/phillips-countersunk-screws/66059-SIK-M2-5-4-A4, 2026-12-13; https://www.westfieldfasteners.co.uk/BZP_ScrewBolt_PoziCsk_M2.5.html "dk 4.7", "k 1.50"]
M25_SHCS_DK = 4.5                   # mm ISO 4762 M2.5 socket head diameter [verified: https://accu-components.com/us/metric-cap-head-screws/3804-SSCF-M2-5-6-A2, 2026-12-13]
M25_CLEAR, M3_CLEAR = 2.7, 3.4      # mm clearance holes [assumed]
M25_NUT_AF, M25_NUT_M = 5.0, 2.0    # mm ISO 4032 M2.5 nut, across flats and height [assumed, not looked up]
M3_NUT_AF = 5.5                     # mm ISO 4032 M3 nut across flats [assumed, not looked up]
M3_SHCS_DK = 5.5                    # mm ISO 4762 M3 socket head [assumed, not looked up]


def nut_bearing_n(af, hole):
    """What a nut captured in print takes before its seat passes PRINT_MPA: hexagon less the hole."""
    return (math.sqrt(3) / 2 * af ** 2 - math.pi / 4 * hole ** 2) * PRINT_MPA


def head_pull_n(dk, hole):
    """What a countersunk head takes before the printed cone under it passes PRINT_MPA (its area seen along the axis)."""
    return math.pi / 4 * (dk ** 2 - hole ** 2) * PRINT_MPA


# (a) The mount's joint. T-0203 lapped the plate's end onto a 4.5 mm extension of the root block with 2 x M3 on one line
# along y: the belt's moment about y then pried over 2.25 mm, and an M3 nut (5.5 across flats) does not fit a 4.5 mm
# block. T-0246: the root block is not extended. The mount is one print, plate and FLANGE: the flange stands at x 28 to
# 32.5 (where the extension was), from b - 30 up to the plate's top, against the root block's drawn side face (x 28,
# beam_root.py ROOT_X); 2 x M2.5 ISO 7046 countersunk run along x through it into nuts in slots from the block's underside.
# The belt pulls the motor toward -x, so the flange is pressed onto the block; the moment tips the plate's far end up
# about the flange's top edge, and the screws, 18 mm below it, take it.
FLANGE_Z0 = -30.0               # mm from b [assumed design value] the flange's foot, level with the root block's underside
FL_SCREW_Y = (199.5, 206.0)     # mm [assumed design value] the flange screws, y
FL_SCREW_Z = -25.5              # mm from b [assumed design value]
FL_SCREW_L = 10.0               # mm M2.5 x 10 ISO 7046, overall (head included): tip at x 22.5
NUT_POCKET_X = (22.8, 25.0)     # mm [assumed design value] the nut's slot: 3.0 mm of block between it and the face at x 28
PLATE_BOLT = (10.0, -15.5)      # mm (x, z from b) [assumed design value] the nearer of the two M3 into the lift plate, along y (T-0318; drawn by T-0338)
PLATE_BOLT_CB = (7.5, 6.0)      # mm [assumed design value] its counterbore, from y 196, for an M3 washer under the head (T-0358, drawn by T-0365; was 6.2 x 5.5)
PLATE_WASHER_T = 0.5            # mm that washer, F-022 (0.45 to 0.55, 7 mm outside, 3.38 inside) [verified: https://zoro.com/zoro-select-flat-washer-for-screw-size-m3-stainless-steel-plain-finish-50-pk-m514200300001/i/G5355725, read 2026-12-22 by bom]
PILOT_REC = (22.4, 2.0)         # mm [assumed design value] blind recess in the plate's underside for the pilot (22 x 1.5 [assumed: cad/bought/nema11.py])
SHAFT_HOLE = 8.0                # mm [assumed design value] through hole for the shaft, under the pulley's hub
belt_n = 2 * BELT_TENSION_N
belt_z = 1.0 + BELT_W / 2                                           # b + 4
pivot_z = mount_top                                                 # the flange's top edge on the block's face
fl_lever = pivot_z - FL_SCREW_Z                                     # 18.0
fl_pull = belt_n * (belt_z - pivot_z) / fl_lever                    # both screws
yaw_pull = belt_n * (mot_yc - MOUNT_LAP[3]) / (MOUNT_LAP[3] - FL_SCREW_Y[0])   # the belt's line 0.6 mm behind the face's back edge
fl_worst = fl_pull / 2 + max(yaw_pull, 0.0)
fl_cap = min(head_pull_n(M25_CSK_DK, M25_CLEAR), nut_bearing_n(M25_NUT_AF, M25_CLEAR))
check("T-0246 mount joint: flange screw's capacity over its pull (x)", fl_cap / fl_worst, 3.0, fl_cap / fl_worst >= 3.0,
      f"{belt_n:.0f} N at b + {belt_z:.0f}, pivot on the flange's top (b{pivot_z:+.1f}), screws {fl_lever:.1f} mm under it: {fl_worst:.1f} N on the worse screw "
      f"against {fl_cap:.0f} N (countersunk head in print, or the nut's seat, at {PRINT_MPA:.0f} MPa)")
lap_old = belt_n * (belt_z - (R11_FACE + 4.0 / 2)) / ((MOUNT_LAP[1] - MOUNT_LAP[0]) / 2) / 2
m3_cap = min(head_pull_n(M3_CSK_DK, M3_CLEAR), nut_bearing_n(M3_NUT_AF, M3_CLEAR))
check("T-0246 mount joint as T-0203 drew it: M3 pried over half the 4.5 mm lap (N a screw)", lap_old, m3_cap / 3, lap_old > m3_cap / 3,
      f"does NOT hold the x3 the flange keeps; and an M3 nut ({M3_NUT_AF} across flats) does not fit the 4.5 mm extension. Reason for the flange", down=True)
fl_bend = fl_pull * (R11_FACE - FL_SCREW_Z) / ((MOUNT_LAP[3] - MOUNT_LAP[2]) * (MOUNT_LAP[1] - MOUNT_LAP[0]) ** 2 / 6)
check("T-0246 mount joint: flange bending where it leaves the plate (MPa)", fl_bend, PRINT_MPA, fl_bend <= PRINT_MPA,
      f"the screws' {fl_pull:.1f} N, {R11_FACE - FL_SCREW_Z:.1f} mm under the plate, across the flange's {MOUNT_LAP[3] - MOUNT_LAP[2]:.1f} x {MOUNT_LAP[1] - MOUNT_LAP[0]:.1f} mm")


def recess_mpa(t=MOUNT_T, rec=PILOT_REC, shaft_d=SHAFT_HOLE):
    """Worst bending in the plate between the flange and the motor's far edge: the motor as a rigid body tipping about
    its far edge (x mot_x0 + R11_SQ), its near face screws (x 37.1) pulling the plate down; the pilot boss bearing on
    the recess's wall takes the belt's pull. Swept across x, less the recess, the shaft hole and the face screws' holes."""
    pivot_x = mot_x0 + R11_SQ
    near_x = mount_holes[0][0]
    t_screw = (belt_n * (belt_z - R11_FACE) - belt_n * rec[1] / 2) / (pivot_x - near_x)
    zmid = R11_FACE + t / 2
    worst = (0.0, 0.0)
    for i in range(1, 600):
        x = MOUNT_LAP[1] + i * (pivot_x - MOUNT_LAP[1]) / 600
        m = belt_n * (belt_z - zmid) if x < near_x else t_screw * (pivot_x - x)
        chord = lambda r, d: 2 * math.sqrt(r * r - d * d) if d < r else 0.0  # noqa: E731
        w = MOUNT_Y1 - 196.0 - (MOUNT_NOTCH[2] - MOUNT_NOTCH[1] if x < MOUNT_NOTCH[0] else 0.0)
        for hx in (mount_holes[0][0], mount_holes[2][0]):
            w -= 2 * chord(M25_CLEAR / 2, abs(x - hx))
        d = abs(x - mot_xc)
        c_rec, c_sh = chord(rec[0] / 2, d), chord(shaft_d / 2, d)
        parts = [(w - c_rec, t, t / 2), (c_rec - c_sh, t - rec[1], rec[1] + (t - rec[1]) / 2)]
        area = sum(b_ * h for b_, h, _ in parts)
        zc = sum(b_ * h * z for b_, h, z in parts) / area
        inertia = sum(b_ * h ** 3 / 12 + b_ * h * (z - zc) ** 2 for b_, h, z in parts)
        sig = m * max(zc, t - zc) / inertia + belt_n / area
        if sig > worst[0]:
            worst = (sig, x)
    return worst


rec_mpa, rec_x = recess_mpa()
thru_mpa, thru_x = recess_mpa(4.0, (R11_PILOT_D + 0.2, 0.0), R11_PILOT_D + 0.2)   # T-0203's plate: the pilot right through 4.0 mm
check("T-0246 mount plate: bending across the pilot recess, worst x (MPa)", rec_mpa, PRINT_MPA, rec_mpa <= PRINT_MPA,
      f"at x {rec_x:.1f}; a {PILOT_REC[0]} x {PILOT_REC[1]} recess under {MOUNT_T - PILOT_REC[1]:.1f} mm of plate and an {SHAFT_HOLE:.0f} mm shaft hole. "
      f"T-0203's {R11_PILOT_D + 0.2:.1f} mm through hole in 4.0 mm would see {thru_mpa:.1f} MPa at x {thru_x:.1f}")
check("T-0246 mount plate: the recess deeper than the pilot (mm)", PILOT_REC[1] - 1.5, 0.3, PILOT_REC[1] - 1.5 >= 0.3, "pilot 1.5 high [assumed: cad/bought/nema11.py]")
check("T-0246 mount plate: top under the pulley's hub (mm)", HUB_BOTTOM - mount_top, GAP, HUB_BOTTOM - mount_top >= GAP - 1e-9)
ledge_left = (RAIL_Z0 - 2.0) - (face_top + MOUNT_T)
check("T-0246 mount plate: top under the sockets' ledge, top level, after the ledge prints low (mm)", ledge_left - 0.2, GAP, ledge_left - 0.2 >= GAP - 1e-9,
      "0.2 mm [assumed: cad/parts/bin_shell.py LEDGE_TOL]")

# (b) Heads near edges. Countersinks are cut CSK_CLEAR wider than the standard's largest head. The front pair of face
# screws (y 198.6) are socket heads standing on the plate: no countersink there, and no ledge over them (the sockets'
# ledges begin at y 217, the tower's web). The back pair (y 221.6), under the ledge at the last column, stay countersunk,
# in a plate grown to x 64.2 and y 225.7.
csk25 = (M25_CSK_DK + CSK_CLEAR) / 2
m_back = [h for h in mount_holes if h[1] > mot_yc]
m_front = [h for h in mount_holes if h[1] < mot_yc]
back_edge = min(min(MOUNT_Y1 - y, MOUNT_X1 - x, x - MOUNT_LAP[1]) for x, y in m_back) - csk25
check("T-0246 face screws, back pair, countersunk (ISO 7046 M2.5): rim to the plate's edge (mm)", back_edge, EDGE_HEAD, back_edge >= EDGE_HEAD - 1e-9,
      f"T-0203's plate (to x {mot_x0 + R11_SQ:.1f}, y {mot_yc + R11_SQ / 2:.1f}) left {min(mot_x0 + R11_SQ - 60.1, mot_yc + R11_SQ / 2 - 221.6) - csk25:.2f}: it broke out")
front_edge = min(y - 196.0 for _, y in m_front) - csk25
check("T-0246 face screws, front pair, if countersunk: rim to the plate's front edge (mm)", front_edge, EDGE_HEAD, front_edge < EDGE_HEAD,
      "does NOT hold (y 196 cannot move: 2 mm behind the bins): reason the front pair are socket heads", down=True)
front_head = min(y - 196.0 for _, y in m_front) - M25_SHCS_DK / 2
check("T-0246 face screws, front pair, socket heads (ISO 4762 M2.5): head inside the plate's front edge (mm)", front_head, 0.0, front_head >= 0.0)
ledge_front_y = MAST_Y - RAIL / 2 - 2.0                             # 217: the tower socket's web, the front of either ledge
front_ahead = ledge_front_y - max(y for _, y in m_front) - M25_SHCS_DK / 2
check("T-0246 face screws, front pair, socket heads: in front of the sockets' ledges (mm, y)", front_ahead, GAP, front_ahead >= GAP)
fl_edge = min(FL_SCREW_Y[0] - MOUNT_LAP[2], MOUNT_LAP[3] - FL_SCREW_Y[1], FL_SCREW_Z - FLANGE_Z0) - csk25
check("T-0246 flange screws, countersunk (ISO 7046 M2.5): rim to the flange's edge (mm)", fl_edge, EDGE_HEAD, fl_edge >= EDGE_HEAD - 1e-9)
m3_old = (MOUNT_LAP[0] + MOUNT_LAP[1]) / 2 - MOUNT_LAP[0] - (M3_CSK_DK + CSK_CLEAR) / 2
check("T-0246 T-0203's lap screws (ISO 10642 M3) at x 30.25: rim to the plate's end (mm)", m3_old, EDGE_HEAD, m3_old < 0.0,
      "does NOT hold: the head breaks the end at x 28. Gone with the flange", down=True)

# (c) The flange's nuts in the root block, and what else is in it there
corner_half = M25_NUT_AF / math.sqrt(3)                             # a hexagon's corner radius
pocket_top = FL_SCREW_Z + corner_half + 0.1
cb_dist = math.hypot(NUT_POCKET_X[0] - PLATE_BOLT[0], pocket_top - PLATE_BOLT[1]) - PLATE_BOLT_CB[0] / 2
check("T-0246 flange nuts: slot clear of the plate bolt's counterbore (mm)", cb_dist, 0.5, cb_dist >= 0.5,
      f"slot x {NUT_POCKET_X[0]} to {NUT_POCKET_X[1]}, z b{FLANGE_Z0:+.0f} to b{pocket_top:+.2f}; counterbore {PLATE_BOLT_CB[0]} at (x {PLATE_BOLT[0]}, b{PLATE_BOLT[1]:+.0f}), y 196 to {196 + PLATE_BOLT_CB[1]}")
check("T-0246 flange nuts: block between the nut and the face it pulls toward (mm)", MOUNT_LAP[0] - NUT_POCKET_X[1], 3.0, MOUNT_LAP[0] - NUT_POCKET_X[1] >= 3.0 - 1e-9)
check("T-0246 flange nuts: the screw through the nut (mm past it)", NUT_POCKET_X[1] - M25_NUT_M - (MOUNT_LAP[1] - FL_SCREW_L), 0.0,
      MOUNT_LAP[1] - FL_SCREW_L <= NUT_POCKET_X[1] - M25_NUT_M)
check("T-0246 flange nuts: the two slots apart (mm)", FL_SCREW_Y[1] - FL_SCREW_Y[0] - M25_NUT_AF - 0.2, 1.0, FL_SCREW_Y[1] - FL_SCREW_Y[0] - M25_NUT_AF - 0.2 >= 1.0)
tip_gap = (MOUNT_LAP[1] - FL_SCREW_L) - (PLATE_BOLT[0] + M3_CLEAR / 2)
check("T-0246 flange screw's tip clear of the plate bolt's hole (mm, x)", tip_gap, 0.5, tip_gap >= 0.5)
pin_gap = -8.0 - (FL_SCREW_Z + corner_half)
check("T-0246 flange nuts under the corner idlers' pins, which end at b - 8 (mm)", pin_gap, GAP, pin_gap >= GAP)

# (d) What carries the lift motor (the drop bracket did). A SHELF printed with the bridge lies on the motor's face (z -16),
# 4 x M3 socket heads into the face; a RIB along its front edge, y 198.55 to 205.5 (2 mm in front of the coupler), runs
# from the shelf to the web's tower-side face, z -16 to +8. The web rises to +8 with it (it stopped at -8): the root
# block, the lowest riding part over it, comes to 11.8. Under a lift stall the screw pushes the motor by stall_n.
LM_FACE_Z = -trough + 3.0 + MOTOR_LEN                   # -16: the lift motor's face (absolute z)
LM_AXIS = (-(half - MOTOR_SQ / 2), sum(LIFT_MOTOR_Y) / 2)           # (-55.65, 217.5)
LM_HOLE = 31.0                  # mm [verified: cad/bought/nema17.py HOLE_PITCH, "31±0.2"]
SHELF_T = 6.0                   # mm [assumed design value] the shelf, z -16 to -10
RIB_Y = (BRIDGE_WEB_Y[0], LM_AXIS[1] - 10.0 - GAP)                  # 198.55 to 205.5: in front of the 20 mm coupler [assumed: retriever_envelope.py COUPLER_D]
WEB_TOP = 8.0                   # mm [assumed design value] web and rib top, absolute z
SHELF_HOLE = 22.4               # mm [assumed design value] for the pilot (22 [verified: nema17.py]) and the coupler (20 [assumed])
stall_lever = BRIDGE_X[0] - LM_AXIS[0]                              # 23.15: web face to the motor's axis
rib_mpa = stall_n * stall_lever / ((RIB_Y[1] - RIB_Y[0]) * (WEB_TOP - LM_FACE_Z) ** 2 / 6)
check("T-0246 lift motor shelf: rib bending at a lift stall (MPa)", rib_mpa, PRINT_MPA, rib_mpa <= PRINT_MPA,
      f"{stall_n:.0f} N (part 5's stall) {stall_lever:.2f} mm from the web, on a {RIB_Y[1] - RIB_Y[0]:.2f} x {WEB_TOP - LM_FACE_Z:.0f} mm rib")
rib_b, rib_t = WEB_TOP - LM_FACE_Z, RIB_Y[1] - RIB_Y[0]
rib_tau = stall_n * (LM_AXIS[1] - sum(RIB_Y) / 2) / (0.26 * rib_b * rib_t ** 2)
check("T-0246 lift motor shelf: rib twist at a lift stall (MPa)", rib_tau, PRINT_MPA, rib_tau <= PRINT_MPA, "the axis is behind the rib; 0.26 for a 3.5:1 section [assumed]")
shelf_w = MOTOR_SQ - SHELF_HOLE
shelf_mpa = stall_n / 2 * (LM_AXIS[1] + LM_HOLE / 2 - LM_AXIS[1]) / (shelf_w * SHELF_T ** 2 / 6)
check("T-0246 lift motor shelf: across its hole, the rear screws' half of a stall (MPa)", shelf_mpa, PRINT_MPA, shelf_mpa <= PRINT_MPA)
check("T-0246 lift motor shelf: coupler through its hole (mm, a side)", (SHELF_HOLE - 20.0) / 2, 1.0, (SHELF_HOLE - 20.0) / 2 >= 1.0 - 1e-9)
lm_edge = MOTOR_SQ / 2 - LM_HOLE / 2 - M3_SHCS_DK / 2
check("T-0246 lift motor shelf: an M3 head inside the shelf's edge (mm)", lm_edge, 1.0, lm_edge >= 1.0)
web_low = b_low - 30.0 - WEB_TOP
check("T-0246 web and rib top under the root block at the lowest pick (mm)", web_low, GAP, web_low >= GAP - 1e-9)
check("T-0246 lift motor beside the foot (mm, x)", BRIDGE_X[0] - (LM_AXIS[0] + MOTOR_SQ / 2), GAP, BRIDGE_X[0] - (LM_AXIS[0] + MOTOR_SQ / 2) >= GAP - 0.05)

# (e) How the printed bridge holds the bought cart plate (ADR-0016 C7 item 9, T-0336; drawn by T-0319, which retired this
# block's rows of the tongue and its two M3). In front of y 196 nothing of the bridge may stand above the plate, so it grips the
# plate's rear edge: a LEDGE over it and a STEM under it between the rear wheels, one M5 through the plate's own middle hole. The
# plate is the KP_ sheet turned: its wheel rows lie along the wall (x +-20, +-10, 0), its two columns across the track rail
# (y 165 +-19.85). The eccentrics go on the FRONT column. The rows that check the grip are block "T-0336".
LEDGE_Y0 = 196.0
GR_X = 6.0                      # mm [assumed design value] the stem's half-width, z -9.5 all the way down
GR_Y0 = 177.0                   # mm its front end: 2.0 behind the track rail
GR_Z0 = -29.0                   # mm [assumed design value] its underside: 2.0 over the rail's saddles, whose back is at y 177 too
GR_HAUNCH_Y0 = 186.0            # mm [assumed design value] behind this the stem goes on down to the foot's top, FOOT_TOP
GR_EDGE = TRACK_Y + KP_SIDE / 2 # 197.75: the plate's rear edge, and the pads that stand against it
GR_PADS = (20.0, 29.0)          # mm |x| [assumed design value] two pads at the back of the plate's slot, either side; they square the bridge
GR_PAD_T = 0.3                  # mm [assumed design value] they stand this far proud of the slot's back
GR_SLOT = 3.1                   # mm [assumed design value] the plate's slot, z -9.5 to -6.4: the screw closes the stem, the ledge has 0.1
GR_SCREW = (0.0, TRACK_Y + KP_COL)                                  # (0, 184.85): the plate's own 5.1 mm hole
GR_HOLE = 5.2                   # mm [assumed design value] the hole in the print
M5B_DK, M5B_K, M5B_L = 9.5, 2.75, 20.0   # mm M5 x 20 ISO 7380 [verified: https://www.zoro.com/zoro-select-m5-080-socket-head-cap-screw-button-plain-18-8-stainless-steel-20-mm-length-50-pk-m510300500020/i/G1777072, 2026-12-23] "9.5", "Maximum Head Height 2.75 mm", 50 for $3.59
M5_AF, M5_M = 8.0, 4.0          # mm M5 nut DIN 934 [verified: https://www.zoro.com/zoro-select-hex-nut-m5-080-a2-stainless-steel-not-graded-plain-4-mm-ht-50-pk-m510800500001/i/G5337832/, 2026-12-23] "8 mm", "4 mm", 50 for $2.69
GR_NUT_TOP = -21.0              # mm [assumed design value] the nut's seat: pushed up a hex pocket from the stem's underside
gr_arm = (GR_EDGE + LEDGE_Y0) / 2 - GR_Y0                           # 19.9: ledge's middle to the stem's front edge
# In a lift stall the follower bears on the rear lip and pushes the mast top forward, which relieves the grip. Its share comes
# from stiffness: the rail on its frames (give_0027) and the column above the foot, at GUIDE_H, against the four track wheels (roll_k).
col_give = (sum(ROLLER_Z) / 2 - FOOT_TOP) ** 3 / (3 * E_ALU * RAIL_I)   # mm per N at the roller, the column held by the foot
foll_k = GUIDE_H ** 2 / (give_0027 + col_give)
foll_share = foll_k / (foll_k + roll_k)
tm_stall = TM_NM / (PIN_R / 1000.0)

# (f) Part 11's "without the follower" row with the foot as the mast's only clamp (z -35.7, not the track rail's top)
foot_extra = -11.0 - FOOT_TOP                                       # 24.7: the track rail's top (part 11's clamp) to the foot's top; mm more column below the beam
mast_slope_foot = d_moment * (beam_h + foot_extra) / (E_ALU * RAIL_I)
without_foot = d_moment / roll_k * cup_lever + mast_slope_foot * (MAST_Y - P.FRONT_ROW_Y_BIN_MM)
check("11 as drawn (T-0246): cup height change WITHOUT the follower, mast held only by the foot (mm)", without_foot, TOUCH_SD, without_foot > TOUCH_SD,
      f"does NOT hold, as before: {without * 1000:.0f} um with the clamp at the track rail's top, {without_foot * 1000:.0f} um from the foot; "
      f"the column's own bending {mast_slope * (MAST_Y - P.FRONT_ROW_Y_BIN_MM) * 1000:.0f} to {mast_slope_foot * (MAST_Y - P.FRONT_ROW_Y_BIN_MM) * 1000:.0f} um. "
      f"The printed bridge's own give is not in it [assumed rigid]; with the follower nothing changes", down=True)

print()
for name, value, limit, verdict, note in rows[_rows_0246:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
print(f"T-0246 reach motor mount: one print, plate {MOUNT_T} mm (b{R11_FACE:+.0f} to b{mount_top:+.1f}), x {MOUNT_LAP[0]} to {MOUNT_X1}, y 196.0 to {MOUNT_Y1} for x >= {MOUNT_LAP[1]} "
      f"and to {MOUNT_LAP[3]} for x < {MOUNT_LAP[1]}; flange x {MOUNT_LAP[0]} to {MOUNT_LAP[1]}, y {MOUNT_LAP[2]:.0f} to {MOUNT_LAP[3]}, b{FLANGE_Z0:+.0f} to b{mount_top:+.1f}, "
      f"on the root block's side face (not extended); pilot recess {PILOT_REC[0]} x {PILOT_REC[1]} from below, shaft hole {SHAFT_HOLE:.0f}, at ({mot_xc:.1f}, {mot_yc:.1f}); "
      f"face screws M2.5: socket heads (ISO 4762) at {m_front}, countersunk (ISO 7046) at {m_back}; flange: 2 x M2.5 x {FL_SCREW_L:.0f} ISO 7046 along x at y {FL_SCREW_Y}, "
      f"b{FL_SCREW_Z:+.1f}, nuts in slots from the block's underside, x {NUT_POCKET_X[0]} to {NUT_POCKET_X[1]}")
print(f"T-0246 lift motor: shelf on its face z {LM_FACE_Z:.0f} to {LM_FACE_Z + SHELF_T:.0f}, x {LM_AXIS[0] - MOTOR_SQ / 2:.1f} to {BRIDGE_X[0]}, y {LIFT_MOTOR_Y[0]:.2f} to {LIFT_MOTOR_Y[1]:.2f} "
      f"(to the web's face over y {RIB_Y[0]:.2f} to {BRIDGE_WEB_Y[1]:.1f}), hole {SHELF_HOLE} at ({LM_AXIS[0]:.2f}, {LM_AXIS[1]:.1f}), 4 x M3 socket heads on {LM_HOLE:.0f} mm; "
      f"rib y {RIB_Y[0]:.2f} to {RIB_Y[1]:.1f}, z {LM_FACE_Z:.0f} to {WEB_TOP:+.0f}; web raised to z {WEB_TOP:+.0f}")

# ---- T-0286: C7's assembly order, the nut slots, the stall case, what the web and rib pass, the bought plate as read ---
_rows_0286 = len(rows)
# (a) Assembly order. Each step puts parts in place (boxes: x0, x1, y0, y1, z0, z1) and then turns screws; a screw needs a
# straight way KEY_WAY long, as wide as its head, from the head outward. A row counts the screws an earlier step covers.
KEY_WAY = 60.0                  # mm [assumed] an L key's long arm, or a short driver
M3_SHCS_K, M5_SHCS_DK = 3.0, 8.5   # mm ISO 4762 M3 head height, M5 head diameter [assumed, not looked up]


def key_way(at, axis, dk):
    """The box a key needs: from the head at `at` along `axis` ('+x', '-y', '+z' ...), dk across."""
    k, sign = "xyz".index(axis[1]), 1 if axis[0] == "+" else -1
    out = []
    for i in range(3):
        out += sorted((at[i], at[i] + sign * KEY_WAY)) if i == k else [at[i] - dk / 2, at[i] + dk / 2]
    return out


def covered(steps):
    """[(screw, part)] for every screw whose way out a part placed no later than it already blocks."""
    placed, bad = {}, []
    for step in steps:
        placed.update(step.get("parts", {}))
        for name, at, axis, dk in step.get("screws", ()):
            w = key_way(at, axis, dk)
            for part, bx in placed.items():
                if all(w[2 * i] < bx[2 * i + 1] - 1e-9 and bx[2 * i] < w[2 * i + 1] - 1e-9 for i in range(3)):
                    bad.append((name, part))
    return bad


# the reach, z from b
LC_LIP = (-27.0, 28.0, LIFT_LIP_Y0, -37.5)   # mm [assumed design value] x0, x1, front y, underside from b: the block's lip down the plate's face (T-0318)
LC_M4 = (KP_COL, LIFT_PLATE_TOP - KP_SIDE / 2 + 10.0)   # (19.85, b - 32.75): 2 x M4 in the plate's own 5.1 mm holes, one each side
M4_DK, M4_K, M4_L, M4_CLEAR = 7.6, 2.2, 10.0, 4.5   # mm M4 x 10 ISO 7380 [verified: https://www.zoro.com/zoro-select-m4-070-button-socket-head-cap-screw-10-mm-l-100-pk-m071510400010/i/G2651367, 2026-12-22] "7.6", "2.2"; clearance hole [assumed]
LC_M4_BORE = 8.0                # mm [assumed design value] the M4 heads' bore in the lip. It runs on forward to y 196 as a groove in the underside of the
                                # block's body: the head stands 1.05 mm higher than that underside, so without the groove it cannot be brought in (T-0338)
_groove_top = LC_M4[1] + LC_M4_BORE / 2                             # b - 28.75
R_BLOCK = {"root block": (-20.0, MOUNT_LAP[0], 196.0, LIFT_PLATE_Y0, _groove_top, -1.0),
           "root block, under the grooves": (-LC_M4[0] + LC_M4_BORE / 2, LC_M4[0] - LC_M4_BORE / 2, 196.0, LIFT_LIP_Y0, FLANGE_Z0, _groove_top),
           "root block, cap side of the groove": (LC_M4[0] + LC_M4_BORE / 2, MOUNT_LAP[0], 196.0, LIFT_LIP_Y0, FLANGE_Z0, _groove_top),
           "root block, lip": (LC_LIP[0], LC_LIP[1], LC_LIP[2] + M4_K, LIFT_PLATE_Y0, LC_LIP[3], LIFT_PLATE_TOP)}
R_MOUNT = {"mount flange": (MOUNT_LAP[0], MOUNT_LAP[1], MOUNT_LAP[2], MOUNT_LAP[3], FLANGE_Z0, mount_top),
           "mount plate": (MOUNT_LAP[1], MOUNT_X1, 196.0, MOUNT_Y1, R11_FACE, mount_top)}
R_MOTOR = {"reach motor": (mot_x0, mot_x0 + R11_SQ, mot_yc - R11_SQ / 2, mot_yc + R11_SQ / 2, R11_FACE - R11_LEN, R11_FACE)}
R_PULLEY = {"pulley": (mot_xc - PULLEY_FLANGE_R, mot_xc + PULLEY_FLANGE_R, mot_yc - PULLEY_FLANGE_R, mot_yc + PULLEY_FLANGE_R, HUB_BOTTOM, 8.0)}
S_FLANGE = [(f"flange screw y {y}", (MOUNT_LAP[1], y, FL_SCREW_Z), "+x", M25_CSK_DK) for y in FL_SCREW_Y]
S_FACE = [(f"face screw {h}", (h[0], h[1], mount_top), "+z", M25_SHCS_DK if h in m_front else M25_CSK_DK) for h in mount_holes]
S_PLATE = [(f"plate M3 x {x}", (x, 196.0, PLATE_BOLT[1]), "-y", M3_SHCS_DK) for x in (-PLATE_BOLT[0], PLATE_BOLT[0])]
S_PLATE += [(f"plate M4 x {x}", (x, LC_LIP[2] + M4_K, LC_M4[1]), "-y", M4_DK) for x in (-LC_M4[0], LC_M4[0])]
ORDER_REACH = [{"parts": R_BLOCK, "screws": S_PLATE}, {"parts": R_MOUNT, "screws": S_FLANGE}, {"parts": R_MOTOR, "screws": S_FACE}, {"parts": R_PULLEY}]
bad = covered(ORDER_REACH)
check("T-0286 assembly, reach: screws an earlier part covers (nuts, flange, then the motor, then the pulley)", len(bad), 0, not bad, "; ".join(f"{a} by {b}" for a, b in bad))
bad = covered([{"parts": R_BLOCK, "screws": S_PLATE}, {"parts": {**R_MOUNT, **R_MOTOR}, "screws": S_FACE + S_FLANGE}])
check("T-0286 assembly, reach as T-0246 told it (motor on the mount, then the flange): screws covered", len(bad), 0, len(bad) > 0,
      "cannot be done: " + "; ".join(f"{a} by {b}" for a, b in bad) + f", {mot_x0 - MOUNT_LAP[1]:.1f} mm in front of their heads", down=True)
bad = covered([{"parts": {"root block": (-20.0, MOUNT_LAP[0], 196.0, LIFT_LIP_Y0, FLANGE_Z0, -1.0)}, "screws": S_PLATE[2:]}])
check("T-0338 assembly, reach: the lip's M4s under a body with a flat underside: screws covered", len(bad), 0, len(bad) == 2,
      f"cannot be done: a {M4_DK} mm head's top is b{LC_M4[1] + M4_DK / 2:+.2f}, the underside b{FLANGE_Z0:+.0f}. T-0318 checked the key's way, not the head's. Reason for the grooves", down=True)

# (b) The nut slots' front wall, and the slots where beam_root.py really cuts them
FL_SLOT_W = M25_NUT_AF + 0.2
slot_wall = FL_SCREW_Y[0] - FL_SLOT_W / 2 - 196.0
LINE_W = 0.42                   # mm [assumed] an A1 print line from a 0.4 mm nozzle
check("T-0286 flange nuts: front slot's wall to the block's front face, as two print lines (mm)", slot_wall, 2 * LINE_W, slot_wall >= 2 * LINE_W - 1e-9,
      f"under EDGE_HEAD's {EDGE_HEAD}, which is for a countersink's rim: no screw pulls on this wall, it only stops the nut turning (next row)")
M25_TIGHTEN_NMM = 30.0          # N mm [assumed design value] the flange screws' torque: 60 N of preload at a nut factor of 0.2
turn_n = M25_TIGHTEN_NMM / (M25_NUT_AF / math.sqrt(3))              # a nut turning bears at two opposite corners, one corner radius apart in z
slot_l, slot_h = NUT_POCKET_X[1] - NUT_POCKET_X[0], M25_NUT_AF / math.sqrt(3)
wall_mpa = turn_n * slot_l / 8 / (slot_h * slot_wall ** 2 / 6)
preload = M25_TIGHTEN_NMM / (0.2 * 2.5)
check("T-0286 flange nuts: that wall while the screw is tightened to 0.03 N m (MPa)", wall_mpa, PRINT_MPA, wall_mpa <= PRINT_MPA,
      f"{turn_n:.1f} N from the nut's corner, the wall held at both ends of its {slot_l:.1f} mm")
check("T-0286 flange nuts: the preload that torque gives over the worse screw's pull (x)", preload / fl_worst, 3.0, preload / fl_worst >= 3.0,
      f"{preload:.0f} N against {fl_worst:.1f} N; the seat takes {fl_cap:.0f} N")


class _Cut:
    """Stands in for build123d while beam_root.py's own slot loop is run: remembers what it subtracts."""
    def __init__(self, *a, **k):
        self.a, self.cuts = a, []

    def __mul__(self, o):
        return _Cut(self, o)

    def __isub__(self, o):
        self.cuts.append(o)
        return self


def drawn_slots():
    """[(y, the slot's box, the screw hole's (x, y, z), its length)] as beam_root.py root_block() cuts them."""
    tree, env = cad_part("beam_root.py")
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "root_block")
    loops = [n for n in fn.body if isinstance(n, ast.For) and isinstance(n.iter, ast.Name) and n.iter.id == "FL_Y"]
    out = []
    for y in env["FL_Y"] if len(loops) == 1 else ():
        env.update(y=y, blk=_Cut(), Pos=_Cut, Rot=_Cut, Cylinder=_Cut, box=lambda *a: a, _C=None)
        exec(compile(ast.Module(loops[0].body, []), "beam_root.py", "exec"), env)
        slot = [c for c in env["blk"].cuts if isinstance(c, tuple)]
        hole = [c for c in env["blk"].cuts if isinstance(c, _Cut)]
        if len(slot) == len(hole) == 1:
            out.append((y, slot[0], hole[0].a[0].a, hole[0].a[1].a[1].a[1]))
    return out


slot_off = [99.0]
if len(drawn_slots()) == len(FL_SCREW_Y):
    slot_off = []
    for y, (y_d, sl, hole, hole_l) in zip(FL_SCREW_Y, drawn_slots()):
        want = (*NUT_POCKET_X, y - FL_SLOT_W / 2, y + FL_SLOT_W / 2, FLANGE_Z0, pocket_top)
        slot_off += [abs(a - b) for a, b in zip(sl, want)] + [abs(a - b) for a, b in zip(hole, (MOUNT_LAP[0], y, FL_SCREW_Z))]
        slot_off.append(max(0.0, hole[0] - hole_l - (MOUNT_LAP[1] - FL_SCREW_L)))     # the hole reaches the screw's tip
check("T-0286 flange nuts: slots and holes as beam_root.py cuts them, off this file's figures (mm)", max(slot_off), 0.05, max(slot_off) <= 0.05,
      "read from root_block()'s own loop; 99 means the loop is no longer found: re-read it here")

# (c) The web and the rib along the track. The rib runs from the shelf's far side, over the lift motor, to the web's side.
RIB_X = (LM_AXIS[0] - MOTOR_SQ / 2, BRIDGE_X[0])                    # -76.8 to -32.5, from the mast
x_lo, x_hi = -well_from_edge - HOME_OVER, last_col + STRIKER_GAP + STOP_PAST   # -40 to 619.5: homing's overtravel to the hard stop
card_back = P.REAR_ROW_Y_BIN_MM + CARD_L / 2 + 0.75                 # 0.75 placing budget [assumed: ADR-0003]
for label, value, least, note in (
        ("bins' backs, web and rib (y)", BRIDGE_WEB_Y[0] - depth, GAP, "every bin, the whole way; the ledge, at y 196, has the next row"),
        ("bins' backs, ledge (y)", LEDGE_Y0 - depth, GAP, "z -2 to +8"),
        ("back cover, web (y)", depth + clear - BRIDGE_WEB_Y[1], GAP, ""),
        ("trough floor, web (z)", MAST_FOOT_Z - FLOOR_Z, GAP, ""),
        ("rack curb, web (y)", BRIDGE_WEB_Y[0] - RACK_TIP_Y, GAP, "the web stands behind the teeth"),
        ("tower's outer wall, rib, in the well (x)", RIB_X[0] - well_from_edge - wall_x0, GAP, ""),
        ("tower's outer wall, rib, at homing's farthest (x)", RIB_X[0] + x_lo - wall_x0, 0.0, "the same 0.2 the lift motor under it has: the rib adds nothing"),
        ("cap's wall, web, at the hard stop (x)", wall_w + CAP_W_0027 - P.ENCLOSURE_SHELL_MM - (x_hi + BRIDGE_X[1]), GAP, "the track motor gets there first"),
        ("a held card going down at the rear row, ledge (y)", LEDGE_Y0 - card_back, GAP, "the card passes z +8 only there; at travel height it is over 40"),
        ("root block at the lowest pick, web and rib (z)", web_low, GAP, "and the mount's flange, level with it"),
        ("reach motor at the lowest pick, web (x)", mot_x0 - BRIDGE_X[1], GAP, ""),
        ("root block's lip, web (y)", LIFT_LIP_Y0 - BRIDGE_WEB_Y[1], GAP, ""),
        ("coupler, rib (y)", LM_AXIS[1] - 10.0 - RIB_Y[1], GAP, "")):
    check(f"T-0286 passes the web or rib: {label} (mm)", value, least, value >= least - 1e-6 and value > 0.0, note)

# (d) The bought cart plate as its seller states it (its figures stand with block T-0203, which places it).
LOW_HEAD_K = 1.5                # mm low profile M5 head [verified: https://makertechstore.com/products/low-profile-m5-screws, 2026-12-22] "Head Thickness - 1.5mm"
check("T-0286 bought cart plate, on the kit's spacers: over the track rail (mm)", KIT_PLATE_Z[0] + 11.0, 1.0, KIT_PLATE_Z[0] + 11.0 >= 1.0, "guided by the wheels on that rail, so 1.0 is enough [assumed]")
wheel_web = BRIDGE_WEB_Y[0] - (TRACK_Y + KP_COL + WHEEL_OD / 2)      # the rear column's 5.1 mm holes have no play to give: the plate carries its wheels at 19.85
check("T-0319 web behind the rear track wheels, the wheels where the plate's own holes put them (mm)", wheel_web, 1.5, wheel_web >= 1.5,
      f"against {BRIDGE_WEB_Y[0] - TRACK_WHEEL_Y1:.2f} with the axles {WHEEL_OFF} off the rail; the bridge and the axles are both fixed to this plate [assumed limit]")
check("T-0286 wheel axle heads on the plate as bought: under the bins (mm)", -KIT_PLATE_Z[1] - LOW_HEAD_K, GAP, -KIT_PLATE_Z[1] - LOW_HEAD_K >= GAP, f"plate's top z {KIT_PLATE_Z[1]:.1f}, the kit's own screws")
lift_front = MAST_Y - RAIL / 2 - (WHEEL_HALF_STACK + KIT_SPACER - RAIL / 2) - PLATE_READ_T   # 214.5: the lift carriage is the same kit
check("T-0318 lift plate as bought: its front face against the root block's seat (mm, y)", abs(lift_front - LIFT_PLATE_Y0), 0.05, abs(lift_front - LIFT_PLATE_Y0) <= 0.05,
      f"plate y {lift_front:.1f} to {lift_front + PLATE_READ_T:.1f} on the kit's 6 mm spacers, none added; the seat moved back from y 210 (block T-0318; drawn by T-0338)")
gr_net = (KP_SIDE - 5 * 5.1) * PLATE_READ_T ** 2 / 6                # mm3 across the rear column, five 5.1 mm holes out (KP_HOLE; eccentrics in front)
work_m = foll_hi * (sum(ROLLER_Z) / 2 - KIT_PLATE_Z[1])
check("T-0286 bought cart plate, 3 mm: bending in service (MPa)", work_m / gr_net, ALU_YIELD / 3, work_m / gr_net <= ALU_YIELD / 3, "the follower's largest working load")
plate_ei = E_ALU * KP_SIDE * PLATE_READ_T ** 3 / 12
plate_rad = d_moment * gr_arm / plate_ei
without_plate = without_foot + plate_rad * (GR_EDGE - P.FRONT_ROW_Y_BIN_MM)
check("T-0286 cup height change WITHOUT the follower, the 3 mm plate's bending added (mm)", without_plate, TOUCH_SD, without_plate > TOUCH_SD,
      f"does NOT hold, as before: {without_foot * 1000:.0f} to {without_plate * 1000:.0f} um at most. With the follower nothing changes: its rows already take the cart as free to roll", down=True)

# (e) The rib over the lift motor's two front screws. A notch down to the shelf over the inner one (x -40.15) left the 6 mm shelf alone
# to carry a stall 4 mm from the web, 10.4 MPa at best, and is refused: that screw is left out (T-0286, drawn by T-0319) and the rib
# is whole from the outer notch to the web. The load then sits on the line between the outer front and the inner rear screw, half each.
RIB_NOTCH = 8.0                 # mm [assumed design value] the notch over the outer front screw (cad/parts/cart_bridge.py reads it; 7 until T-0319)
out_edge = LM_AXIS[0] - LM_HOLE / 2 + RIB_NOTCH / 2                 # -67.15
check("T-0286 rib whole between the outer notch and the web: reaches past the motor's axis (mm)", LM_AXIS[0] - out_edge, 10.0, LM_AXIS[0] - out_edge >= 10.0,
      f"rib uncut from x {out_edge:.2f}: the T-0246 rows ({rib_mpa:.1f} bending, {rib_tau:.1f} twist) then stand as written")
out_mpa = stall_n / 2 * (RIB_NOTCH / 2) / ((RIB_Y[1] + SHELF_T - LIFT_MOTOR_Y[0] - M3_CLEAR) * SHELF_T ** 2 / 6)
check("T-0286 outer notch: the shelf under its own screw's half of a stall (MPa)", out_mpa, PRINT_MPA, out_mpa <= PRINT_MPA)
M3_WASHER = 7.0                 # mm ISO 7089 M3 washer [assumed, not looked up]
three_cap = head_pull_n(M3_WASHER, M3_CLEAR)
check("T-0286 lift motor on three screws with washers: seat over a stall's half (x)", three_cap / (stall_n / 2), 3.0, three_cap / (stall_n / 2) >= 3.0,
      f"{stall_n / 2:.0f} N against {three_cap:.0f}; without washers x{head_pull_n(M3_SHCS_DK, M3_CLEAR) / (stall_n / 2):.1f}")
wash_edge = MOTOR_SQ / 2 - LM_HOLE / 2 - M3_WASHER / 2
check("T-0286 lift motor's washers inside the shelf's edge and its notch (mm)", min(wash_edge, (RIB_NOTCH - M3_WASHER) / 2), 0.0, min(wash_edge, (RIB_NOTCH - M3_WASHER) / 2) >= 0.0,
      f"in the {RIB_NOTCH:.0f} mm notch")

# (f) The mast in the foot: two M5 x 20 along y into T-nuts in the column's front slot (as cad drew it), no end-bore M5
M5_MAST_Z = (-57.0, -42.0)      # mm [assumed design value] cad/parts/cart_bridge.py reads it
M5_HOLE, M5_WASHER = 5.5, 10.0  # mm clearance hole; ISO 7089 M5 washer [assumed, not looked up]
M5_WASHER_T = (0.9, 1.1)        # mm F-023's thickness, least and most (lanes/bom/findings/T-0320.md)
M5_CB = (10.5, 6.5)             # mm [assumed design value] the counterbore in the web's front, across and deep (T-0319; 9 x 5.5 before the washers)
M5_FIT = 0.2                    # mm the socket's gap round the column [assumed, B-003]
m5_past = [BRIDGE_WEB_Y[0] + M5_CB[1] - w + 20.0 - (MAST_Y - RAIL / 2) for w in M5_WASHER_T]   # an M5 x 20 (F-020), its head on the washer
check("T-0319 mast's M5 x 20 on its washer: past the column's face into the T-nut, least (mm)", min(m5_past), 4.0, min(m5_past) >= 4.0 and max(m5_past) <= 6.0,
      f"{min(m5_past):.2f} to {max(m5_past):.2f}, a T-nut wants 4 to 6 [assumed]; in the 5.5 deep counterbore it was 3.95 to 4.15")
m5_left = MAST_Y - RAIL / 2 - M5_FIT - BRIDGE_WEB_Y[0] - M5_CB[1]
check("T-0319 mast's M5: print left between its counterbore and the column (mm)", m5_left, 6.0, m5_left >= 6.0)
check("T-0319 mast's M5: head and washer below the web's front (mm)", M5_CB[1] - M5_WASHER_T[1] - 5.0, 0.0, M5_CB[1] - M5_WASHER_T[1] - 5.0 >= 0.0, "ISO 4762 head 5.0 high")
m5_wall = min(M5_MAST_Z[0] - M5_CB[0] / 2 - MAST_FOOT_Z, M5_MAST_Z[1] - M5_MAST_Z[0] - M5_CB[0])
check("T-0319 mast's M5: print round the counterbores, to the foot's underside and between them (mm)", m5_wall, 1.5, m5_wall >= 1.5)
check("T-0286 mast by an M5 into its end bore (C6): room for a floor under the column (mm)", MAST_FOOT_Z - GAP - FLOOR_Z, M5_SHCS_DK / 2, MAST_FOOT_Z - GAP - FLOOR_Z < M5_SHCS_DK / 2,
      "does NOT fit: no floor and no head under a column 3 mm off the trough's floor. Reason for two M5 from the front", down=True)


def mast_m5_n(row_y, share):
    """Pull on the upper M5 at a stall, N: the lift's wheels turn the column back about its lower front edge, both M5 stretch alike."""
    m = stall_n * (LM_AXIS[1] - row_y) - share * stall_n * (TRACK_Y - row_y) / GUIDE_H * (sum(ROLLER_Z) / 2 - FOOT_TOP)
    r = [z - MAST_FOOT_Z for z in M5_MAST_Z]
    return m * max(r) / sum(v * v for v in r)


m5_cases = {k: mast_m5_n(*v) for k, v in {"rear row, no follower": (P.REAR_ROW_Y_BIN_MM, 0.0), "rear row": (P.REAR_ROW_Y_BIN_MM, foll_share),
                                          "front row": (P.FRONT_ROW_Y_BIN_MM, foll_share)}.items()}
m5_name = max(m5_cases, key=m5_cases.get)
m5_n = m5_cases[m5_name]
m5_seat = lambda dk: m5_n / (math.pi / 4 * (dk ** 2 - M5_HOLE ** 2))  # noqa: E731
check("T-0286 mast's upper M5 at a lift stall, its bare head: seat in print (MPa)", m5_seat(M5_SHCS_DK), PRINT_MPA, m5_seat(M5_SHCS_DK) > PRINT_MPA,
      f"does NOT hold: case {m5_name}, {m5_n:.0f} N (" + ", ".join(f"{k} {v:.0f}" for k, v in m5_cases.items()) + "). Reason for the washers", down=True)
check("T-0286 mast's upper M5 at a lift stall, on a 10 mm washer: seat in print (MPa)", m5_seat(M5_WASHER), PRINT_MPA, m5_seat(M5_WASHER) <= PRINT_MPA, f"counterbores {M5_CB[0]} mm")
m5_work = foll_hi * (sum(ROLLER_Z) / 2 - FOOT_TOP) / (FOOT_TOP - M5_MAST_Z[0])
m5_work_mpa = m5_work / (math.pi / 4 * (M5_WASHER ** 2 - M5_HOLE ** 2))
check("T-0286 mast's lower M5 under the follower's working load: seat in print (MPa)", m5_work_mpa, PRINT_MPA / 3, m5_work_mpa <= PRINT_MPA / 3, f"{m5_work:.0f} N, the column turning forward about the foot's top edge")

# (g) The bridge's order, z absolute: does a key reach the two M5 on the web's front, and the lift motor's screws?
C_PLATE = {"cart plate": (-KP_SIDE / 2, KP_SIDE / 2, GR_EDGE - KP_SIDE, GR_EDGE, *KIT_PLATE_Z),
           **{f"rear wheel {n}": (s * WHEEL_X - WHEEL_OD / 2, s * WHEEL_X + WHEEL_OD / 2, TRACK_WHEEL_Y1 - WHEEL_OD, TRACK_WHEEL_Y1, WHEEL_Z0, WHEEL_Z0 + 10.2) for n, s in (("left", -1), ("right", 1))}}
C_BRIDGE = {"stem": (-GR_X, GR_X, GR_Y0, BRIDGE_WEB_Y[0], GR_Z0, KIT_PLATE_Z[0]), "haunch": (-GR_X, GR_X, GR_HAUNCH_Y0, BRIDGE_WEB_Y[0], FOOT_TOP, GR_Z0),
            "ledge": (*BRIDGE_X, LEDGE_Y0, BRIDGE_WEB_Y[0], KIT_PLATE_Z[1], WEB_TOP), "web": (*BRIDGE_X, *BRIDGE_WEB_Y, MAST_FOOT_Z, WEB_TOP),
            "rib": (out_edge, BRIDGE_X[0], *RIB_Y, LM_FACE_Z, WEB_TOP)}
C_MAST = {"mast": (-RAIL / 2, RAIL / 2, MAST_Y - RAIL / 2, MAST_Y + RAIL / 2, MAST_FOOT_Z, mast_top)}
C_MOTOR = {"lift motor": (RIB_X[0], RIB_X[0] + MOTOR_SQ, *LIFT_MOTOR_Y, MAST_FOOT_Z, LM_FACE_Z)}
C_COUPLER = {"coupler": (LM_AXIS[0] - 10.0, LM_AXIS[0] + 10.0, LM_AXIS[1] - 10.0, LM_AXIS[1] + 10.0, LM_FACE_Z + LM_RING_H + CPL_OFF_RING, LM_FACE_Z + LM_RING_H + CPL_OFF_RING + CPL_L)}
TRACK = {"track rail": (-1e3, 1e3, TRACK_Y - RAIL / 2, TRACK_Y + RAIL / 2, -11.0 - RAIL, -11.0), "rack curb": (-1e3, 1e3, CURB_Y0, RACK_TIP_Y, FLOOR_Z, CURB_TOP)}
lm_screws = {(sx, sy): (f"lift motor screw {'outer' if sx < 0 else 'inner'} {'front' if sy < 0 else 'rear'}",
                        (LM_AXIS[0] + sx * LM_HOLE / 2, LM_AXIS[1] + sy * LM_HOLE / 2, LM_FACE_Z + SHELF_T), "+z", M3_SHCS_DK) for sx in (-1, 1) for sy in (-1, 1)}
S_BR = [("grip's M5", (*GR_SCREW, KIT_PLATE_Z[1]), "+z", M5B_DK)]
S_M5 = [(f"mast M5 z {z:.0f}", (0.0, BRIDGE_WEB_Y[0], z), "-y", M5_SHCS_DK) for z in M5_MAST_Z]
ORDER_CART = [{"parts": C_PLATE}, {"parts": C_BRIDGE, "screws": S_BR}, {"parts": C_MAST, "screws": S_M5},
              {"parts": C_MOTOR, "screws": [v for k, v in lm_screws.items() if k != (1, -1)]}, {"parts": C_COUPLER}, {"parts": TRACK}]
bad = covered(ORDER_CART)
check("T-0286 assembly, cart: screws an earlier part covers (plate, bridge, mast, lift motor, then onto the track)", len(bad), 0, not bad, "; ".join(f"{a} by {b}" for a, b in bad))
bad = covered([{"parts": {**C_PLATE, **C_BRIDGE, **TRACK}}, {"parts": C_MAST, "screws": S_M5}])
check("T-0286 assembly, cart already on the track: mast M5 covered", len(bad), 0, len(bad) > 0, "cannot be done: " + "; ".join(f"{a} by {b}" for a, b in bad) + ". The mast goes in on the bench", down=True)
bad = covered([{"parts": C_BRIDGE}, {"parts": C_MOTOR, "screws": [lm_screws[(1, -1)]]}])
check("T-0286 lift motor's inner front screw under the whole rib: covered", len(bad), 0, len(bad) > 0, "reason it is left out: three screws hold the motor", down=True)

# (h) The pinion's set screw. KHK's steel SS1-20A: M4, hub 10 mm; no page read gives its height on the hub.
FLAT_L = 15.0                   # mm the shaft's flat, from its end [verified: the motor's page, above]
hub_top = TM_TIP_Z + 1.0 + PIN_LEN                                  # -45
flat_top = TM_TIP_Z + FLAT_L                                        # -51
reach_flat = max(hub_top - j for j in (3.0, 4.0, 5.0, 6.0)) + 1.25  # the highest edge of its 2.5 mm point [assumed] over the heights it could have [assumed: the brass BSS1-20A's is 4]
check("T-0286 pinion's set screw: top of the shaft's flat over the screw's point, 3 to 6 mm down the hub (mm)", flat_top - reach_flat, 0.0, flat_top - reach_flat < 0.0,
      f"does NOT hold: at 4 mm the screw's middle is at z {hub_top - 4:.0f}, {hub_top - 4 - flat_top:.0f} over the flat's end at {flat_top:.0f}. At any height from 3 to 6 mm its point is partly on the round", down=True)
FLAT_ADD = 6.0                  # mm [assumed design value] filed on, to the hub's end
check("T-0286 pinion's set screw: the same with the flat filed 6 mm longer (mm)", flat_top + FLAT_ADD - reach_flat, 0.5, flat_top + FLAT_ADD - reach_flat >= 0.5, "whatever the hub's screw height")
check("T-0286 the longer flat stops short of the motor's face (mm)", TM_FACE_Z - (flat_top + FLAT_ADD), 2.0, TM_FACE_Z - (flat_top + FLAT_ADD) >= 2.0, "clear of the pilot boss, 2 mm [assumed]")

print()
for name, value, limit, verdict, note in rows[_rows_0286:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))

# ---- T-0290: the lift nut in its room along the screw (ADR-0016 Amendment 3, C8) -----------------------------------------
_rows_0290 = len(rows)
# The nut: a plain brass T8 x 8 flange nut, no spring. Two sellers print the whole outline and two more its 15 mm; the nut
# chosen (Pololu 2688) is that pattern with M3 threads in its flange, but its own drawing is an image no session could read.
NUT_FL_D, NUT_FL_T = 22.0, 3.5  # mm flange [verified: https://www.hta3d.com/en/t8-8-brass-flange-nut-for-8-mm-trapezoidal-lead-screw, 2026-12-22]
NUT_BODY_D, NUT_BODY_L = 10.2, 10.0   # mm barrel, and its length from the flange [verified: same]
NUT_L = 15.0                    # mm overall [verified: https://start3dprint.si/Trapezna-Matica-T8-TR8x8-Medeninasta-prirobnico, 2026-12-22]
NUT_STUB = NUT_L - NUT_FL_T - NUT_BODY_L                            # 1.5: the barrel's short end, on the flange's other side [derived]
NUT_PCD = 16.0                  # mm its four holes' circle [verified: hta3d page above]
AB_NUT_L = 27.0                 # mm a spring-loaded T8 x 8 nut with the same flange, overall [verified: https://start3dprint.si/Trapezna-Matica-T8-TR8x8-Medeninasta-prirobnico-Anti-Backlash,
                                # 2026-12-22]; S-021's own length is in a drawing nobody could read, and cad draws it 25 [assumed]
ARM_Z = (-NUT_ARM_LOW, -18.0)   # mm the nut arm, from b: 10 thick since T-0374 (was -30, 12 thick), so that the coupler clears the motor's ring
COUPLER_TOP = LM_FACE_Z + LM_RING_H + CPL_OFF_RING + CPL_L          # 11.3: S-025, a card's thickness over the ring (T-0374; was 9.0, standing on the face)
SOCK_GUSSET = 16.0              # mm [cad: bin_shell.py GUSSET] the tower socket's printing gusset: 45 degrees under the ledge from the outer wall (x -117)
X_FAR = -40.0                   # mm the cart's furthest toward the tower, while homing [ADR-0016 C7: "x -40 to 619.5"]; the well is -37
for _name, _want in (("retriever_envelope.py", {"NUT_BELOW": -ARM_Z[0], "NUT_ARM_T": ARM_Z[1] - ARM_Z[0], "COUPLER_L": CPL_L}), ("bin_shell.py", {"GUSSET": SOCK_GUSSET})):
    _src = (Path(__file__).resolve().parents[2] / "cad" / "parts" / _name).read_text()
    for _k, _v in _want.items():
        _m = re.search(rf"^{_k} = ([\d.]+)", _src, re.M)
        _got = float(_m.group(1)) if _m else -1.0
        check(f"T-0290 {_k} as {_name} has it (mm)", _got, _v, abs(_got - _v) < 1e-9, "the rows below stand on it")
_cfg = (Path(__file__).resolve().parents[2] / "simulation/klipper/config/machine.cfg").read_text()
_c = LT.H.worst_corner()
home_over = (float(re.search(r"^variable_trip:\s*([\d.]+)", _cfg, re.M).group(1))       # the lift homes this far over travel height: trip and
             + LT.H.stop_distance(LT.H.SPEEDS["first approach"], _c["mode_hz"], _c["rotor_steps"])["total"])   # stop, as collide.py takes it
b_low = POCKET_FLOOR + P.CARD_THICKNESS_MM + P.HEAD_DROP_MM - 1.5   # 41.8: the cup on a pocket's last card, switch tripped
b_empty = b_low - P.CARD_THICKNESS_MM                               # 41.5: the cup on a pocket's bare floor
b_high = (P.BLOCKS_HIGH - 1) * P.PITCH_Z_MM + P.POCKET_WALL_TOP_MM + P.CARD_CLEARANCE_MM + P.CARD_THICKNESS_MM + P.HEAD_DROP_MM + home_over   # 184.3


def over_nut(r, x_cart=X_FAR):
    """Underside of the top rail's tower socket over a thing of radius r on the screw: the ledge, or the gusset where it reaches."""
    return SOCKET_Z0 - max(0.0, SOCK_GUSSET - max(0.0, x_cart + LM_AXIS[0] - r - wall_x0))


def nut_gaps(above, below):
    """(gap over the nut at the top of homing, gap under it at the lowest pick). `above`: (radius, height over the arm's top) of each
    step; `below`: how far it reaches down from the arm's top."""
    return (min(over_nut(r) - (b_high + ARM_Z[1] + h) for r, h in above),
            b_empty + min(ARM_Z[0], ARM_Z[1] - below) - COUPLER_TOP)


g_top, g_bot = nut_gaps([(NUT_FL_D / 2, NUT_FL_T), (NUT_BODY_D / 2, NUT_FL_T + NUT_STUB)], NUT_BODY_L)
check("T-0290 lift nut, flange on the arm's top, barrel down in it: to the socket over it, homing's overshoot in (mm)", g_top, GAP, g_top >= GAP,
      f"lift {home_over:.2f} over travel height, cart at x {X_FAR:.0f}; the flange's edge is under the printing gusset (z {over_nut(NUT_FL_D / 2):.2f}), the stub under the ledge ({SOCKET_Z0:.0f})")
check("T-0290 lift nut and its arm: to the coupler under them, cup on a bare pocket floor (mm)", g_bot, GAP, g_bot >= GAP, f"coupler's top z {COUPLER_TOP:.1f}; the barrel ends level with the arm's underside")
nut_room = [over_nut(NUT_FL_D / 2) - GAP - (b_high + ARM_Z[1]), over_nut(NUT_BODY_D / 2) - GAP - (b_high + ARM_Z[1]), b_empty + ARM_Z[1] - GAP - COUPLER_TOP]
check("T-0290 barrel inside the arm (mm of arm under its end)", ARM_Z[1] - ARM_Z[0] - NUT_BODY_L, 0.0, ARM_Z[1] - ARM_Z[0] - NUT_BODY_L >= 0.0, "level is enough: its hole goes through (T-0374)")
# the spring-loaded nut, every way up: flange on the arm's top or let into its underside, body up or down
ab_ways = {"flange on the arm, body down": nut_gaps([(NUT_FL_D / 2, NUT_FL_T)], AB_NUT_L - NUT_FL_T),
           "flange on the arm, body up": nut_gaps([(NUT_FL_D / 2, NUT_FL_T), (NUT_BODY_D / 2, AB_NUT_L)], 0.0),
           "flange let into the arm's underside, body up": nut_gaps([(NUT_BODY_D / 2, AB_NUT_L - (ARM_Z[1] - ARM_Z[0]))], 0.0)}
ab_best = max(ab_ways, key=lambda k: min(ab_ways[k]))
check(f"T-0290 a spring-loaded nut ({AB_NUT_L:.0f} mm), the best way up ({ab_best}): smaller end gap (mm)", min(ab_ways[ab_best]), GAP, min(ab_ways[ab_best]) < GAP,
      "does NOT fit: " + "; ".join(f"{k} {a:.1f} over, {b:.1f} under" for k, (a, b) in ab_ways.items()) + ". Reason for the plain nut", down=True)
room_all = over_nut(NUT_BODY_D / 2) - COUPLER_TOP - (b_high - b_empty)
check("T-0290 the same with the arm placed anywhere: room between ledge and coupler less the travel, less the nut (mm)", room_all - AB_NUT_L, 2 * GAP, room_all - AB_NUT_L < 2 * GAP,
      f"does NOT fit: {room_all:.2f} mm of room at the barrel's radius even with the gusset out of the way", down=True)

# What the plain nut gives up is the spring. The carriage's weight does its work: it keeps the nut on one flank of the thread
# as long as nothing pushes up harder. Only parts whose mass is read are counted; the plate, wheels, block and motor mount add to it.
lift_n = (R11_KG + flat_kg + RG_RAIL_G_MM * RG_RAIL_L / 1000 + RG_BLOCK_KG + HEAD_DRAWN_KG) * g
LIFT_DRAG_N = 1.0               # N [assumed] four V-wheels and the umbilical, resisting the carriage's own weight on the way down
z_acc = float(re.search(r"^max_z_accel:\s*([\d.]+)", _cfg, re.M).group(1)) / 1000      # m/s2
seat_travel = lift_n * (1 - z_acc / g) - LIFT_DRAG_N
check("T-0290 plain nut: weight left on its flank, going down at full acceleration (N)", seat_travel, 0.0, seat_travel > 0.0,
      f"{lift_n:.2f} N counted, drag {LIFT_DRAG_N} [assumed]: it floats, and its play shows, over {lift_n * (1 - z_acc / g):.1f} N of drag. B-002 step 37 measures it")
check("T-0290 plain nut: the same while the cup touches (N)", seat_travel - TOUCH_N, 0.0, seat_travel - TOUCH_N > 0.0, f"touch {TOUCH_N} N [assumed]; the count of a stack rests on this one")

# The nut on the arm: 4 x M3 x 10 (F-003) up through the arm into the flange's M3 threads, heads sunk in the arm's underside
NUT_SCREW_L, NUT_CB = 10.0, 3.5 # mm (T-0374; was 5.2 in the 12 mm arm); counterbore from the underside [assumed design values]
nut_grip = ARM_Z[1] - ARM_Z[0] - NUT_CB                             # 6.5 mm of print under the head
nut_thread = NUT_SCREW_L - nut_grip                                 # 3.5: all of the flange
check("T-0290 nut screws: thread in the 3.5 mm flange (mm)", nut_thread, 2.5, 2.5 <= nut_thread <= NUT_FL_T + 1e-9, "five turns or more, and the tip does not pass the flange's top")
check("T-0290 nut screws: heads under flush in the arm's underside (mm)", NUT_CB - 3.0, 0.5, NUT_CB - 3.0 >= 0.5, "3.0 mm heads (DIN 912)")
NUT_HOLE = NUT_BODY_D + 0.4     # mm the barrel's hole in the arm [assumed design value]
check("T-0290 nut screws: print between a screw's hole and the barrel's (mm)", (NUT_PCD - M3_CLEAR - NUT_HOLE) / 2, 2 * LINE_W, (NUT_PCD - M3_CLEAR - NUT_HOLE) / 2 >= 2 * LINE_W)
check("T-0290 nut screws: a head beside the barrel (mm)", (NUT_PCD - M3_SHCS_DK - NUT_BODY_D) / 2, 0.0, (NUT_PCD - M3_SHCS_DK - NUT_BODY_D) / 2 >= 0.0, "neither moves; they need only not overlap")
nut_x = head_pull_n(M3_SHCS_DK, M3_CLEAR) / (stall_n / 4)
check("T-0290 nut screws at a lift stall with the head held down: heads' seats over their share (x)", nut_x, 3.0, nut_x >= 3.0, f"{stall_n:.0f} N on four; held up, the flange presses on the arm instead")
# (the arm's own bending, and what holds it: block "T-0357")

print()
for name, value, limit, verdict, note in rows[_rows_0290:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
print(f"T-0290 any nut fits this arm that stands no more than {nut_room[0]:.1f} mm over its top at the flange, {nut_room[1]:.1f} at the barrel, and reaches no more than {nut_room[2]:.1f} down from it")

# ---- T-0287: the shelf joint with what cad has since cut into the lintel's top ---------------------------------------
# ADR-0016 Amendment 1 took the lintel's top whole. Every bin's now has two slots through its 4 mm top plate for the joint
# frames' hooks (T-0251) and a lid's reed seat with its wire channel (T-0270). On a lower bin they are empty: hooks and reeds
# are used on the top level only, where nothing stands on the lintel, so the shelf's load and a hook's never meet.
# Read from cad/parts/bin_shell.py. All [derived from assumed]: elastic, PLA, the faces flat.
_rows_0287 = len(rows)
_, BS = cad_part("bin_shell.py")
SLOTS = (BS["SLOT_X"], (bin_w - BS["SLOT_X"][1], bin_w - BS["SLOT_X"][0]))              # 2 to 10.2, 205.8 to 214
_reed_seat = (BS["LID_REED_X"] - BS["REED_SEAT_L"] / 2, BS["LID_REED_X"] + BS["REED_SEAT_L"] / 2)      # 171.3 to 180.7
CUTS_HOOK = [(*x, *BS["SLOT_Y"]) for x in SLOTS]                    # (x0, x1, y0, y1)
CUTS_REED = [(*_reed_seat, BS["LID_REED_Y"] - BS["REED_SEAT_W"] / 2, BS["LID_REED_Y"] + BS["REED_SEAT_W"] / 2),
             (_reed_seat[1], bin_w, BS["LID_REED_Y"] - BS["CH_W"]["lintel"] / 2, BS["LID_REED_Y"] + BS["CH_W"]["lintel"] / 2)]
_groove = BS["PANEL_TONGUE_W"] / 2 + BS["FIT"]                      # the tongues' grooves in the upper bin's underside bear on nothing
CUTS_OLD = [(a - 0.5, b + 0.5, -P.ENCLOSURE_SHELL_MM / 2 - _groove, -P.ENCLOSURE_SHELL_MM / 2 + _groove) for a, b in BS["FRONT_TONGUE_X"]] + \
           [(x - BS["CLIP_WAIST"] / 2, x + BS["CLIP_WAIST"] / 2, -P.ENCLOSURE_SHELL_MM, BS["CLIP_Y1"]) for x in BS["CLIP_X"]]
_clip_len = P.ENCLOSURE_SHELL_MM + BS["CLIP_Y1"] - BS["CLIP_RECESS"]                    # 4.4 mm of clip in the joint
CLIP_A = (BS["CLIP_WAIST"] - BS["CLIP_TAPER"] / 2) * _clip_len      # 11 mm2 of clip across the joint, each
CLIP_YC = -P.ENCLOSURE_SHELL_MM + BS["CLIP_RECESS"] + _clip_len / 2                     # 0.2: where a clip pulls


def shelf_joint(x0, x1, cuts, moment, weight, clip=1.0, dy=0.02):
    """The joint face between x0 and x1 with the clips pulling and the face only ever pushing: (bearing area mm2, second moment
    of what works mm4, y where the pushing starts, peak pressure MPa, pull per clip N) under `moment` about y = -1.5 and `weight`.
    `clip` scales a clip's stiffness against plain PLA of its section."""
    ys = [-P.ENCLOSURE_SHELL_MM + dy * (i + 0.5) for i in range(int(round((LINTEL_Y + P.ENCLOSURE_SHELL_MM) / dy)))]
    wid = [x1 - x0 - sum(max(0.0, min(b, x1) - max(a, x0)) for a, b, c, d in cuts if c < y < d) for y in ys]
    clips = clip * CLIP_A * sum(1 for x in BS["CLIP_X"] if x0 < x < x1)

    def sums(n):
        force = sum((y - n) * w for y, w in zip(ys, wid) if y > n) * dy - (n - CLIP_YC) * clips
        about = sum((y - n) * w * (y + 1.5) for y, w in zip(ys, wid) if y > n) * dy - (n - CLIP_YC) * clips * (CLIP_YC + 1.5)
        return force, about
    lo, hi = CLIP_YC, LINTEL_Y - 0.1                                # the weight's place behind y = -1.5 grows with n
    for _ in range(40):
        n = (lo + hi) / 2
        f, m = sums(n)
        lo, hi = (n, hi) if f > 0 and m / f < moment / weight else (lo, n)
    f, m = sums(n)
    k = weight / f
    second = sum((y - n) ** 2 * w for y, w in zip(ys, wid) if y > n) * dy + (n - CLIP_YC) ** 2 * clips
    return sum(wid) * dy, second, n, k * (LINTEL_Y - n), k * (n - CLIP_YC) * CLIP_A * clip


full_n = bin_n + cards_n
sj_was = shelf_joint(0.0, bin_w, CUTS_OLD, m_full, full_n)                              # the face as Amendment 1 took it
sj_hook = shelf_joint(0.0, bin_w, CUTS_OLD + CUTS_HOOK, m_full, full_n)
sj_now = shelf_joint(0.0, bin_w, CUTS_OLD + CUTS_HOOK + CUTS_REED, m_full, full_n)      # as drawn today
check("T-0287 shelf joint as drawn: peak pressure under a full upper bin (MPa)", sj_now[3], PRINT_MPA, sj_now[3] <= PRINT_MPA,
      f"{sj_was[3]:.2f} on a whole top; bearing {sj_was[0]:.0f} -> {sj_hook[0]:.0f} with the hook slots -> {sj_now[0]:.0f} mm2 with the reed's seat too; "
      f"only the part behind y {sj_now[2]:.1f} pushes; {sj_now[4]:.0f} N a clip")
check("T-0287 shelf joint as drawn: what the cuts take from the joint face's own stiffness (share)", 1 - sj_now[1] / sj_was[1], 0.10,
      sj_now[1] / sj_was[1] >= 0.90, "second moment of what works in the face; limit [assumed]. The face is not the soft part: see the neck, below")
sj_swept = {c: (shelf_joint(0.0, bin_w, CUTS_OLD, m_full, full_n, c), shelf_joint(0.0, bin_w, CUTS_OLD + CUTS_HOOK + CUTS_REED, m_full, full_n, c)) for c in (0.1, 1.0, 10.0)}
sj_loss = {c: 1 - b[1] / a[1] for c, (a, b) in sj_swept.items()}
check("T-0287 the same with a clip ten times softer or stiffer than plain PLA: the most the cuts take (share)", max(sj_loss.values()), 0.10,
      max(sj_loss.values()) <= 0.10 and all(b[3] <= PRINT_MPA for a, b in sj_swept.values()),
      "; ".join(f"x{c:g}: {sj_loss[c] * 100:.1f} %, pushes behind y {b[2]:.1f}, {b[3]:.2f} MPa" for c, (a, b) in sj_swept.items()))
top_h = BS["LINTEL_TOP"]                                            # 4 mm: the height the slots run through


def plate_i(cuts):
    """Second moment (mm4) of the lintel's top plate cut level, front to back, about its own middle; the cuts taken right through."""
    parts = [(bin_w * (LINTEL_Y + P.ENCLOSURE_SHELL_MM), (LINTEL_Y - P.ENCLOSURE_SHELL_MM) / 2, LINTEL_Y + P.ENCLOSURE_SHELL_MM, 1)] + \
            [((b - a) * (d - c), (c + d) / 2, d - c, -1) for a, b, c, d in cuts]
    area = sum(s_ * a for a, y, h, s_ in parts)
    yc = sum(s_ * a * y for a, y, h, s_ in parts) / area
    return sum(s_ * (a * h ** 2 / 12 + a * (y - yc) ** 2) for a, y, h, s_ in parts)


neck_give, plate_give = NECK_H / (neck_i * stiffer_used), top_h / plate_i(CUTS_OLD + CUTS_HOOK + CUTS_REED)
check("T-0287 lintel's top plate as cut, against the neck: its share of the neck's give", plate_give / neck_give, 0.10, plate_give / neck_give <= 0.10,
      f"{plate_i(CUTS_OLD):.0f} -> {plate_i(CUTS_OLD + CUTS_HOOK + CUTS_REED):.0f} mm4 against the webbed neck's {neck_i * stiffer_used:.0f}; the neck (z 40.8 to 45.1) has no cut in it, so it still sets the sag")
# The bound: the lintel outside each slot's inner edge (10.2 mm at each end) carries nothing at all, neck and all. The land
# webs, which do most of the work, stand at x 72 and 144 and keep theirs, so this is worse than the slots can be.
end_strip = BS["SLOT_X"][1]
bound = bin_w / (bin_w - 2 * end_strip)                             # 1.104
check("T-0287 shelf, both ends outside the slots taken as carrying nothing: back edge sag, full, after creep (mm)", webs["creep"] * bound, P.LID_CLEARANCE_MM,
      webs["creep"] * bound < P.LID_CLEARANCE_MM, f"{webs['creep']:.3f} on a whole lintel, x{bound:.3f} at the very most")
check("T-0287 shelf, the same: rear-row height change, empty to full, at half the modulus (mm)", webs["fill_rear"] * CREEP * bound, HEIGHT_CHECK,
      webs["fill_rear"] * CREEP * bound < HEIGHT_CHECK, f"{webs['fill_rear']:.3f} -> {webs['fill_rear'] * bound:.3f} new; half a card's height check breaks below {webs['break_check'] * bound:.0f} MPa (was {webs['break_check']:.0f})")
check("T-0287 clips against the hook slots along the wall (mm of whole lintel between)", BS["CLIP_X"][0] - BS["CLIP_END"] / 2 - end_strip, GAP,
      BS["CLIP_X"][0] - BS["CLIP_END"] / 2 - end_strip >= GAP, "no clip pulls beside a slot")
# B-005's coupon is the lintel over x 0 to 72: one hook slot, no reed seat. It reads COUPON_SOFTER times a whole bin.
COUPON_SOFTER = 1.26            # [derived, rough: finding T-0095, human/bench/B-005]
TH_J1A, TH_J1B, TH_J1C = 0.30, 0.10, 0.50   # mm [assumed] lanes/qa/thresholds.md TH-J1a to c
c_bound = P.PITCH_X_MM / (P.PITCH_X_MM - end_strip)                 # 1.165: a coupon with the slot against one without, at most
for label, v, lim in (("back edge, full (TH-J1a)", webs["full"], TH_J1A), ("rear row, empty to full (TH-J1b)", webs["fill_rear"], TH_J1B),
                      ("back edge after a week (TH-J1c)", webs["creep"], TH_J1C)):
    v *= COUPON_SOFTER
    check(f"T-0287 B-005 coupon with the slot, at most: {label} (mm)", v * c_bound, lim, v * c_bound < lim,
          f"{v:.3f} expected without it; a coupon printed WITHOUT the slot that reads {lim / c_bound:.3f} or less passes for the slotted bin too")

print()
for name, value, limit, verdict, note in rows[_rows_0287:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))

# ---- T-0297: the cut top rail and the Z home line's lead-ins, as cad/parts/bin_shell.py draws them -------------------
# The drawing's own functions are run here (they need no solids), at 2, 3 and 4 columns, so a changed cut, rib or lead-in fails.
_rows_0297 = len(rows)


def drawn(*names, **stubs):
    """The named functions of bin_shell.py, run on its own constants (BS). A name no longer there is a KeyError: re-read the drawing."""
    env = {**cad_part("bin_shell.py")[1], **stubs}
    for node in cad_part("bin_shell.py")[0].body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            exec(compile(ast.Module([node], []), "bin_shell.py", "exec"), env)
    return env


CR = drawn("_rail_x0", "top_rail_pieces", "zh_lead_ins_bin", lead_in=lambda x, side, z, size: (x, side, z, size))
CUT_TOL = 1.5                   # mm [assumed] length error of a hand-cut or bought piece, each
wedges = drawn("frame_wedges", _wedge=lambda a, b, *r, **k: (a, b))["frame_wedges"]()   # -10 to -5.5, +6 to +12 about the seam
for n in N_COLS:
    pcs = CR["top_rail_pieces"](n)
    cut_want = [(rail_x0, 2 * bin_w)] + [(c * bin_w, (c + 1) * bin_w) for c in range(2, n)]
    cut_off = max([abs(a - b) for p_, q in zip(pcs, cut_want) for a, b in zip(p_, q)] + [99.0 * abs(len(pcs) - len(cut_want))])
    check(f"T-0297 top rail as drawn at {n} columns: pieces off ADR-0027's cuts (mm)", cut_off, 0.01, cut_off <= 0.01,
          f"{' + '.join(f'{b - a:.0f}' for a, b in pcs)} mm from the tower's stop at x {rail_x0:.0f}; every end flush with a column's right face, under a joint frame")
    foll_end = n * bin_w - P.PITCH_X_MM / 2 + STRIKER_GAP + STOP_PAST + TONGUE[0] / 2    # the follower with the cart on the hard stop
    check(f"T-0297 top rail as drawn at {n} columns: left past the follower at the hard stop (mm)", pcs[-1][1] - foll_end, 5.0, pcs[-1][1] - foll_end >= 5.0,
          "so the cap needs no socket")
cuts_n = max(N_COLS) - 2                                            # 2: the pieces left of the last seam at 4 columns (x 648), the starter's one of them
drift = cuts_n * CUT_TOL + (68e-6 - 23e-6) * 10 * ((max(N_COLS) - 1) * bin_w - rail_x0)      # two cuts, and PLA against the rail over 10 K
seam_room = min(-wedges[0][1], wedges[1][0])
check("T-0297 a seam moved by the cuts and 10 K, still between the rib's two wedges (mm)", drift, seam_room, drift <= seam_room,
      f"worst at the second seam of 4 columns: {cuts_n} cuts of {CUT_TOL} and {drift - cuts_n * CUT_TOL:.2f}; wedges {wedges[0][0]:.0f} to {wedges[0][1]:.0f} and "
      f"+{wedges[1][0]:.0f} to +{wedges[1][1]:.0f} of it, so each rail end keeps a whole wedge")
# Across the wall (y): the frame's tab locates the frame (no play backward), its rib the rail (no play), and the tower socket
# only carries the rail: its web and pad stand SOCKET_Y_PLAY off, so that a frame printed long or short does not bend the rail.
# Behind the rail a screw through the pad is then set to touch it where the frames hold it (T-0328).
FRAME_PRINT = 0.0023            # [assumed] a frame's print error along y (finding T-0252); B-006 reads it off the first frame
tab_to_rib = CR["GUIDE_Y"] - CR["SLOT_Y"][1]                        # 214.6
play_y = CR["SOCKET_Y_PLAY"]
check("T-0297 tower socket's play across the rail against the frame's print error (mm)", play_y, FRAME_PRINT * tab_to_rib, play_y >= FRAME_PRINT * tab_to_rib,
      f"{FRAME_PRINT * 100:.2f} % of {tab_to_rib:.1f} mm from tab to rib: two locators do not fight")
# What play behind the rail costs. The follower's push is always backward. Left of the first frame nothing but the socket holds
# the rail's tower end: with play there the rail turns about the rib at x 216 (the frame at x 432 has 1 mm of room forward, and a
# 22 mm rib on two tabs resists no such moment). Right of x 216 both frames hold it and it is straight.
# Left bare, the socket's 0.5 mm was up to 0.25 mm at the cup (finding T-0297). The pad screw leaves PAD_SET, how well it is set,
# or what its length falls short by with the rail as far forward as the socket lets it lie, if that is more.
first_seam = bin_w                                                  # 216
screw_x = CR["PAD_SCREW_X"] - P.ENCLOSURE_TOWER_MM                  # -91
tip_front = CR["Y_BACK"] + CR["SHELL"] - CR["PAD_BORE"][1] - CR["PAD_SCREW_L"]   # 238: the tip with the head home in its counterbore
rail_front = CR["RAIL_BACK"] - play_y                               # 238.5: the rail's back face, the rail against the front web
check("T-0328 pad screw: the tip's reach past the most forward rail (mm)", rail_front - tip_front, CR["PAD_SET"], rail_front - tip_front >= CR["PAD_SET"],
      f"tip from y {tip_front:.1f} (head home) back to the pad's face; the rail's back face can be at {rail_front:.1f} to {CR['RAIL_BACK'] + play_y:.1f}")
play_left = max(CR["PAD_SET"], tip_front - rail_front)              # behind the rail, the screw set
turn = play_left / (first_seam - screw_x)                           # rad: the rail's end gone back onto the screw
back_at = {c: turn * (first_seam - (c + 0.5) * P.PITCH_X_MM) * arm for c in range(P.POCKET_COLS_PER_BLOCK)}   # at the cup, front row
back_txt = ", ".join(f"{v:.2f}" for v in back_at.values())
tip_lo, tip_hi = foll_lo * (first_seam - P.PITCH_X_MM / 2), foll_hi * (first_seam - P.PITCH_X_MM / 2)
check("T-0297 cup height moved by the tower socket's play, column 0's first pockets, front row (mm)", back_at[0], HEIGHT_CHECK, back_at[0] < HEIGHT_CHECK,
      f"up to {back_txt} mm at the three pocket columns of bin column 0, 0 from there on, with the pad screw set to within {CR['PAD_SET']} mm of the rail [assumed]; "
      f"the check allows {CR['PAD_SET'] * HEIGHT_CHECK / back_at[0]:.2f} mm. The push turns the rail with {tip_lo:.0f} to {tip_hi:.0f} N mm there, "
      f"{tip_hi / (first_seam - screw_x):.1f} N on the screw at most")
pad_give = first_seam - screw_x
check("T-0297 the span part 0027 takes from the tower socket to the first frame, off the pad screw's place (mm)", span_starter, pad_give, abs(span_starter - pad_give) < 0.01,
      "so the row '0027 top rail on joint frames' holds at column 0 with the screw on the rail")
# ---- T-0332 (ADR-0027 Amendment 4): the frame cut in two. The post's piece stays on the wall, the strut in front lifts out. ----
# The follower's push reaches the strut through a groove in the post's plate bearing on a ridge under the strut's tongue. As
# drawn that has no play backward, so it adds its own give only. Two screws clamp the lap: the rail hangs 12 mm in front of the
# post, and without them the lap is a hinge there, the post leans forward and takes up the joint's room and the tabs'.
lap_z, tongue_t = CR["JOINT_Z"], CR["LID_T"] - CR["JOINT_Z"]
bear_z = lap_z - CR["JOINT_RIDGE"][1] / 2                            # 2.65: the middle of the bearing face, over the strut's underside
def neck_give(y_len, z0, z1, wide):                                 # mm/N at the bearing face: a strip bent by its own offset, and stretched
    e_long = E_PLA / CREEP
    return y_len * (bear_z - (z0 + z1) / 2) ** 2 / (e_long * wide * (z1 - z0) ** 3 / 12) + y_len / (e_long * wide * (z1 - z0))
joint_give = neck_give(CR["JOINT_GROOVE"][0] - CR["JOINT_LAP"][0] + CR["JOINT_FIT"], lap_z, CR["LID_T"], STRUT_W) + \
    neck_give(CR["JOINT_LAP"][1] - CR["JOINT_GROOVE"][0], 0.0, CR["JOINT_GROOVE"][1], STRUT_W - CR["CH_W"]["strut"])   # as if the screws did not help
hung_n = (0.1 + 0.332 / 2 + 0.45 + 0.035) * g                       # 216 mm of rail, a lid's rear half, ADR-0018's 0.45 kg, the piece itself [assumed]
front_y, foot_y, rail_y = CR["LINTEL_Y"] - CR["LINTEL_SKIN"], CR["Y_BACK"], CR["GUIDE_Y"]     # the frame as a beam: bins' fronts, post, rail
lap_m = hung_n * (foot_y - rail_y) / (foot_y - front_y) * (CR["JOINT_SCREWS"][0][1] - front_y)       # N mm, sagging
screw_n = lap_m / (CR["JOINT_LAP"][1] - CR["JOINT_FIT"] - CR["JOINT_SCREWS"][0][1]) / len(CR["JOINT_SCREWS"])   # over the tongue's end
hold_n = math.pi * 2.0 * lap_z * 5.0                                # 5 MPa of shear on an M2 thread's cylinder in PLA [assumed]
check("T-0332 the strut's screws: thread's hold over the pull of the frame's own bending, times", hold_n / screw_n, 5.0, hold_n / screw_n >= 5.0,
      f"{lap_m:.0f} N mm at the lap with {hung_n:.1f} N hung on the frame: {screw_n:.1f} N a screw against {hold_n:.0f}")
tongue_mpa = 6 * lap_m / (STRUT_W * tongue_t ** 2)
check("T-0332 the strut's tongue, bent by the same moment (MPa)", tongue_mpa, 10.0, tongue_mpa <= 10.0, "held for months: a third of PLA's strength at most [assumed]")
def joint_moves(back):                                              # mm at the cup: a play backward is taken up under the mast's own push
    return back * arm
joint_rep = vary_0027 * joint_give * arm + joint_moves(CR["JOINT_BACK"])
check("T-0332 top rail on two-piece frames: repeatable cup height change (um)", (rep_0027 + joint_rep) * 1000, TOUCH_SD * 1000, rep_0027 + joint_rep < TOUCH_SD,
      f"row 0027's {rep_0027 * 1000:.1f} + the joint's {joint_rep * 1000:.1f}: give {joint_give * 1000:.1f} um/N, play backward {CR['JOINT_BACK']:g} mm; one rule (T-0180)")
check("T-0332 the same with 0.1 mm of play backward planted", (rep_0027 + joint_rep + joint_moves(0.1)) * 1000, TOUCH_SD * 1000,
      rep_0027 + joint_rep + joint_moves(0.1) >= TOUCH_SD, "does NOT pass: reason the ridge is drawn on the groove's face, not clear of it", down=True)
lean_n = hung_n * (foot_y - rail_y) / (POST_H + CR["LID_T"] / 2)      # N forward at a hinged joint
push_n = foll_lo * (POST_H - CR["RAIL"] / 2) / (POST_H + bear_z)      # N: the least push, brought from the rail's axis to the joint
tab_room = CR["SLOT_Y"][1] - CR["SLOT_Y"][0] - CR["TAB_T"]           # 1.0
loose = (CR["JOINT_FIT"] + tab_room) * lean_n / push_n * arm          # still open where a frame's share of the push first closes it
check("T-0332 the same with the screws left out", (rep_0027 + joint_rep + loose) * 1000, TOUCH_SD * 1000, rep_0027 + joint_rep + loose >= TOUCH_SD,
      f"does NOT pass: {lean_n:.2f} N leans the post forward by up to {CR['JOINT_FIT'] + tab_room:.1f} mm between pushes; reason the lap is screwed", down=True)
scat_0332 = scat_0027 * (1 + joint_give / give_0027)
check("T-0332 top rail on two-piece frames: scatter at a touch (um)", scat_0332 * 1000, TOUCH_SD * 1000 / 2, scat_0332 < TOUCH_SD / 2)
# The Z home line (T-0253): out of a gap wider than 2 mm the lever has risen free, so the edges it meets lead in ZH_FAR.
check("T-0297 Z home line, lead-in beside an open gap as drawn (mm)", CR["ZH_FAR"], ZH_FAR_NEED, ZH_FAR_NEED <= CR["ZH_FAR"] <= ZH_FAR_NEED + 0.2,
      f"{SW_FP - OP_ZH_MIN - 1.0:.1f} the free lever's rise + {ZH_FAR_NEED - (SW_FP - OP_ZH_MIN - 1.0):.2f} the most the ceiling comes nearer; 3.1 alone leaves a face where a bin floor sits low")
# T-0465 (ADR-0020 Amendment 1 item 2): the first column's left edge alone stands beside an open gap, the well; every other bin edge is at a seam.
_leads = {io: {(c[0], c[1]): c[3] for c in CR["zh_lead_ins_bin"](io)} for io in (False, True)}
_edges = {(0.0, 1), (bin_w, -1)}
well_lead = _leads[True].get((0.0, 1), 0.0)
seam_leads = [_leads[False].get(e, 0.0) for e in sorted(_edges)] + [_leads[True].get((bin_w, -1), 0.0)]
check("T-0465 Z home line, the input/output bin's edge at the well as drawn (mm)", well_lead, ZH_FAR_NEED, well_lead >= ZH_FAR_NEED and set(_leads[True]) == _edges,
      "0 means the edge has none; no other edge of that floor is cut, position 7's opening included")
check("T-0465 Z home line, the shallowest bin edge at a seam as drawn (mm)", min(seam_leads), zh_step, min(seam_leads) >= zh_step and set(_leads[False]) == _edges,
      "it takes the step between two neighbouring floors")
check("T-0297 Z home line, every other edge as drawn (lids, struts, the tower lid) (mm)", CR["ZH_LEAD"], zh_step, CR["ZH_LEAD"] >= zh_step)
# T-0247: at the tower's seam nothing ties the two stacks, so the step is larger than zh_step. Decided 2.5 mm, drawn by T-0460.
_bp_spec = importlib.util.spec_from_file_location("mech_bin_placement", Path(__file__).resolve().parent / "bin_placement.py")
BP = importlib.util.module_from_spec(_bp_spec)      # by path: cad loads this file from its own folder
_bp_spec.loader.exec_module(BP)
seam_step = max(sum(v for _, v, _ in terms) for terms in LT.seam_steps().values())
check("T-0247 tower's seam, lead-in as drawn (mm)", CR["ZH_LEAD_TOWER"], seam_step,
      seam_step <= CR["ZH_LEAD_TOWER"] == LT.ZH_LEAD_TOWER and LT.LEVER_W == SW_LEVER_W and LT.ZH_LEAD_ELSEWHERE == ZH_LEAD,
      "the first column's lid at x 0 and the tower lid (ICD-01 section 5); cad/parts/_zhome_line.py walks the lever over it with either stack that much lower")
check("T-0247 the same with the 1.0 mm of every other edge", CR["ZH_LEAD"], seam_step, CR["ZH_LEAD"] < seam_step, "does NOT hold: reason these two edges lead in further", down=True)
# T-0464 (ADR-0020 Amendment 1): HOME's first raise needs a ceiling over the lever. The places are found on the solids by lanes/mech/home_raise.py; here
# is the arithmetic of the two changes decided there, both drawn by T-0465.
_open7 = cad_part("pocket_study.py")[1]["POCKET_W"]               # 64.9: position 7's floorless opening along x (photo_station.py OPEN_X)
check("T-0464 first raise at the first pocket column, bottom level: position 7's opening over the 3 mm lever, without the bridge (mm)", _open7, ZH_GAP_MAX,
      _open7 > ZH_GAP_MAX, "does NOT hold: 64.9 mm with nothing over the lever, so the band meets the bin first; reason for the bridge", down=True)
check("T-0464 the same with the bridge as drawn: the lever's strip covered, in front and behind (mm)", min(ZH_LINE[0] - ZH_BRIDGE_Y[0], ZH_BRIDGE_Y[1] - ZH_LINE[1]), 0.5,
      min(ZH_LINE[0] - ZH_BRIDGE_Y[0], ZH_BRIDGE_Y[1] - ZH_LINE[1]) >= 0.5 - 1e-9 and ZH_BRIDGE_Y == tuple(CR["ZH_Y"]), f"y {ZH_BRIDGE_Y[0]} to {ZH_BRIDGE_Y[1]}, {ZH_BRIDGE_T:g} mm thick")
_br_i = (ZH_BRIDGE_Y[1] - ZH_BRIDGE_Y[0]) * ZH_BRIDGE_T ** 3 / 12
br_sag = 0.25 * (_open7) ** 3 / (48 * 1500.0 * _br_i)                  # hinged ends, the pessimistic way; PLA at 1,500 MPa [assumed]
check("T-0464 the bridge bent by the lever's 0.25 N (mm)", br_sag, 0.15, br_sag <= 0.15, "the lever trips that much later at most; home_raise.py's worst case allows 0.15")
seam_notch = 2 * max(seam_leads) + 1.0
check("T-0464 a bin seam with its two lead-ins as drawn and a 1.0 mm gap against the lever's width (mm)", seam_notch, SW_LEVER_W, seam_notch <= SW_LEVER_W + 1e-9,
      "the lever cannot rise into it")
check("T-0464 the same with 4.7 mm on both edges, as drawn until T-0465", 2 * CR["ZH_FAR"], SW_LEVER_W, 2 * CR["ZH_FAR"] > SW_LEVER_W, "does NOT hold: the lever rises up to 3 mm and trips late", down=True)
# T-0460: the stop's tab with the tower high. Two questions: does its lead-in take the step from the tower's lid, and do its slots reach.
check("T-0460 stop's tab, lead-in as drawn against the most it can stand under the tower's lid (mm)", CR["HS_LEAD"], HS_STOP_LOW,
      CR["HS_LEAD"] >= HS_STOP_LOW and CR["HS_PLATE_T"] >= CR["HS_LEAD"] + 0.1, f"plate {CR['HS_PLATE_T']} mm, so the lead-in ends in a face; the 1.5 of T-0228 was {HS_STOP_LOW - 1.5:.1f} short")
_unloaded = [t for t in LT.seam_steps()["out of the well, tower high"] if "the tower's" not in t[0] and " kg on " not in t[0]]
tab_need = sum(v for _, v, _ in _unloaded) + 0.10          # the tab printed high; nothing stands on the lid while the stop is set
tab_short = max(0.0, tab_need - HS_SLOT)
well_terms = [t for t in LT.well_column0(LT.LID_T_DRAWN, LT.TOP_LOAD_KG) if t not in LT.TAB_SET]
tab_left = LT.home_margin([("the slots end before the tab is down", tab_short, "")] + well_terms)
check("T-0460 stop's slots, tower at its highest: room left at home over the reach drive with the tab at their end (mm)", tab_left, LT.MARGIN_WANTED, tab_left >= LT.MARGIN_WANTED,
      f"the tab wants to come {tab_need:.2f} down, the slots give {HS_SLOT}: it stays {tab_short:.2f} high, {LT.TOP_LOAD_KG:g} kg on the lid. Held down while it is "
      f"tightened; if it slips up by {LT.TAB_SET[0][1]:.1f} there, {tab_left - LT.TAB_SET[0][1]:.2f} is left")
with contextlib.redirect_stdout(io.StringIO()):
    low_ok, place_rc = LT.tower_low_report(), BP.main()
check("T-0247 tower low: every row of lift_tolerance.py's TOWER LOW", float(low_ok), 1.0, low_ok, "python3 lanes/mech/lift_tolerance.py")
check("T-0247 bin placement: inside 3.0 mm at a pocket, and as ICD-01 section 6 states it", float(place_rc == 0), 1.0, place_rc == 0, "python3 lanes/mech/bin_placement.py")
_icd = (Path(__file__).resolve().parents[2] / "docs" / "interfaces" / "ICD-01-mechanical.md").read_text(encoding="utf-8")
_said = re.search(r"both its edges lead in \*\*([0-9.]+) mm\*\*", _icd)
icd_far = float(_said.group(1)) if _said else 99.0
check("T-0297 Z home line, ICD-01 section 5's figure off the drawn one (mm)", abs(icd_far - CR["ZH_FAR"]), 0.0, abs(icd_far - CR["ZH_FAR"]) < 1e-6,
      "read from the row 'The Z home line'; over 90 means the sentence is no longer found")

print()
for name, value, limit, verdict, note in rows[_rows_0297:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))

# ---- T-0318: the lift carriage on the bought plate (ADR-0016 Amendment 3, C7 item 8) ---------------------------------
# The lift side is drawn from these names (T-0338: cad/parts/beam_root.py, retriever_envelope.py), the cart side from GR_, KIT_PLATE_Z and
# FOOT_TOP above (T-0319).
# The plate's outline and holes (KP_; its side and wheel holes stand with part 13's drive): page 2 of a seller's sheet for this pattern (65.5 square, 3 mm, 6061-T5), an image, read by eye.
# [verified: https://handsontec.com/dataspecs/linear%20motion/V-Slot%20Gantry%20Plate-20mm.pdf, 2026-12-22]. That S-024's plate has
# the same holes is [assumed]: VXB's page gives none (two were read off its picture, T-0539). B-002 step 45 measures it.
_rows_0318 = len(rows)
KP_HOLE, KP_ECC = 5.1, 7.2      # mm; 7.2 in the outer and middle rows of one column (eccentrics), 5.1 everywhere else
KP_SLOT = (12.95, 5.0)          # mm half-length [derived: scaled off the sheet's drawing] and width of the slot across the rail in each outer row
KP_SMALL = ((-24.9, -15.4), (-4.75, 4.75), (15.4, 24.9))            # mm across: the 3 mm slots 27.7 from the middle [derived from the sheet]
LC_TOP = LIFT_PLATE_TOP                                             # b - 10, kept
LC_MID = LC_TOP - KP_SIDE / 2                                       # b - 42.75
LC_AXLE = (LC_MID + KP_ROW, LC_MID - KP_ROW)                        # b - 22.75 and b - 62.75
LC_BACK = lift_front + PLATE_READ_T                                 # 217.5
LC_SADDLE_Y1 = 217.0            # mm [assumed design value] the hook over the plate's top edge ends here, 0.5 short of the plate's back
LC_M3 = PLATE_BOLT              # (10.0, b - 15.5): 2 x M3 x 16 (F-004) into holes tapped in the plate, one each side
LC_M3_CB = PLATE_BOLT_CB[1] - PLATE_WASHER_T             # 5.5: their heads' seat from y 196, on the washer
LC_KEY = 4.0                    # mm [assumed design value] the way in for a 3 mm key (3.5 over its corners) to the tower-side upper axle, along y down the block's side
LC_HEAD = (11.0, 2.0)           # mm [assumed design value] pocket in the seat for a wheel axle's low head: diameter, depth
M4_AF, M4_M = 7.0, 3.2          # mm M4 nut: across flats, height [verified: https://www.zoro.com/zoro-select-hex-nut-m4-070-18-8-stainless-steel-not-graded-plain-320-mm-ht-50-pk-m510800400001/i/G5337595, 2026-12-22] "7 mm", "3.2 mm"
SPACER_R = 10.0 / math.sqrt(3)  # 5.77 mm a kit eccentric's hex, 10 across flats [assumed], at its corners
wheel_y0 = MAST_Y - 10.23 / 2                                       # 223.9: the wheels' front faces, 10.23 thick [assumed: another maker's wheel, us.openbuilds.com/solid-v-wheel; VXB gives none; B-002 step 45]

# (a) What passes what
for label, value, least, note in (
        ("plate to the column (y)", MAST_Y - RAIL / 2 - LC_BACK, 1.0, "wheels on that column guide it; 1.0 [assumed], as the cart plate over its rail"),
        ("block's hook to the column, the mast cap and the top rail (y)", MAST_Y - RAIL / 2 - LC_SADDLE_Y1, GAP, ""),
        ("web to the block's lip (y)", LC_LIP[2] - BRIDGE_WEB_Y[1], GAP, ""),
        ("web to the plate (y)", lift_front - BRIDGE_WEB_Y[1], GAP, ""),
        ("web to the lower axle heads (y)", lift_front - LOW_HEAD_K - BRIDGE_WEB_Y[1], GAP, ""),
        ("shelf to the plate's edge (x)", WINDOW_HALF - KP_SIDE / 2, 1.5, "0.25 less than for a 65 mm plate; accepted, both hang on the one bridge [assumed limit]"),
        ("reach motor to the block's lip (x)", mot_x0 - LC_LIP[1], GAP, "")):
    check(f"T-0318 {label} (mm)", value, least, value >= least - 1e-9, note)
lc_low = b_low + LC_TOP - KP_SIDE                                   # -33.7
LC_FOOT_TOP = FOOT_TOP          # -35.7, item 8's name for it
check("T-0318 plate over the foot at z -35.7 (mm)", lc_low - LC_FOOT_TOP, GAP, lc_low - LC_FOOT_TOP >= GAP - 1e-9)
check("T-0318 mast still held in that foot (mm)", LC_FOOT_TOP - MAST_FOOT_Z, RAIL, LC_FOOT_TOP - MAST_FOOT_Z >= RAIL)
check("T-0318 mast's upper M5, its 10 mm washer under the foot's top (mm)", LC_FOOT_TOP - (max(M5_MAST_Z) + M5_WASHER / 2), 1.0, LC_FOOT_TOP - (max(M5_MAST_Z) + M5_WASHER / 2) >= 1.0)
check("T-0318 lower lift wheels over that foot at the lowest pick (mm)", b_low + LC_AXLE[1] - WHEEL_OD / 2 - LC_FOOT_TOP, GAP, b_low + LC_AXLE[1] - WHEEL_OD / 2 - LC_FOOT_TOP >= GAP)
check("T-0318 upper lift wheels' axles under the column's top, lift homed (mm)", mast_top - (b_high + LC_AXLE[0]), 5.0, mast_top - (b_high + LC_AXLE[0]) >= 5.0)

# (b) The fixings
check("T-0318 M3's thread in the plate to the nearest slot (mm)", min(LC_M3[0] - KP_SMALL[1][1], KP_SMALL[2][0] - LC_M3[0], LC_M3[1] - (LC_AXLE[0] + KP_SLOT[1] / 2)) - 1.5, 1.5,
      min(LC_M3[0] - KP_SMALL[1][1], KP_SMALL[2][0] - LC_M3[0], LC_M3[1] - (LC_AXLE[0] + KP_SLOT[1] / 2)) - 1.5 >= 1.5, "drilled 2.5 and tapped; every other hole used is the plate's own")
m3_tip = 196.0 + LC_M3_CB + 16.0
check("T-0318 M3 x 16's tip against the plate's back (mm past it)", m3_tip - LC_BACK, 0.2, -0.5 <= m3_tip - LC_BACK <= 0.2, "the column is 1.5 behind the plate")
check("T-0318 M4 button head under flush in the lip, print left under it (mm)", lift_front - LC_LIP[2] - M4_K, 2.0, lift_front - LC_LIP[2] - M4_K >= 2.0)
m4_tip = LC_LIP[2] + M4_K + M4_L
check("T-0318 M4 x 10: through its nut (mm)", m4_tip - (LC_BACK + M4_M), 0.5, m4_tip - (LC_BACK + M4_M) >= 0.5)
check("T-0318 M4 x 10: its tip in front of the wheel (mm)", wheel_y0 - m4_tip, 1.0, wheel_y0 - m4_tip >= 1.0, "an M4 x 12 would touch it")
nut_ecc = LC_AXLE[0] - SPACER_R - (LC_M4[1] + M4_AF / 2)
check("T-0318 M4 nut, a flat up, under the eccentric spacer's lowest corner (mm)", nut_ecc, 0.5, nut_ecc >= 0.5,
      f"so the nut goes on with a flat toward the spacer (an assembly step); corner up it still clears, by {LC_AXLE[0] - SPACER_R - (LC_M4[1] + M4_AF / math.sqrt(3)):.2f}")
check("T-0318 M4 nut beside the column (mm, x)", LC_M4[0] - M4_AF / math.sqrt(3) - RAIL / 2, 1.0, LC_M4[0] - M4_AF / math.sqrt(3) - RAIL / 2 >= 1.0)
check("T-0318 key to the M4, straight in under the block's body (mm, z)", FLANGE_Z0 - (LC_M4[1] + 1.5), 0.5, FLANGE_Z0 - (LC_M4[1] + 1.5) >= 0.5, "3 mm key")
check("T-0318 axle heads in the seat's pockets (mm of depth over the head)", LC_HEAD[1] - LOW_HEAD_K, 0.3, LC_HEAD[1] - LOW_HEAD_K >= 0.3)
check("T-0318 pockets' wall to the lip's nearer side (mm)", min(-LC_LIP[0], LC_LIP[1]) - KP_COL - LC_HEAD[0] / 2, EDGE_HEAD, min(-LC_LIP[0], LC_LIP[1]) - KP_COL - LC_HEAD[0] / 2 >= EDGE_HEAD)
check("T-0318 lip's edge under the M4 head's bore (mm, z)", LC_M4[1] - LC_M4_BORE / 2 - LC_LIP[3], 0.6, LC_M4[1] - LC_M4_BORE / 2 - LC_LIP[3] >= 0.6, "three 0.2 mm layers, as the block stands to print; it carries nothing")
check("T-0338 M4 head in its bore and groove (mm a side)", (LC_M4_BORE - M4_DK) / 2, 0.2, (LC_M4_BORE - M4_DK) / 2 >= 0.2 - 1e-9)
web_pb = math.hypot(LC_AXLE[0] - LC_HEAD[0] / 2 - (LC_M4[1] + LC_M4_BORE / 2), lift_front - LC_HEAD[1] - (LC_LIP[2] + M4_K))
check("T-0338 print between an M4's bore and the axle head's pocket over it, corner to corner (mm)", web_pb, LINE_W, web_pb >= LINE_W, "0.5 up and 0.3 back; nothing pulls there")

# (c) Loads. In service the head and beam hang (the block's top wants to leave the plate); a stall pushes the cup up (its foot does).
# THE stall for every bought plate and what bolts to it, lift side and cart side alike (T-0336): the motor at the current Klipper
# is given (read from the pin file since T-0372), its torque read as peak (x1.41 over what the maker's figure promises), the screw at the best efficiency elec
# reckons with, and the lifted weight, all pushing down. T-0318 typed 59.0 here; the configured 0.306 A does not give that
# (0.367 A does, or an efficiency of 0.48). Printed parts sized to the full current (stall_n: rib, shelf, M5 seats, nut arm) keep it as spare.
PIN_FILE = Path(__file__).resolve().parents[2] / "simulation" / "klipper" / "config" / "mcu-skr-mini-e3-v3.cfg"     # the file install.sh puts on the Pi


def pin_file_run_a(text, stepper="stepper_z", key="run_current"):
    """The run_current (A) a Klipper pin file asks for on one TMC2209, or its hold_current. Exactly one section with exactly one such
    line, or it stops: a check that found nothing must not go on with an old number (T-0372)."""
    secs = re.findall(rf"^\[tmc2209 {stepper}\][^\n]*\n(.*?)(?=^\[|\Z)", text, re.M | re.S)
    vals = [v for sec in secs for v in re.findall(rf"^{key}\s*[:=]\s*([\d.]+)\s*(?:[#;].*)?$", sec, re.M)]
    if len(secs) != 1 or len(vals) != 1:
        sys.exit(f"section check: {PIN_FILE.name} has {len(secs)} sections [tmc2209 {stepper}] and {len(vals)} {key} lines; one of each is needed")
    return float(vals[0])


LIFT_RUN_A = pin_file_run_a(PIN_FILE.read_text(encoding="utf-8"))    # A, 0.31: what the firmware asks for the lift [read from the pin file; simulation/klipper/driver_currents.py holds it to ICD-02 section 2]
STALL_EFF = 0.4                 # the lift screw's efficiency, the top of elec's 0.2 to 0.4 [assumed]
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "elec" / "scripts"))
import lift_current as LCUR  # noqa: E402
STALL_PUSH_N = LCUR.axial(LCUR.torque(LCUR.klipper_choice(LIFT_RUN_A)[0], "high"), STALL_EFF)   # 40.1, the motor's push
LC_STALL_N = STALL_PUSH_N + LCUR.MASS * LCUR.G                      # 50.9 N up at the cup [derived from assumed]
arm_f = lift_front + PLATE_READ_T / 2 - P.FRONT_ROW_Y_BIN_MM        # 167.5: front-row cup to the plate's middle
m_hang = (w_head * arm_f + beam_kg_new * g * (lift_front + PLATE_READ_T / 2 - beam_y)) * (1 + z_acc / g)
wheels_apart = LC_AXLE[0] - LC_AXLE[1]                              # 40
row_out = (KP_SIDE - KP_HOLE - KP_ECC - 2 * KP_SLOT[0]) * PLATE_READ_T ** 2 / 6      # mm3 the plate's net section at the upper axles
row_ten = (KP_SIDE - 3 * KP_HOLE) * PLATE_READ_T ** 2 / 6                            # and at the M4s' row, 10 lower


def lc_plate(moment, top, low):
    """Bending (MPa) in the plate at the upper axles and at the pull's row, for a couple pressing at `top` and pulling at `low` (z from b)."""
    pull, react = moment / (top - low), moment / wheels_apart
    return max(pull * (top - LC_AXLE[0]) / row_out, (pull * (top - low) - react * max(0.0, LC_AXLE[0] - low)) / row_ten)


stall_m = LC_STALL_N * arm_f
plate_stall = lc_plate(stall_m, LC_TOP, LC_M4[1])
check("T-0318 lift plate, 3 mm: bending at a front-row stall, lift at its set current (MPa)", plate_stall, ALU_YIELD, plate_stall <= ALU_YIELD,
      f"{LC_STALL_N:.0f} N at the cup, {stall_m / 1000:.1f} N m; holes and slots taken out; against 6063-T5's yield, as for the cart plate (the sheet says 6061-T5)")
plate_full = lc_plate(stall_n * arm_f, LC_TOP, LC_M4[1])
flat_z = FLAT_W * FLAT_T ** 2 / 6
check("T-0318 the same at the motor's full current (MPa)", plate_full, ALU_YIELD, plate_full > ALU_YIELD,
      f"does NOT hold at {stall_n:.0f} N, and the beam's flat sees {stall_n * a_front / flat_z:.0f} MPa there too. The lift's run_current stays at {LIFT_RUN_A:g} A: never over {ALU_YIELD / plate_full * stall_n:.0f} N at the cup", known=True)
plate_work = lc_plate(m_hang + TOUCH_N * arm_f, LC_TOP, LC_M4[1])
check("T-0318 lift plate: bending in service, a touch and the hanging weight added (MPa)", plate_work, ALU_YIELD / 3, plate_work <= ALU_YIELD / 3)
m4_n = stall_m / (LC_TOP - LC_M4[1]) / 2
m4_seat = m4_n / (math.pi / 4 * (M4_DK ** 2 - M4_CLEAR ** 2))
check("T-0318 M4s at that stall: head's seat in print (MPa)", m4_seat, PRINT_MPA, m4_seat <= PRINT_MPA, f"{m4_n:.0f} N each, pivot on the plate's top edge")
lip_mpa = 2 * m4_n * (FLANGE_Z0 - LC_M4[1]) / ((LC_LIP[1] - LC_LIP[0] - 2 * LC_M4_BORE) * (lift_front - LC_LIP[2]) ** 2 / 6)
check("T-0318 lip's bending under the block's body at that stall (MPa)", lip_mpa, PRINT_MPA, lip_mpa <= PRINT_MPA, "the heads' bores taken out")
m3_n = m_hang / (LC_M3[1] - LC_LIP[3]) / 2
m3_seat = m3_n / (math.pi / 4 * (M3_SHCS_DK ** 2 - M3_CLEAR ** 2))
check("T-0318 M3s with the head and beam hanging: head's seat in print (MPa)", m3_seat, PRINT_MPA / 3, m3_seat <= PRINT_MPA / 3, f"{m3_n:.1f} N each, pivot on the lip's foot")
m3_block = LC_STALL_N * arm_f / (LC_M3[1] - LC_LIP[3]) / 2 / (math.pi / 4 * (M3_SHCS_DK ** 2 - M3_CLEAR ** 2))
m3_up_n = max(0.0, STALL_PUSH_N - LCUR.MASS * g)                    # rising, the weight works against the motor, not with it
m3_up = m3_block * m3_up_n / LC_STALL_N
check("T-0318 M3s if the head is caught from above and the lift stalls going up (MPa)", m3_up, PRINT_MPA, m3_up <= PRINT_MPA, f"{m3_up_n:.0f} N down at the cup")

# (d) What the thinner plate and its wheels take from the root's stiffness, and the droop and touch scatter that follow
plate_ei_l = E_ALU * KP_SIDE * PLATE_READ_T ** 3 / 12 * 0.6         # 0.6 [assumed]: the holes and slots
k_plate = 3 * plate_ei_l / wheels_apart / 1000                      # N m/rad: a couple at one end of a span on two wheel rows
k_wheels = 2 * WHEEL_N_PER_MM * wheels_apart ** 2 / 2 / 1000        # two wheels a row
LC_K = 1 / (1 / K_ROOT + 1 / k_plate + 1 / k_wheels)
check("T-0318 root's stiffness with the plate and wheels in series (N m/rad)", LC_K, 2 * k_min, LC_K >= 2 * k_min, f"block {K_ROOT:.0f} [assumed], plate {k_plate:.0f}, wheels {k_wheels:.0f}; the overhang from the block's front, y {ROOT_Y0:.0f}, does not change")
lc_droop = beam_drop(front, front, EI_LO, LC_K)
check("T-0318 reach's droop at the front-row cup with it (mm)", lc_droop, P.LID_CLEARANCE_MM / 4, lc_droop <= P.LID_CLEARANCE_MM / 4, f"was {droop_cup:.3f}")
lc_tip = 1.0 - beam_drop(front, BEAM_TIP_Y, EI_LO, LC_K)
check("T-0318 beam tip over the pocket walls with it (mm)", lc_tip, 0.5, lc_tip >= 0.5)
lc_scatter = (a_front ** 3 / (3 * EI_LO) + a_front ** 2 / (LC_K * 1000)) * TRIP_SCATTER_N * 1000
check("T-0318 touch height scatter with it (um)", lc_scatter, TOUCH_SD * 1000 / 2, lc_scatter <= TOUCH_SD * 1000 / 2, f"was {scatter_um:.1f}")

print()
for name, value, limit, verdict, note in rows[_rows_0318:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))

# ---- T-0357: the lift nut's arm is one print with the root block (ADR-0016 Amendment 3, C8) ---------------------------
# Drawn from these NA_ names by cad/parts/beam_root.py (T-0365); cad/tests/test_reach.py compares the drawing with na_span().
# Three pieces of one print, in plan (z from b): the ARM round the nut, a NECK whose front slopes 45 degrees forward to the
# block's front face, and the ROOT, which is the block's body carried on toward the tower over the lip. Behind the plate's
# front face the arm slopes away at 45 degrees too, so that a spanner still reaches the eccentric spacer.
_rows_0357 = len(rows)
NA_X0 = LM_AXIS[0] - NUT_FL_D / 2                                   # -66.65: the tower-side end, flush with the nut's flange
NA_Y = (LM_AXIS[1] - NUT_FL_D / 2, LM_AXIS[1] + NUT_FL_D / 2)       # 206.5 to 228.5: as wide as the flange, about the screw
NA_FRONT = ((-47.0, NA_Y[0]), (-36.5, 196.0))                       # mm [assumed design value] the front's 45 degree slope, (x, y) to (x, y)
NA_BACK = ((-49.15, NA_Y[1]), (-38.15, LC_BACK))                    # mm [assumed design value] the back's, down to y 217.5
NA_EDGE_X = -33.0               # mm [assumed design value] beside the plate's edge (y 214.5 to 217.5): 0.25 short of it, so the hook and the screws place the block
NA_ROOT_Z = (FLANGE_Z0, LIFT_PLATE_TOP)                             # b - 30 to b - 10: the root's height, from the plate's edge to the body at x -20
NA_STEP_X = -43.5               # mm [assumed design value] T-0374: tower side of this the arm is ARM_Z, 10 thick, over the coupler; from here to the plate the neck keeps its 12
NA_NECK_Z = (NA_ROOT_Z[0], ARM_Z[1])                                # b - 30 to b - 18
NA_GUSSET_X = -40.75            # mm [assumed design value] a 45 degree gusset over the neck from here (b - 18) to x -32.75 (b - 10), y 196 to 214.5
NA_SCREW_DEG = 45.0             # the nut's four screws stand at 45, 135 ... degrees round the lift screw
NA_CB_D = 6.2                   # mm [assumed design value] their counterbores' diameter (NUT_CB deep, C8); no washer here, unlike PLATE_BOLT_CB
M4_PRELOAD, M3_PRELOAD = 150.0, 100.0   # N [assumed design values] each screw of C7 item 8: about 0.12 and 0.06 N m at a nut factor of 0.2
MU_PRINT = 0.2                  # print on aluminium [assumed]


def na_span(x):
    """(front y, back y) of arm and neck at x, tower side of the plate's edge."""
    (fx0, fy0), (fx1, fy1) = NA_FRONT
    (bx0, by0), (bx1, by1) = NA_BACK
    return (fy0 + (fy1 - fy0) * min(1.0, max(0.0, (x - fx0) / (fx1 - fx0))), by0 + (by1 - by0) * min(1.0, max(0.0, (x - bx0) / (bx1 - bx0))))


# (a) The nut's screws in the arm. With the front at y 210 (T-0318) the front pair's counterbores break out of it.
_off = NUT_PCD / 2 * math.sin(math.radians(NA_SCREW_DEG))           # 5.66
na_screws = [(LM_AXIS[0] + sx * _off, LM_AXIS[1] + sy * _off) for sx in (-1, 1) for sy in (-1, 1)]
check("T-0357 nut screws: print in front of the front heads with the arm's front at y 210, as the envelope had it (mm)", LM_AXIS[1] - _off - NA_CB_D / 2 - LC_LIP[2], EDGE_HEAD,
      LM_AXIS[1] - _off - NA_CB_D / 2 - LC_LIP[2] < EDGE_HEAD, "does NOT fit: they break out of it, and at 0 and 90 degrees more so. Reason for the front at y 206.5", down=True)
_back_cut = min(((NA_BACK[1][0] + NA_BACK[1][1]) - (x + y)) / math.sqrt(2) for x, y in na_screws)      # to the 45 degree back edge
na_wall = min(LM_AXIS[1] - _off - NA_Y[0], LM_AXIS[0] - _off - NA_X0, _back_cut) - NA_CB_D / 2
check("T-0357 nut screws: least print round a head's counterbore (mm)", na_wall, EDGE_HEAD, na_wall >= EDGE_HEAD)
na_float = min(M3_CLEAR - 3.0, NUT_HOLE - NUT_BODY_D) / 2
check("T-0357 nut: free to find its centre on the screw before its four screws are tight (mm each way)", na_float, 0.2, na_float >= 0.2 - 1e-9,
      "the arm's own print error; the screw's free top end gives way to more. Screws go home with the nut run onto the screw")

# (b) What the arm passes. Everything of it is above b - 30, so the web and rib pass under it, not in front of it.
for label, value, least, note in (
        ("arm, neck and root over the bridge's web and rib, cup on a bare pocket floor (z)", b_empty + NA_NECK_Z[0] - WEB_TOP, GAP, "so their y does not matter, and the front may come forward to the block's"),
        ("neck and root to the bins' backs (y)", NA_FRONT[1][1] - 194.0, GAP, "as the block's body"),
        ("root's top under the top rail's tower socket, lift homed (z)", SOCKET_Z0 - (b_high + NA_ROOT_Z[1]), GAP, "were it to reach so far back; the socket's gusset is 40 mm further out"),
        ("arm's back edge to the lift wheel's rim (x)", (-KP_COL - WHEEL_OD / 2) - NA_BACK[1][0], GAP, "the envelope's 0.95 is less than an eccentric moves"),
        ("arm's inner face to the plate's edge (x)", -KP_SIDE / 2 - NA_EDGE_X, 0.2, "fixed to each other: a gap for the plate's own size, 65.0 to 65.5"),
        ("neck to the lift motor's shelf, highest screw head on it (z)", b_empty + NA_NECK_Z[0] - (LM_FACE_Z + SHELF_T + 3.5), GAP, "")):
    check(f"T-0357 {label} (mm)", value, least, value >= least - 1e-9, note)

# (c) The arm's sections. The nut pushes it up or down, the same either way, with what the motor gives: STALL_PUSH_N at the
# set current, stall_n at the full one. Bending about y, and twist, because the nut stands behind the section's middle.
def na_section(x, n):
    """(bending, bending with twist) in MPa at x for a push n at the nut."""
    if x > -KP_SIDE / 2 - 1e-9:                                     # in front of the plate: the root, y 196 to 214.5
        y0, y1, z0, z1 = 196.0, LIFT_PLATE_Y0, *NA_ROOT_Z
        d = 0.05
        ys, zs = [y0 + d * (i + 0.5) for i in range(round((y1 - y0) / d))], [z0 + d * (i + 0.5) for i in range(round((z1 - z0) / d))]
        def there(y, z):
            if x < -KP_COL - LC_HEAD[0] / 2:
                return True
            if abs(x + KP_COL) < LC_M4_BORE / 2 and z < LC_M4[1] + LC_M4_BORE / 2:
                return False                                        # the M4's groove along its underside
            r2 = (x + KP_COL) ** 2 + (z - LC_AXLE[0]) ** 2
            return r2 > (LC_KEY / 2) ** 2 and not (y > y1 - LC_HEAD[1] and r2 < (LC_HEAD[0] / 2) ** 2)      # key way, axle head's pocket
        wid = [(z, d * sum(there(y, z) for y in ys)) for z in zs]
        a = sum(w for _, w in wid) * d
        zc = sum(z * w for z, w in wid) * d / a
        i_y = sum((z - zc) ** 2 * w for z, w in wid) * d
        z_b, w, h = i_y / max(z1 - zc, zc - z0), y1 - y0, z1 - z0
    else:                                                           # arm 10 tall, neck 12, the gusset not counted
        y0, y1 = na_span(x)
        w, h = y1 - y0, ARM_Z[1] - (ARM_Z if x <= NA_STEP_X else NA_NECK_Z)[0]
        z_b = w * h ** 2 / 6
        if abs(x - na_screws[-1][0]) < NA_CB_D / 2:                 # the line through the two inner screws: their holes and counterbores out
            z_b = (w - 2 * NA_CB_D) * h ** 2 / 6
    long_, short = max(w, h), min(w, h)
    bend = n * (x - LM_AXIS[0]) / z_b
    twist = n * abs(LM_AXIS[1] - (y0 + y1) / 2) * (3 + 1.8 * short / long_) / (long_ * short ** 2)
    return bend, math.sqrt(bend ** 2 + 3 * twist ** 2)


NA_CUTS = [na_screws[-1][0], -47.0, NA_STEP_X, -41.0, NA_BACK[1][0], -36.5, -KP_SIDE / 2 - 0.01, -KP_SIDE / 2, -25.0, -20.0]
for who, n in (("at the set current", STALL_PUSH_N), ("at the motor's full current", stall_n)):
    x_w = max(NA_CUTS, key=lambda x: na_section(x, n)[1])
    na_b, na_v = na_section(x_w, n)
    check(f"T-0357 arm, neck and root at a lift stall {who}, either way: worst section (MPa)", na_v, PRINT_MPA, na_v <= PRINT_MPA,
          f"{n:.0f} N at the nut; at x {x_w:.1f}, bending {na_b:.1f} with the twist added; in the root at x -20 {na_section(-20.0, n)[1]:.1f}")
NA_LAYER = 0.5                  # share of PRINT_MPA allowed across the layers [assumed]: printed on its cap side the arm is pulled across them
na_b = max(na_section(x, STALL_PUSH_N)[0] for x in NA_CUTS)
check("T-0357 the same at the set current, across the layers (printed on the cap side) (MPa)", na_b, NA_LAYER * PRINT_MPA, na_b <= NA_LAYER * PRINT_MPA)
check("T-0357 the lip's pull at the set current, across the layers (printed standing, as before T-0365) (MPa)", lip_mpa, NA_LAYER * PRINT_MPA, lip_mpa > NA_LAYER * PRINT_MPA,
      "does NOT hold by the same measure. Reason to print the block on its cap side, where the lip bends along its layers", down=True)

# (d) The fixing: C7 item 8's four screws and the hook, no new one. The nut pushes 55.65 mm to the side of the cup, so the block
# wants to turn on the plate, in its plane. Friction under the screws holds it; the hook on the plate's top edge is its pivot.
NA_BOLTS = [(sx * LC_M4[0], LC_M4[1], M4_PRELOAD) for sx in (-1, 1)] + [(sx * LC_M3[0], LC_M3[1], M3_PRELOAD) for sx in (-1, 1)]
for who, pre, dk, hole in (("M4", M4_PRELOAD, M4_DK, M4_CLEAR), ("M3", M3_PRELOAD, M3_SHCS_DK, M3_CLEAR)):
    seat = pre / (math.pi / 4 * (dk ** 2 - hole ** 2))
    check(f"T-0357 {who}s' preload, {pre:.0f} N: head's seat in print (MPa)", seat, PRINT_MPA, seat <= PRINT_MPA, "it creeps; the working row below keeps over 1 with half of it gone")


def na_grip(pivot, pull_m4=0.0, pull_m3=0.0):
    """Friction's moment (N mm) about `pivot` (x, z). A couple that pulls on one pair presses as hard where it pivots: the plate's
    top edge for the M4s, the lip's foot for the M3s. Under a pulled screw the plate keeps what the preload has over the pull."""
    r = lambda x, z: math.hypot(x - pivot[0], z - pivot[1])
    out = sum(max(0.0, p - (pull_m4 if z == LC_M4[1] else pull_m3)) * r(x, z) for x, z, p in NA_BOLTS)
    edge = lambda z: sum(r(-20.0 + 48.0 * (i + 0.5) / 48, z) for i in range(48)) / 48          # spread over the block's width, x -20 to 28
    return MU_PRINT * (out + 2 * pull_m4 * edge(LC_TOP) + 2 * pull_m3 * edge(LC_LIP[3]))


_w = sum(p for _, _, p in NA_BOLTS)
na_mid = tuple(sum(b[k] * b[2] for b in NA_BOLTS) / _w for k in (0, 1))
na_work = (LCUR.MASS * g * (1 + z_acc / g) + TOUCH_N) * abs(LM_AXIS[0]) + R11_KG * g * (1 + z_acc / g) * mot_xc
check("T-0357 turning on the plate, in service: friction over the moment, the hook not counted (x)", na_grip(na_mid) / na_work, 2.0, na_grip(na_mid) / na_work >= 2.0,
      f"{na_work / 1000:.2f} N m, all {LCUR.MASS} kg taken as hung from the nut and the reach motor {mot_xc:.0f} mm to the cap side")
na_stall_m = STALL_PUSH_N * abs(LM_AXIS[0])                         # a pure couple: the nut's push, and the same at the cup and in the weight at x 0
na_hold = {}
for way, piv in (("cup pushed up", (-20.0, LC_TOP)), ("head caught from above", (20.0, LC_TOP))):
    for row, y_cup in (("front", P.FRONT_ROW_Y_BIN_MM), ("rear", P.REAR_ROW_Y_BIN_MM)):
        lev = lift_front + PLATE_READ_T / 2 - y_cup
        na_hold[f"{way}, {row} row"] = (na_grip(piv, pull_m4=LC_STALL_N * lev / (LC_TOP - LC_M4[1]) / 2) if way == "cup pushed up"
                                        else na_grip(piv, pull_m3=m3_up_n * lev / (LC_M3[1] - LC_LIP[3]) / 2)) / na_stall_m
_k = min(na_hold, key=na_hold.get)
check("T-0357 the same at a stall at the set current, turning about the hook's end (x)", na_hold[_k], 1.0, na_hold[_k] >= 1.0, f"{na_stall_m / 1000:.1f} N m; worst: {_k}")
# at the full current it lets go, and the M3s' shanks, threaded into the plate, take it in the block's holes
na_r = sorted(math.hypot(sx * LC_M3[0] + 20.0, LC_M3[1] - LC_TOP) for sx in (-1, 1))
na_shank = stall_n * abs(LM_AXIS[0]) * na_r[1] / sum(r * r for r in na_r)
na_shank_mpa = na_shank / (3.0 * (LIFT_PLATE_Y0 - 196.0 - PLATE_BOLT_CB[1]))
check("T-0357 at the motor's full current: friction over the moment (x)", na_hold[_k] * na_stall_m / (stall_n * abs(LM_AXIS[0])), 1.0,
      na_hold[_k] * na_stall_m / (stall_n * abs(LM_AXIS[0])) < 1.0, "it lets go; the lift plate bends there too (C7 item 8). The next row is what stops it", known=True)
check("T-0357 the same: the farther M3's shank in the block's hole, friction not counted (MPa)", na_shank_mpa, PRINT_MPA, na_shank_mpa <= PRINT_MPA, f"{na_shank:.0f} N")
na_shift = (M3_CLEAR - 3.0) / 2 / na_r[1] * math.hypot(20.0, 40.0 + LC_TOP)
check("T-0357 the same: how far the cup shifts before that shank bears (mm)", na_shift, 0.75, na_shift <= 0.75, "within the placing budget (ADR-0003); calibrate again after such a jam")

# (e) Order and reach. The block with its arm goes on the plate as in item 8; the nut and its four screws from below, on the bench.
NA_BLOCK = {**R_BLOCK,
            "nut arm": (NA_X0, NA_BACK[1][0], *NA_Y, *ARM_Z),
            "nut arm, neck": (NA_STEP_X, NA_EDGE_X, 196.0, LC_BACK, *NA_NECK_Z),
            "nut arm, root, tower side of the groove": (NA_GUSSET_X, -LC_M4[0] - LC_M4_BORE / 2, 196.0, LIFT_PLATE_Y0, *NA_ROOT_Z),
            "nut arm, root over the groove": (-LC_M4[0] - LC_M4_BORE / 2, -20.0, 196.0, LIFT_PLATE_Y0, _groove_top, NA_ROOT_Z[1])}
S_NUT = [(f"nut screw {i}", (x, y, ARM_Z[0]), "-z", M3_SHCS_DK) for i, (x, y) in enumerate(na_screws)]
bad = covered([{"parts": NA_BLOCK, "screws": S_PLATE + S_NUT}, {"parts": R_MOUNT, "screws": S_FLANGE}, {"parts": R_MOTOR, "screws": S_FACE}, {"parts": R_PULLEY}])
check("T-0357 assembly, reach: screws the block with its arm covers, in item 8's order", len(bad), 0, not bad, "; ".join(f"{a} by {b}" for a, b in bad))
check("T-0357 nut's screws on the machine: room under their heads for a key, lift at the top (mm)", b_high + ARM_Z[0] - COUPLER_TOP, KEY_WAY, b_high + ARM_Z[0] - COUPLER_TOP >= KEY_WAY,
      "so they are run home after the lift screw is in the nut, and come out again with the block on its plate")
check("T-0357 changing the nut: the lift screw drawn up through the arm's hole with the nut on it (mm a side)", (NUT_HOLE - 8.0) / 2, 1.0, (NUT_HOLE - 8.0) / 2 >= 1.0,
      "coupler loosened, four screws out, the rail piece over it lifted off")
# the eccentric spacer on the tower side, between plate and wheel: a 10 mm open spanner in that gap, its handle toward the tower
SPAN_HALF = 6.0                 # mm [assumed] half the width of its handle
JAW = 4.0                       # mm [assumed] a thin 10 mm spanner's jaw beside the hex
_d, _up = -KP_COL - NA_BACK[1][0], ARM_Z[1] - LC_AXLE[0]            # 18.3 mm out, and the arm's top 4.75 over the axle
swing0 = next(a for a in range(0, 90) if _d * math.tan(math.radians(a)) - SPAN_HALF / math.cos(math.radians(a)) >= _up)
check("T-0357 eccentric spacer: a spanner's swing between the arm's top and upright (degrees)", 90 - swing0, 30, 90 - swing0 >= 30, f"from {swing0} degrees over level; an open spanner turned over needs 30 a bite")
check("T-0357 eccentric spacer: room for that jaw over the M4's nut under it (mm)", (LC_AXLE[0] - 5.0) - (LC_M4[1] + M4_AF / 2), JAW,
      (LC_AXLE[0] - 5.0) - (LC_M4[1] + M4_AF / 2) < JAW, "does NOT fit (C7 item 8's own places, not the arm's): so the eccentrics are set before the tower-side M4 goes in", down=True)
_dn = LC_M4[1] - NA_NECK_Z[0]                                       # -2.75: the M4's nut under the arm's underside
swing1 = next(a for a in range(0, 90) if _d * math.tan(math.radians(a)) - 5.0 / math.cos(math.radians(a)) >= _dn)
check("T-0357 tower-side M4's nut with the carriage on the column: a 7 mm spanner's swing under the arm (degrees)", 90 - swing1, 30, 90 - swing1 >= 30,
      f"handle 10 wide [assumed], from {swing1} degrees under level; its head goes in from the front, along the groove")

# (f) The other way: the arm as its own print, on the plate's free holes under the lip, (-19.85, b - 42.75) and (-19.85, b - 52.75)
own_w = KP_SIDE / 2 + LC_LIP[0] - 0.25                              # 5.5: it can only rise beside the lip, x -32.75 to -27.25, 4.5 deep
own_mpa = STALL_PUSH_N * (abs(LM_AXIS[0]) - KP_SIDE / 2 + own_w / 2) / ((LIFT_PLATE_Y0 - LC_LIP[2]) * own_w ** 2 / 6)
check("T-0357 an arm of its own on the plate's free holes: bending where it rises beside the lip, set current (MPa)", own_mpa, PRINT_MPA, own_mpa > PRINT_MPA,
      f"does NOT hold: {own_w:.1f} x {LIFT_PLATE_Y0 - LC_LIP[2]:.1f} mm between lip and plate's edge, web in front, shelf beside. Reason for one print", down=True)
check("T-0357 the same with the lip cut away on the tower side for it: the one M4 left to the block, head's seat (MPa)", 2 * m4_seat, PRINT_MPA, 2 * m4_seat > PRINT_MPA, "does NOT hold", down=True)

print()
for name, value, limit, verdict, note in rows[_rows_0357:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))

# ---- T-0336: the cart bridge's grip between wheels at x +-20 (ADR-0016 Amendment 3, C7 item 9) -----------------------------
# The GR_ names stand in block T-0246 (e). Drawn by T-0319.
_rows_0336 = len(rows)
GR_PRELOAD = 200.0              # N [assumed design value] about 0.2 N m on the screw: a 3 mm key's long arm held near the bend
GR_MU = 0.2                     # [assumed] print on anodized aluminium

# (a) Where it goes
spacer_r = 10.0 / math.sqrt(3)                                      # a hex spacer's corner, 10 across flats [assumed]; a round one is smaller
gr_tip = KIT_PLATE_Z[1] - M5B_L                                     # -26.5
for label, value, least, note in (
        ("stem beside the rear track wheels (x)", KP_ROW - WHEEL_OD / 2 - GR_X, GAP, f"wheels at x +-{KP_ROW:.0f}"),
        ("stem behind the track rail (y)", GR_Y0 - (TRACK_Y + RAIL / 2), GAP, ""),
        ("stem over the rail's saddles (z)", GR_Z0 - (-11.0 - RAIL), GAP, "the whole track"),
        ("haunch over the rack's curb (z)", LC_FOOT_TOP - CURB_TOP, GAP, ""),
        ("haunch behind the saddles (y)", GR_HAUNCH_Y0 - SADDLE_Y1, GAP, ""),
        ("haunch over the upper mast M5's washer (z)", LC_FOOT_TOP - (max(M5_MAST_Z) + M5_WASHER / 2), 1.0, "the key comes in along y under it"),
        ("pads behind the rear wheels' spacers (y)", GR_EDGE - (GR_SCREW[1] + spacer_r), GAP, "and the pads are over the wheels, which end 6.4 lower"),
        ("pads on the straight of the plate's edge (x)", KP_SIDE / 2 - 3.0 - GR_PADS[1], 0.5, "its corners are R3 on the sheet"),
        ("ledge over the plate's edge (y)", GR_EDGE - LEDGE_Y0, 1.5, "1.5 on a plate 65.0 wide"),
        ("screw's head under the bins (z)", -KIT_PLATE_Z[1] - M5B_K, GAP, "an ISO 4762 head (5.0) would leave 1.5"),
        ("screw's head to the ledge (y)", LEDGE_Y0 - (GR_SCREW[1] + M5B_DK / 2), GAP, ""),
        ("screw's head to the plate's next holes, x +-10 (x)", 10.0 - KP_HOLE / 2 - M5B_DK / 2, GAP, "no other hole or slot is nearer; nothing is drilled"),
        ("screw's head on the plate round its 5.1 hole (a side)", (M5B_DK - KP_HOLE) / 2, 1.5, ""),
        ("screw through its nut", GR_NUT_TOP - M5_M - gr_tip, 1.0, ""),
        ("screw's tip inside the stem (z)", gr_tip - GR_Z0, 1.0, ""),
        ("print beside the nut's pocket (a side)", GR_X - M5_AF / 2 - 0.1, 1.5, "flats toward the wheels"),
        ("print behind the plate's edge, pads and slot (y)", BRIDGE_WEB_Y[1] - GR_EDGE, 6.0, "")):
    check(f"T-0336 {label} (mm)", value, least, value >= least - 1e-9, note)

# the order the grip and both mast M5 go in: block T-0286's row, whose parts and screws are these since T-0319

# (b) A lift stall: the couple between the ledge and the stem's front edge, the follower taking its share; the screw takes none


def gr_couple(force, row_y, share):
    f = share * force * (TRACK_Y - row_y) / GUIDE_H
    return (force * (GR_EDGE - row_y) - f * (sum(ROLLER_Z) / 2 - sum(KIT_PLATE_Z) / 2)) / gr_arm


GR_CASES = {"rear row, no follower": (P.REAR_ROW_Y_BIN_MM, 0.0), "rear row": (P.REAR_ROW_Y_BIN_MM, foll_share),
            "front row": (P.FRONT_ROW_Y_BIN_MM, foll_share), "front row, all on the follower": (P.FRONT_ROW_Y_BIN_MM, 1.0)}
gr_name = max(GR_CASES, key=lambda k: gr_couple(LC_STALL_N, *GR_CASES[k]))
gr_n = gr_couple(LC_STALL_N, *GR_CASES[gr_name])
full = stall_n / LC_STALL_N                                         # what the motor's full current would make of each figure
seat_y = 3.0                                                        # mm of the stem's front that bears [assumed], as T-0246
seat_mm2 = 2 * GR_X * seat_y - 1.2                                  # less the edge of the plate's hole at (0, 175)
lap_ledge = 2 * BRIDGE_X[1] * (GR_EDGE - LEDGE_Y0)
z_sec = lambda b, h: b * h ** 2 / 6  # noqa: E731
pocket_z = (z_sec(2 * GR_X, KIT_PLATE_Z[0] - GR_Z0)                  # the stem at its screw: hole and nut pocket taken out about its middle
            - 2 / (KIT_PLATE_Z[0] - GR_Z0) * sum(w * (h ** 3 / 12 + h * (c - (KIT_PLATE_Z[0] + GR_Z0) / 2) ** 2) for w, h, c in (
                (GR_HOLE, KIT_PLATE_Z[0] - GR_NUT_TOP, (KIT_PLATE_Z[0] + GR_NUT_TOP) / 2),
                (M5_AF + 0.2, GR_NUT_TOP - GR_Z0, (GR_NUT_TOP + GR_Z0) / 2))))
lever = lambda y: y - GR_Y0 - seat_y / 2  # noqa: E731
gr_mpa = {
    "stem's front on the plate's underside": (gr_n / seat_mm2, "over its first 3 mm [assumed]"),
    "ledge on the plate's top": (gr_n / lap_ledge, ""),
    "stem bending at its screw, hole and nut's pocket out": (gr_n * lever(GR_SCREW[1]) / pocket_z, ""),
    "stem bending where the haunch starts": (gr_n * lever(GR_HAUNCH_Y0 + M5_AF / 2) / z_sec(2 * GR_X, KIT_PLATE_Z[0] - GR_Z0), "taken 4 mm behind it"),
    "stem and haunch bending at the web": (gr_n * lever(BRIDGE_WEB_Y[0]) / z_sec(2 * GR_X, KIT_PLATE_Z[0] - LC_FOOT_TOP), "a stem 12 wide that stopped at z -20 would see "
                                           f"{gr_n * lever(BRIDGE_WEB_Y[0]) / z_sec(2 * GR_X, KIT_PLATE_Z[0] + 20.0):.0f}: reason for the haunch"),
    "web and haunch bending over the foot": (gr_n * gr_arm / z_sec(2 * GR_X, BRIDGE_WEB_Y[1] - GR_HAUNCH_Y0), "the haunch's own 12 mm of width only"),
}
for label, (mpa, note) in gr_mpa.items():
    check(f"T-0336 at a lift stall: {label} (MPa)", mpa, PRINT_MPA, mpa <= PRINT_MPA,
          f"{'case: ' + gr_name + f', {LC_STALL_N:.1f} N at the cup, a couple of {gr_n:.0f} N; ' if label.startswith('stem' + chr(39)) else ''}{mpa * full:.1f} at the full current{'; ' + note if note else ''}")
gr_bare = gr_couple(LC_STALL_N, P.FRONT_ROW_Y_BIN_MM, 0.0)
check("T-0336 the stem's front at a front-row stall WITHOUT the follower (MPa)", gr_bare / seat_mm2, PRINT_MPA, gr_bare / seat_mm2 > PRINT_MPA,
      f"does NOT hold, though only just: {gr_bare:.0f} N. C7 item 4's rule stays: no head over the front row until the mast cap is in the top rail", known=True)

# (c) The cart plate's net section across the rear column. Eccentrics in FRONT: five holes of 5.1 there, none of 7.2
gr_plate = gr_n * gr_arm / gr_net
check("T-0336 cart plate at a lift stall, eccentrics in front, the rear column's five 5.1 holes out (MPa)", gr_plate, ALU_YIELD, gr_plate <= ALU_YIELD,
      f"the whole couple on {KP_SIDE - 5 * KP_HOLE:.0f} mm; {gr_plate * full:.0f} at the full current")
gr_plate_bad = gr_n * gr_arm / z_sec(KP_SIDE - 3 * KP_ECC - 2 * KP_HOLE, PLATE_READ_T)
check("T-0336 the same with the eccentrics put at the rear by mistake (MPa)", gr_plate_bad, ALU_YIELD, gr_plate_bad <= ALU_YIELD, "it still holds; the side is fixed so they can be reached and turned with the bridge on")

# (d) The screw: the follower's pull, and what turns the bridge on the plate (about z)
gr_cap = nut_bearing_n(M5_AF, GR_HOLE)
gr_pull = foll_hi * (sum(ROLLER_Z) / 2 - KIT_PLATE_Z[1]) / (GR_EDGE - GR_SCREW[1])
check("T-0336 screw: its nut's seat over the follower's working pull (x)", gr_cap / gr_pull, 3.0, gr_cap / gr_pull >= 3.0, f"{gr_pull:.0f} N on the one screw against {gr_cap:.0f}")
check("T-0336 screw: preload over that pull, so the joint never opens in service (x)", GR_PRELOAD / gr_pull, 2.0, GR_PRELOAD / gr_pull >= 2.0)
check("T-0336 screw: its nut's seat at that preload (MPa)", GR_PRELOAD / gr_cap * PRINT_MPA, PRINT_MPA, GR_PRELOAD <= gr_cap, "a creep loss of half still leaves the row above over 1")
pad_x = sum(GR_PADS) / 2                                            # 24.5
yaw_work = need_x * (PITCH_LINE_Y - TRACK_Y) + sep_n * TM_XC        # N mm the drive's turning moment on the cart in service
yaw_grip = GR_MU * GR_PRELOAD * pad_x
check("T-0336 turning on the plate: friction under the screw over the drive's working moment (x)", yaw_grip / yaw_work, 2.0, yaw_grip / yaw_work >= 2.0,
      f"{yaw_work / 1000:.2f} N m, about the pad that bears, {pad_x} mm off; so it stays as squared")
yaw_jam = tm_stall * ((PITCH_LINE_Y - TRACK_Y) + math.tan(math.radians(PRESSURE_DEG)) * TM_XC)
jam_n = yaw_jam / pad_x
gr_l = KIT_PLATE_Z[0] - GR_NUT_TOP                                  # 11.5 mm of screw in print
jam_mpa = jam_n * (4 * gr_l + 6 * PLATE_READ_T / 2) / (5.0 * gr_l ** 2)
check("T-0336 cart jammed on its rail, track motor stalled: the screw's shank in the print (MPa)", jam_mpa, PRINT_MPA, jam_mpa <= PRINT_MPA,
      f"{yaw_jam / 1000:.1f} N m, {jam_n:.0f} N, friction not counted; edge pressure of a pin")
jam_pad = jam_n / ((GR_PADS[1] - GR_PADS[0]) * PLATE_READ_T)
check("T-0336 the same: the pad on the plate's edge (MPa)", jam_pad, PRINT_MPA, jam_pad <= PRINT_MPA)
jam_slip = (GR_HOLE - 5.0 + KP_HOLE - 5.0) / 2 / pad_x * (GR_SCREW[1] - P.FRONT_ROW_Y_BIN_MM)
check("T-0336 the same: sideways shift at the front row once the friction has let go, at most (mm)", jam_slip, 0.75, jam_slip > 0.75,
      "does NOT stay inside the placing budget: after a jam that stalled the track motor, square the bridge (both pads on the edge) and calibrate again", known=True)
gr_tm = tm_stall * (sum(KIT_PLATE_Z) / 2 - (TM_TIP_Z + 1 + PIN_FACE / 2)) / (BRIDGE_X[1] + GR_X)
check("T-0336 at a track motor stall: stem's edge on the plate (MPa)", gr_tm / (3.0 * (GR_EDGE - GR_Y0)), PRINT_MPA, gr_tm / (3.0 * (GR_EDGE - GR_Y0)) <= PRINT_MPA,
      f"a {gr_tm:.0f} N couple about y, ledge's far end to the stem's edge")

# (e) WHEEL_X's other rows, with the axles at +-20.0: blocks 0027 and T-0180 read it since T-0319.
print()
for name, value, limit, verdict, note in rows[_rows_0336:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
print(f"T-0336 the stall: {LC_STALL_N:.1f} N up at the cup = {STALL_PUSH_N:.1f} of motor + {LCUR.MASS * LCUR.G:.1f} of weight, at {LCUR.klipper_choice(LIFT_RUN_A)[0]:.3f} A and a screw efficiency of {STALL_EFF}. "
      f"The lift plate yields first, at {ALU_YIELD / plate_full * stall_n:.0f} N: a screw efficiency of {(ALU_YIELD / plate_full * stall_n - LCUR.MASS * LCUR.G) / STALL_PUSH_N * STALL_EFF:.2f} on the peak torque, "
      f"{(ALU_YIELD / plate_full * stall_n - LCUR.MASS * LCUR.G) / STALL_PUSH_N * STALL_EFF * math.sqrt(2):.2f} on the maker's holding torque")

# ---- T-0330: the wall-end switch as set on the bench, the relieved leaf as drawn, a switch at the sheet's lowest OP -------
_rows_0330 = len(rows)
shell_30 = cad_part("bin_shell.py")[1]
leaf_u0, _, leaf_y0, leaf_y1, _, leaf_z1 = shell_30["STRIKER"]
rel_y, rel_z = shell_30["LEAF_RELIEF"]
set_d = shell_30["STOP_U"] - leaf_u0                              # 9.0: the leaf's face to the stop face, as drawn
set_s = set_d - WE_RD_STOP_PAST                             # 6.5: the lever at its click behind the mount's far edge
check("T-0330 bench setting: the lever behind the mount's far edge at the click, as drawn (mm)", set_s, TM_X1 - WE_RD_TRIP_X, abs(set_s - (TM_X1 - WE_RD_TRIP_X)) < 1e-9,
      f"leaf to stop face {set_d:.1f} on the cap base, less {WE_RD_STOP_PAST}")
check("T-0330 bench setting: the trip late by at most (mm)", SET_LATE, SET_TOL, SET_LATE <= SET_TOL + 1e-9,
      f"readings {SET_READ:.2f}, square {SET_SQUARE:.2f}, accepted when read again {SET_ACCEPT:.2f}; the search's room and the count's window use {SET_TOL}")
set_early_max = (we_rd["f_max"] / 1.2 - SW_OF_MAX) / we_rd["k_hi"] + SW_OT - WE_RD_STOP_PAST
check("T-0330 bench setting: the trip early by at most, stiffest leaf (mm)", we_rd["early"], set_early_max, we_rd["early"] <= set_early_max,
      f"the same, plus {SET_OVERRUN} past the click and {SET_TOUCH_N / we_rd['k_hi']:.2f} the rod bends the leaf (softest leaf {SET_TOUCH_N / we_rd['k_lo']:.2f}). The limit is the lever's 1.2 "
      f"on yield; it yields at {(we_rd['f_max'] - SW_OF_MAX) / we_rd['k_hi'] + SW_OT - WE_RD_STOP_PAST:.2f}. A rod pushed with over {(set_early_max - we_rd['early'] + SET_TOUCH_N / we_rd['k_hi']) * we_rd['k_hi'] * 102:.1f} g breaks it")
check("T-0330 bench setting without reading the leaf: its 0.3 mm of print alone (mm)", LEAF_SEAT_TOL + SET_LATE, set_early_max, LEAF_SEAT_TOL + SET_LATE > set_early_max,
      "does NOT hold: reason the cap base is measured and 6.5 is not simply used", down=True)
check("T-0330 leaf's relief: its shoulder over the lever's tip A (mm)", rel_z - rd_we_tip_z, 0.5, rel_z - rd_we_tip_z >= 0.5, "all of it above the push: the leaf's stiffness and stress stand")
_row = next((ln for ln in _icd.splitlines() if ln.startswith("| Striker: a leaf |")), "")
rel_said = re.search(r"over Z_bin −([0-9.]+) it starts at Y_bin ([0-9.]+)", _row)
icd_rel = (float(rel_said.group(2)), -float(rel_said.group(1))) if rel_said else (99.0, 99.0)
rel_off = max(abs(icd_rel[0] - rel_y), abs(icd_rel[1] - rel_z))
check("T-0330 leaf's relief: ICD-01 section 6's figures off the drawn ones (mm)", rel_off, 0.0, rel_off < 1e-6, f"drawn y {rel_y} over z {rel_z}; read from the row 'Striker: a leaf'; over 50 means the sentence is no longer found")
# A switch at the lowest OP is set nearer the cap by 1.5, so its case comes nearer the leaf, which overlaps it from the case's low
# end up to the leaf's top. An unbent leaf meets the case when A is level with the case's lever face.
op_lo = SW_OP - SW_OP_TOL
lo_case = op_lo - SW_TOP                                    # 0.30 past the trip
check("T-0330 lowest-OP switch: the leaf meets its case, past the trip (mm)", lo_case, SW_OT, 0.0 < lo_case < SW_OT,
      f"after the trip, {SW_OT - lo_case:.2f} before the lever's overtravel is used: the lever is pushed less than any other, the leaf bends that much more")
lo_f = SW_OF_MAX + we_rd["k_hi"] * (WE_RD_STOP_PAST + we_rd["early"] - lo_case)
lo_mpa = 6 * lo_f * we_rd["length"] / (WE_RD_LEAF_B * WE_RD_LEAF_T ** 2)
check("T-0330 lowest-OP switch: the leaf's stress at the hard stop (MPa)", lo_mpa, LAYER_MPA / 1.5, lo_mpa <= LAYER_MPA / 1.5, f"{lo_f:.2f} N, all taken as if at A")
lo_more = SW_OT - lo_case
lo_free = we_rd_wall_a - we_rd_free_more - lo_more * (1 + 1.5 * (WE_RD_FREE_L - we_rd["length"]) / we_rd["length"])
check("T-0330 lowest-OP switch: the leaf's free end short of the cap's wall (mm)", lo_free, GAP, lo_free >= GAP)

print()
for name, value, limit, verdict, note in rows[_rows_0330:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))

# ---- T-0374: the lift coupler over the motor's ring, and the shaft and screw that meet in it (ADR-0016 Amendment 3, C8) ----
# The coupler hangs a card's thickness over the ring (COUPLER_TOP, block T-0290). It is a cut spring with two set screws an
# end: the seller calls it "a little springy in the X Y & Z linear axis", so the lift's push must not go through it. The lift
# screw stands on the motor's shaft inside it. z absolute.
_rows_0374 = len(rows)
CPL_BOT = COUPLER_TOP - CPL_L                                       # -13.7
CPL_MID = CPL_BOT + CPL_L / 2                                       # -1.2: where the 5 mm bore meets the 8 mm one [assumed: the middle, as cad draws it; no page says]
CPL_D = _bought("coupler_5x8.py", "D")                              # 18 [verified there]
LM_SHAFT_L, LM_SHAFT_TOL = _bought("nema17.py", "SHAFT_L"), 1.0     # 24 +-1 from the face [verified there]
LM_FLAT_L = _bought("nema17.py", "FLAT_L")                          # 15 from the shaft's end [verified there]
SHAFT_CUT = 15.5                # mm [assumed design value] the lift motor's shaft, cut to this from the motor's face
SCREW_CUT = lift[P.BLOCKS_HIGH]["screw"]                            # 175 [assumed design value]: the lift screw, cut to this from 200
SCREW_OLD = 182.0               # mm what it was cut to before T-0374
CUT_TOL = 0.5                   # mm [assumed] a hacksaw cut filed square and measured with calipers
FLAT_TO_RING = 1.0              # mm [assumed design value] the lift motor's flat filed on toward the motor, to this over the ring: 3 mm from the face
SET_OFF = 3.5                   # mm [assumed] a set screw's middle from the coupler's end; its size is not on the page, only its 2 mm key
SET_PT = 2.5                    # mm [assumed: an M4's point] what of it bears on the shaft
SET_RANGE = 1.0                 # mm [assumed] how far SET_OFF may be wrong
check("T-0374 coupler against the motor's ring: how much wider the ring is (mm)", _bought("nema17.py", "PILOT_D") - CPL_D, 0.0, _bought("nema17.py", "PILOT_D") > CPL_D, "so it cannot stand on the face round the ring")
cpl_max = b_empty + ARM_Z[0] - GAP - LM_FACE_Z
check("T-0374 coupler's top over the motor's face, against the most the arm allows (mm)", COUPLER_TOP - LM_FACE_Z, cpl_max, COUPLER_TOP - LM_FACE_Z <= cpl_max,
      f"read with calipers on the bench. A ring over {LM_RING_H + cpl_max - (COUPLER_TOP - LM_FACE_Z):.1f} high, or a second card, breaks the 2 mm")
check("T-0374 arm's step to the coupler's side, in the 20 mm room cad gives it (mm)", NA_STEP_X - (LM_AXIS[0] + 10.0), GAP, NA_STEP_X - (LM_AXIS[0] + 10.0) >= GAP, "the neck beyond it is 0.2 over the coupler's top, beside it")
old_grip = COUPLER_TOP - (LM_FACE_Z + LM_SHAFT_L)
check("T-0374 shaft as sold: what it leaves of the coupler for the lift screw (mm)", old_grip, 8.0, old_grip < 8.0,
      f"does NOT hold: the {LM_SHAFT_L:.0f} mm shaft ends at z {LM_FACE_Z + LM_SHAFT_L:.0f}, {LM_FACE_Z + LM_SHAFT_L - CPL_MID:.1f} up the 8 mm bore; the {SCREW_OLD:.0f} mm screw's end at {176.0 - SCREW_OLD:.0f} was {LM_FACE_Z + LM_SHAFT_L - 176.0 + SCREW_OLD:.0f} mm inside it. Reason for the cut", down=True)
sh_end = [LM_FACE_Z + SHAFT_CUT + d for d in (-CUT_TOL, CUT_TOL)]
check("T-0374 shaft cut: its end over the bore's middle, cut short (mm)", sh_end[0] - CPL_MID, 0.0, sh_end[0] - CPL_MID >= 0.0, "so the screw stands on the shaft, not on the coupler's step")
check("T-0374 shaft's grip: length in the 5 mm bore (mm, one diameter)", min(sh_end[0], CPL_MID) - CPL_BOT, 5.0, min(sh_end[0], CPL_MID) - CPL_BOT >= 5.0)
check("T-0374 lift screw's grip: length in the 8 mm bore, shaft cut long (mm, one diameter)", COUPLER_TOP - sh_end[1], 8.0, COUPLER_TOP - sh_end[1] >= 8.0)
check("T-0374 lift screw's end under its set screws' point, shaft cut long (mm)", COUPLER_TOP - SET_OFF - SET_RANGE - SET_PT / 2 - sh_end[1], 1.0, COUPLER_TOP - SET_OFF - SET_RANGE - SET_PT / 2 - sh_end[1] >= 1.0)
flat_low = LM_FACE_Z + LM_SHAFT_L - LM_FLAT_L                       # -7: the flat's inner end; a longer shaft has it higher
set_low = CPL_BOT + SET_OFF - SET_RANGE - SET_PT / 2
check("T-0374 lower set screws: the flat as sold under the point's upper edge (mm)", CPL_BOT + SET_OFF + SET_RANGE + SET_PT / 2 - flat_low, SET_PT, CPL_BOT + SET_OFF + SET_RANGE + SET_PT / 2 - flat_low < SET_PT, "does NOT hold: they stand on the round. Reason to file it longer, as the track motor's", down=True)
check("T-0374 the same with the flat filed on to 1 mm over the ring: flat below the point, at its lowest (mm)", set_low - (LM_FACE_Z + LM_RING_H + FLAT_TO_RING), 0.3, set_low - (LM_FACE_Z + LM_RING_H + FLAT_TO_RING) >= 0.3,
      f"{flat_low - (LM_FACE_Z + LM_RING_H + FLAT_TO_RING):.0f} mm of filing; measured from the ring, so the shaft's +-{LM_SHAFT_TOL:.0f} does not count")
top_lo, top_hi = sh_end[0] + SCREW_CUT - CUT_TOL, sh_end[1] + SCREW_CUT + CUT_TOL
check("T-0374 lift screw's top under the top rail's tower socket, both cuts long (mm)", SOCKET_Z0 - top_hi, GAP, SOCKET_Z0 - top_hi >= GAP, f"nominal top z {LM_FACE_Z + SHAFT_CUT + SCREW_CUT:.1f}")
nut_top = b_high + ARM_Z[1] + NUT_FL_T + NUT_STUB
check("T-0374 lift screw past the nut's top at homing's end, both cuts short (mm)", top_lo - nut_top, 1.0, top_lo - nut_top >= 1.0)
long_top = sh_end[1] + SCREW_OLD + CUT_TOL
check("T-0374 the 182 mm screw on that shaft: its top under the socket (mm)", SOCKET_Z0 - long_top, GAP, SOCKET_Z0 - long_top < GAP, "does NOT fit. Reason for 175", down=True)
# order: a key goes in level, straight at the shaft; the shaft turns, so one open side is enough
low_set, top_set = CPL_BOT + SET_OFF, COUPLER_TOP - SET_OFF
check("T-0374 lower set screws: their middle over the shelf's top with the motor under it (mm)", low_set - (LM_FACE_Z + SHELF_T), 1.2, low_set - (LM_FACE_Z + SHELF_T) < 1.2,
      f"does NOT open to a 2 mm key: z {low_set:.1f}, in the shelf's hole. The coupler goes on before the motor goes under the shelf", down=True)
check("T-0374 coupler through the shelf's hole with the motor (mm, a side)", (SHELF_HOLE - CPL_D) / 2, 1.0, (SHELF_HOLE - CPL_D) / 2 >= 1.0, "no set screw may stand proud by more than half of this")
check("T-0374 upper set screws: a key's 2.3 mm across corners over the shelf's highest head (mm)", top_set - 1.15 - (LM_FACE_Z + SHELF_T + 3.5), GAP, top_set - 1.15 - (LM_FACE_Z + SHELF_T + 3.5) >= GAP, "level, from the tower side, where nothing of the bridge stands")
check("T-0374 upper set screws: the arm over that key, lift at the top (mm)", b_high + ARM_Z[0] - top_set, KEY_WAY, b_high + ARM_Z[0] - top_set >= KEY_WAY)
# C7 item 1's Phillips screws at 0.03 N m: a pinch on the screwdriver, F newtons a side with friction mu, gives mu * F * diameter
PINCH_N, MU_SKIN = (10.0, 20.0), 0.3                                # N [assumed] a light and a firm pinch of thumb and one finger; skin on steel [assumed]
SHANK_D, HANDLE_D = 5.0, 20.0                                       # mm [assumed] a small screwdriver's bare shank and its handle
pinch = lambda f, d: MU_SKIN * f * d
check("T-0374 flange screws, driver turned by its bare shank: a firm pinch's torque (N mm)", pinch(PINCH_N[1], SHANK_D), M25_TIGHTEN_NMM, pinch(PINCH_N[1], SHANK_D) <= M25_TIGHTEN_NMM + 1e-9)
check("T-0374 the same, a light pinch: preload over the worse screw's pull (x)", pinch(PINCH_N[0], SHANK_D) / (0.2 * 2.5) / fl_worst, 2.0, pinch(PINCH_N[0], SHANK_D) / (0.2 * 2.5) / fl_worst >= 2.0)
hand_mpa = wall_mpa * pinch(PINCH_N[1], HANDLE_D) / M25_TIGHTEN_NMM
check("T-0374 the same driver by its handle: the nut slot's wall (MPa)", hand_mpa, PRINT_MPA, hand_mpa > PRINT_MPA, "does NOT hold. Reason to say the shank", down=True)

print()
for name, value, limit, verdict, note in rows[_rows_0374:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))

# ---- T-0391: the reach belt's tension, its clamp and the spacer under an idler (ADR-0016 Amendment 3, C9) -----------------
# Frames as part 13. The loop's length is taken on the belt's pitch line (0.254 mm over the land between teeth), not on the
# middle of a 1.38 mm ribbon, as part 13 does and beam_root.belt_length() did until T-0408: that difference is half a tooth.
_rows_0391 = len(rows)
GT2_PITCH = 2.0                 # mm
GT2_PLD, GT2_TOOTH = 0.254, 0.75   # mm [assumed: the GT2 profile's usual figures; no page read] pitch line over the land; tooth height
BELT_M = 1.4 * BELT_W / 1000    # kg/m [verified: https://www.gates.com/content/dam/documents-library/operating-manuals/550c-sonic-tension-meter-manual.pdf, 2026-12-24:
                                # 1.4 g/m per mm of width for a 2 mm GT3 belt]; that the belt bought weighs the same is [assumed]
_mod = 18000 * 4.448            # N per inch of width, per unit of stretch, and two working limits for that inch: 2M PowerGrip GT2
                                # [verified: https://fab.cba.mit.edu/classes/865.21/topics/mechanical_design/reference/BeltTensileProperties.pdf, 2026-12-24]
bt_w = BELT_W / 25.4 * 0.82       # the same sheet: under 1/4 in, in proportion and 18 % less
BELT_EA = (_mod * bt_w / 2, _mod * bt_w)     # N: that belt's figure, and half of it for a softer one [assumed]: 7.8 and 15.5 kN
BELT_WORK_N = 111.0 * bt_w / 0.82          # 26 N working tension: the sheet scales it by width alone
REACH_RUN = 0.49 / 0.67         # run current over rated [ICD-02, YM]
SLACK_MAX = 0.2                 # mm [assumed limit] slack at the pulley while the motor stalls: about a quarter of a tooth's height
SHAFT_N = ((0.0, 25.0), (5.0, 34.0), (10.0, 52.0))   # mm from the shaft's end, N: a 28 mm motor of another maker (Oriental Motor PKP22)
                                # [verified: https://www.orientalmotor.com/products/pdfs/opmanuals/HM-7475E.pdf, 2026-12-24]; that ours takes as much is [assumed]
BT_RANGE = (11.0, 16.0)         # N a strand, standing still [assumed design value]: what C9 asks the builder for
BT_AIM = 12.5                   # N: the outer strand at about 110 Hz

pull_n = R11_NM * REACH_RUN / (PULLEY_PITCH_R / 1000)               # 17.2: all the reach motor can pull before it slips
r_teeth = IDL_OD / 2 + GT2_TOOTH + GT2_PLD                          # 6.004 pitch radius on an idler, teeth inward
r_back = IDL_OD / 2 + BELT_T - GT2_TOOTH - GT2_PLD                  # 5.376 back inward


def loop_mm(back=0.0):
    """The loop's length on the pitch line with the beam `back` mm further back than drawn: straight runs and arcs."""
    c = [((TIP[0], TIP[1] + back), 1, r_teeth), (C_IN, 1, r_teeth), ((mot_xc, mot_yc), 1, PULLEY_PITCH_R), (C_OUT, -1, r_back)]
    total, head = 0.0, []
    for i in range(4):                                              # +1: the wheel is on the right hand of the belt's way round
        (a, sa, ra), (b_, sb, rb) = c[i], c[(i + 1) % 4]
        dx, dy = b_[0] - a[0], b_[1] - a[1]
        d = math.hypot(dx, dy)
        h = math.atan2(dy, dx) + math.asin((sb * rb - sa * ra) / d)
        head.append(h)
        total += d * math.cos(math.atan2(dy, dx) - h)
    for i in range(4):
        _, s_, r_ = c[(i + 1) % 4]
        total += r_ * ((s_ * (head[i] - head[(i + 1) % 4])) % (2 * math.pi))
    return total


loop0 = loop_mm()
check("T-0391 loop on the pitch line over the middle of the ribbon (mm)", loop0 - 472.40, 0.0, loop0 - 472.40 > 0.5,
      f"{loop0:.2f} mm, {loop0 / 2:.2f} teeth: not a whole number")
# the tightest path and the longest: from the clamp to the pulley by the corner (short) or round the tip (long), cup at the rear
bt_short = (C_IN[1] - (cup_y1 + 12.5)) + math.pi / 2 * r_teeth + (mot_xc - C_IN[0])
long_share = 1 - bt_short / loop0                                      # the share of the motor's pull that the short side loses or gains
low_n = [(pull_n * long_share * loop0 - SLACK_MAX * ea) / loop0 for ea in BELT_EA]
check("T-0391 least tension: slack at a stall within 0.2 mm, softest belt (N a strand)", low_n[0], BT_RANGE[0], low_n[0] <= BT_RANGE[0],
      f"the motor slips at {pull_n:.1f} N; {low_n[1]:.1f} with the stiffer belt; {pull_n * long_share:.1f} would leave no slack at all. Service needs {need_nm / (PULLEY_PITCH_R / 1000):.1f} N")
# the most: pins in print, the motor's shaft, the beam, the mount, the belt
PIN_IN = 7.5                    # mm a corner pin stands in its boss and block (beam_root.py CORNER_PIN_L 16, idler 8, spacer 0.5)
_arm = (1.0 + BELT_W / 2) + IDL_WASHER                              # the belt's middle over the boss's top


def pin_mpa(t):
    p = math.sqrt(2) * t                                            # a quarter turn round a corner idler
    return p / (IDL_BORE * PIN_IN) + 6 * p * (_arm + PIN_IN / 2) / (IDL_BORE * PIN_IN ** 2)


check("T-0391 corner pins in the root block's print, at the most tension (MPa)", pin_mpa(BT_RANGE[1]), PRINT_MPA, pin_mpa(BT_RANGE[1]) <= PRINT_MPA,
      f"a stiff pin in a bore {PIN_IN} deep, the belt {_arm} over it: the print allows {PRINT_MPA / pin_mpa(1.0):.1f} N a strand")
from_end = R11_SHAFT + R11_FACE - (1.0 + BELT_W / 2)                # 4.0
shaft_n = SHAFT_N[0][1] + (SHAFT_N[1][1] - SHAFT_N[0][1]) * from_end / 5.0
check("T-0391 motor shaft: both strands' pull (N)", 2 * BT_RANGE[1], shaft_n, 2 * BT_RANGE[1] <= shaft_n,
      f"{from_end:.0f} mm from the shaft's end, on another maker's 28 mm motor: {shaft_n / 2:.1f} N a strand. This one sets the most")
bt_m = 2 * BT_RANGE[1] * (under_flat + FLAT_T / 2 - (1.0 + BELT_W / 2))
belt_drop = bt_m * L_FREE ** 2 / (2 * EI_LO)
check("T-0391 beam tip over the pocket walls, the belt's pull added (mm)", lc_tip - belt_drop, 0.5, lc_tip - belt_drop >= 0.5,
      f"the belt pulls {under_flat + FLAT_T / 2 - (1.0 + BELT_W / 2):.1f} mm under the flat's middle and bends the tip {belt_drop:.2f} down, always the same: calibration has it")
bt_k = BT_RANGE[1] / BELT_TENSION_N                                   # the T-0246 rows are linear in the tension, at 15 N
check("T-0391 reach motor mount at the most tension: worst bending (MPa)", rec_mpa * bt_k, PRINT_MPA, rec_mpa * bt_k <= PRINT_MPA)
check("T-0391 belt: the most tension against its working tension (N)", BT_RANGE[1], BELT_WORK_N, BT_RANGE[1] <= BELT_WORK_N,
      f"at a stall the tight side sees {BT_AIM + pull_n * long_share:.0f} N for a moment; the belt breaks near 1,000")
# tightening by whole teeth
tooth_n = [2.0 / loop0 * ea for ea in BELT_EA]
check("T-0391 one tooth more or less at the clamp (N a strand)", tooth_n[0], BT_RANGE[1] - BT_RANGE[0], tooth_n[0] > BT_RANGE[1] - BT_RANGE[0],
      f"does NOT land in the range: {tooth_n[0]:.0f} to {tooth_n[1]:.0f} N a tooth. Reason the beam slides", down=True)
as_guide = [(loop0 - 472.0) / 472.0 * ea for ea in BELT_EA]
check("T-0391 236 teeth on the beam as drawn (N a strand)", as_guide[0], BT_RANGE[1], as_guide[0] > BT_RANGE[1],
      f"too tight: {as_guide[0]:.0f} to {as_guide[1]:.0f} N; 237 teeth hang slack", down=True)
# the beam slides under its two screws' washers: 0 (as drawn) to BEAM_BACK further back
BEAM_BACK = 1.1                 # mm [assumed design value]
LOOP_REST = 472.0               # mm: 236 pitches, the clamp's two ends in step with each other
bt_at = [(loop0 - LOOP_REST * (1 + t / ea)) / 2 for t in BT_RANGE for ea in BELT_EA]   # how far back the beam ends up
check("T-0391 beam's slide: every belt lands at some whole tooth (mm)", BEAM_BACK, 1.0, BEAM_BACK >= 1.0, "a tooth is 2 mm of loop, 1 mm of beam")
check("T-0391 beam's slide: left toward tighter with 236 teeth (mm)", min(bt_at), 0.2, min(bt_at) >= 0.2, "the belt round the tip may not stand further forward than drawn (2.12 behind the lintel)")
check("T-0391 beam's slide: left toward looser with 236 teeth (mm)", BEAM_BACK - max(bt_at), 0.2, BEAM_BACK - max(bt_at) >= 0.2,
      f"the beam stands {min(bt_at):.2f} to {max(bt_at):.2f} back; right back, the belt is {LOOP_REST - loop_mm(BEAM_BACK):.1f} mm loose, which lets the last bearings on")
_rf = BEAM_TIP_Y + RAIL_ON_FLAT
rail_over = min(car_y_front - (_rf + BEAM_BACK), _rf + RG_RAIL_L - (cup_y1 + RG_BLOCK_L / 2))
check("T-0391 rail over the carriage's ends, beam anywhere in its slide (mm)", rail_over, 0.4, rail_over >= 0.4, "with the rail 3.0 from the flat's front end; 3.5 would leave none at the front")
check("T-0391 beam's rear end in front of the lift plate (mm)", LIFT_PLATE_Y0 - (FLAT_Y1 + BEAM_BACK), GAP, LIFT_PLATE_Y0 - (FLAT_Y1 + BEAM_BACK) >= GAP)
# What holds it (T-0408, cad/parts/beam_root.py; C9 asked for three F-006 in slots, and the third stood under the air tube): two M3 x 10 (F-003) on
# F-022 washers through round holes in the flat into F-005 nuts in the left column. The strands pull at the tip idler, x 12.5, off the screws'
# line, so each screw also takes its share of a turn. C9 left that turn out.
FS_XY = [(-1.0, 186.0), (-1.0, 206.0)]   # mm [assumed design value] the screws' axes, x from the mast, y bin frame
FS_L = 10.0                     # mm F-003
FS_HOLE = 4.5                   # mm [assumed design value] round, one drill: 0.75 of play round a 3 mm screw, for the slide and 0.2 of a hand's error
FS_NUT_Z = (1.7, 3.7)           # mm above b [assumed design value] the nuts' slots; the print over them is what the screws squeeze
MU_CLAMP = 0.2                  # steel on PLA [assumed], as T-0357


def fs_load(pull, xy):
    """N across the worst of two screws while the strands pull the flat back with `pull` at the tip idler: its half, and its share of the turn."""
    (x0, y0), (x1, y1) = xy
    d = math.hypot(x1 - x0, y1 - y0)
    turn = pull * (TIP[0] - (x0 + x1) / 2) / d                         # square to the line between the screws
    ux, uy = -(y1 - y0) / d, (x1 - x0) / d
    return max(math.hypot(sg * turn * ux, pull / 2 + sg * turn * uy) for sg in (-1, 1))


fs_n = nut_bearing_n(M3_NUT_AF, M3_CLEAR)                              # N a screw goes on pulling with: its nut's seat at PRINT_MPA
fs_hold = 2 * MU_CLAMP * fs_n                                          # beam on column, washer on beam
tip_stall = 2 * (BT_RANGE[1] + pull_n * (bt_short + cup_y1 - cup_y0) / loop0)       # the long way round tight, head in front
check("T-0408 two screws hold the beam against both strands, its turn counted (x)", fs_hold / fs_load(2 * BT_RANGE[1], FS_XY), 2.0,
      fs_hold / fs_load(2 * BT_RANGE[1], FS_XY) >= 2.0,
      f"{fs_n:.0f} N a screw, {fs_hold:.0f} on friction, two faces; {fs_load(2 * BT_RANGE[1], FS_XY):.0f} to hold; straight back alone x{2 * fs_hold / (2 * BT_RANGE[1]):.1f}")
check("T-0408 the same for a moment at a stall, head in front (x)", fs_hold / fs_load(tip_stall, FS_XY), 1.2, fs_hold / fs_load(tip_stall, FS_XY) >= 1.2,
      f"{tip_stall:.0f} N")
_f6 = 2 * MU_CLAMP * math.pi * 2.75 * 5.6 * 0.5 * PRINT_MPA / 2          # F-006, 5.6 mm in the print [derived: finding T-0375], half its thread's cylinder in shear at half PRINT_MPA [assumed]
check("T-0408 two F-006 cut into the print at the same places instead (x)", _f6 / fs_load(2 * BT_RANGE[1], FS_XY), 2.0, _f6 / fs_load(2 * BT_RANGE[1], FS_XY) < 2.0,
      f"does NOT hold twice: {_f6 / 2 / MU_CLAMP:.0f} N a screw, and a thread cut in print wears each time the belt is set. Reason for the nuts", down=True)
check("T-0408 screw's play in the flat's hole at the ends of the slide (mm)", (FS_HOLE - 3.0) / 2 - BEAM_BACK / 2, 0.15, (FS_HOLE - 3.0) / 2 - BEAM_BACK / 2 >= 0.15,
      f"holes' middles {BEAM_BACK / 2:.2f} in front of the screws")
fs_len = FS_XY[1][1] - FS_XY[0][1]
fs_yaw = 2 * ((FS_HOLE - 3.0) / 2) / fs_len * (FS_XY[0][1] - BEAM_TIP_Y)
check("T-0408 beam's tip, if it is not set square before the screws are tight (mm aside)", fs_yaw, 1.0, fs_yaw > 1.0,
      f"the holes do NOT set the beam square; slots 3.4 wide would leave {0.4 / fs_len * (FS_XY[0][1] - BEAM_TIP_Y):.1f}. Its long edge goes level with the left column's outer face", known=True)
# why not the motor
_slid = min(mot_x0 - BRIDGE_X[1], TM_X0 - (mot_x0 + R11_SQ)) - 0.5        # the smaller of its two gaps as drawn, less the slide
check("T-0391 the motor instead, slid 0.5 mm each way: gap to the web and to the track motor (mm)", _slid, GAP, _slid < GAP,
      "does NOT keep the 2.0 mm it has on either side as the cart and lift pass. Reason the beam slides", down=True)
# the clamp
CL_SLOT_OLD, CL_LUG_X = 1.0, (4.6, 9.6)   # mm the smooth slot drawn until T-0408, and the lug (cad/parts/pick_head.py)
MU_RUBBER = 0.5                 # [assumed] neoprene on PLA
J_ARM = 3.5                     # mm the belt's middle over the slot's floor
_t = x_in - CL_SLOT_OLD / 2 - CL_LUG_X[0]  # 1.71 the thinner jaw
squeeze = PRINT_MPA * 6.0 * _t ** 2 / 6 / J_ARM                     # what 6 mm of that jaw can go on pressing with
grip = 2 * MU_RUBBER * squeeze
check("T-0391 clamp as drawn until T-0408: 6 mm of smooth slot holds (N an end)", grip, BT_RANGE[0], grip < BT_RANGE[0],
      f"does NOT hold even the standing tension: the {_t:.2f} mm jaw gives way at {squeeze:.1f} N of squeeze. Reason for the ribs", down=True)
bt_stall_n = BT_RANGE[1] + pull_n * long_share                         # 30 N, for a moment, on the end nearer the pulley
CL_TEETH = 3                    # belt teeth an end lies in, ribs between them
CL_Y = (5.5, 19.5)              # mm [assumed design value] the lug along y, head frame (was 7.0 to 19.0): 4.92 is the fitting's window, 19.5 the plate's end
BELT_TEETH = 235                # what is cut: 470 mm; the loop is one pitch longer, across the post
CL_FIRST = (LOOP_REST - 2 * (BELT_TEETH - 1)) / 2                   # 2.0: the first tooth's middle from the lug's middle, each way
CL_POST = 1.6                   # mm [assumed design value] a post left solid between the ends, jaw to jaw, as high as they are
CL_X = (6.05, 6.85, 7.6)        # mm [assumed design value] the smooth jaw's face, the ribs' tips, the grooves' floor; the lug stays x 4.6 to 9.6
RUBBER_MPA = 3.0                # [assumed] shear a neoprene tooth takes for a moment; no page read gives a tooth's strength
TOOTH_W = 1.3                   # mm [assumed] a GT2 tooth at its root
CL_RIB = (0.7, 1.3)             # mm [assumed design value] a rib between two teeth, at its tip and at its root (C9 item 3)
FLANK = 0.47                    # [assumed] a tooth's flank pushes the jaws apart by this share of its pull (25 degrees)
PRINT_MOMENT_MPA = 25.0         # [assumed] PLA for a moment, half its usual strength
check("T-0391 clamp: the last tooth inside the lug (mm)", (CL_Y[1] - CL_Y[0]) / 2 - (CL_FIRST + 2 * (CL_TEETH - 1) + TOOTH_W / 2), 0.3,
      (CL_Y[1] - CL_Y[0]) / 2 - (CL_FIRST + 2 * (CL_TEETH - 1) + TOOTH_W / 2) >= 0.3 - 1e-9)
check("T-0391 clamp: the belt's cut end against the post (mm)", CL_FIRST - 1.0 - CL_POST / 2, 0.1, CL_FIRST - 1.0 - CL_POST / 2 >= 0.1)
check("T-0391 clamp: ribs reach into the grooves between the teeth (mm)", CL_X[2] - CL_X[1], 0.7, CL_X[2] - CL_X[1] >= 0.7,
      f"belt's back at x {TIP[0] - r_teeth - (r_back - IDL_OD / 2):.2f}, lands at {TIP[0] - r_teeth + GT2_PLD:.2f}, tips at {TIP[0] - r_teeth + GT2_PLD + GT2_TOOTH:.2f}")
check("T-0391 clamp: three teeth against a stall (x)", CL_TEETH * RUBBER_MPA * TOOTH_W * BELT_W / bt_stall_n, 2.0, CL_TEETH * RUBBER_MPA * TOOTH_W * BELT_W / bt_stall_n >= 2.0,
      f"{bt_stall_n:.0f} N for a moment, {bt_stall_n / CL_TEETH:.0f} a tooth; {BT_RANGE[1] / CL_TEETH:.1f} standing. A builder's test: 3 kg hung from each end")
_free = (CL_Y[1] - CL_Y[0]) / 2 - CL_POST / 2
_zz = (under_flat - 0.5 - 0.5) * (CL_X[0] - CL_LUG_X[0]) ** 2 / 6
jaw_mpa = [FLANK * n * _free / 2 / _zz for n in (BT_RANGE[1], bt_stall_n)]
check("T-0391 clamp: the thinner jaw held by the post alone, standing (MPa)", jaw_mpa[0], PRINT_MPA, jaw_mpa[0] <= PRINT_MPA, "the plate under it holds it too and is not counted")
check("T-0391 clamp: the same at a stall (MPa)", jaw_mpa[1], PRINT_MOMENT_MPA, jaw_mpa[1] <= PRINT_MOMENT_MPA)
lug_gap = cup_y0 + CL_Y[0] - (TIP[1] + BEAM_BACK + fl_r)
check("T-0391 clamp behind the tip idler, head right in front, beam right back (mm)", lug_gap, GAP, lug_gap >= GAP)
check("T-0391 clamp in front of the root's columns, head right at the back (mm)", ROOT_Y0 - (cup_y1 + CL_Y[1]), GAP, ROOT_Y0 - (cup_y1 + CL_Y[1]) >= GAP)
# the spacer under an idler
SHIM_OD, SHIM_ID, SHIM_T = 5.0, 3.0, 0.5   # mm a 3 x 5 x 0.5 stainless shim [verified: https://www.walmart.com/ip/Uxcell-M3-304-Stainless-Steel-Flat-Washers-3x5x0-5mm-Ultra-Thin-Flat-Spacers-for-Screw-Bolt-100-Pack/3011244236, 2026-12-24]
RING_MAX = 5.1                  # mm the widest shoulder a sealed 623 may stand on, da max; its outer parts start there
                                # [verified: SKF 623-2RS1, https://docs.rs-online.com/a656/A700000008960882.pdf, 2026-12-24]; that VXB's F623ZZ is alike is [assumed]
check("T-0391 idler spacer: a 3 x 5 x 0.5 shim on the inner ring only (mm across)", SHIM_OD, RING_MAX, SHIM_OD <= RING_MAX, "NSK's 623ZZ sheet says 4.3, so look: it must not touch the shield")
check("T-0391 idler spacer: an M3 washer (F-022) (mm across)", 7.0, RING_MAX, 7.0 > RING_MAX, "does NOT fit: it lies over the shield, which turns with the outer ring. A 3 x 6 shim does not either", down=True)
check("T-0391 idler spacer: its thickness against the 0.5 mm drawn (mm)", SHIM_T, IDL_WASHER, abs(SHIM_T - IDL_WASHER) < 1e-9)
# what the builder hears: the outer strand, from the tip idler to the outer corner, plucked sideways
strand = C_OUT[1] - TIP[1] - sum(bt_at) / len(bt_at)


def note_hz(t, m=BELT_M):
    return math.sqrt(t / m) / (2 * strand / 1000)


def note_n(f, m=BELT_M):
    return (2 * strand / 1000 * f) ** 2 * m


HZ_OK, HZ_AIM = (105.0, 120.0), 110.0
check("T-0391 the note's low end, 105 Hz (N a strand)", note_n(HZ_OK[0]), BT_RANGE[0], note_n(HZ_OK[0]) >= BT_RANGE[0])
check("T-0391 the note's high end, 120 Hz (N a strand)", note_n(HZ_OK[1]), BT_RANGE[1], note_n(HZ_OK[1]) <= BT_RANGE[1],
      f"a belt 15 % lighter or heavier than assumed makes the range {note_n(HZ_OK[0], BELT_M * 0.85):.1f} to {note_n(HZ_OK[1], BELT_M * 1.15):.1f}")

print()
for name, value, limit, verdict, note in rows[_rows_0391:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
print(f"T-0391 the reach belt: {BT_RANGE[0]:.0f} to {BT_RANGE[1]:.0f} N a strand, aim {note_n(HZ_AIM):.1f}: {HZ_AIM:.0f} Hz on the {strand:.0f} mm outer strand ({note_hz(BT_RANGE[0]):.0f} to {note_hz(BT_RANGE[1]):.0f} Hz the limits); "
      f"pull the beam forward with {2 * note_n(HZ_AIM):.0f} N, {2 * note_n(HZ_AIM) / 9.81:.1f} kg, and tighten its two screws")

# ---- T-0358: a lift that meets a hard stop at speed, and what the motor's shaft and the coupler hold -----------------------
# Three masses in a row, stepped through time: the turning parts (rotor, lift screw, coupler) as the mass they look like at the nut; the
# carriage; the beam's end. Between them the lift's drive (screw, arm, shelf, motor; the coupler too when the screw is pulled up) and
# the beam with its root, then the stop. The motor pulls toward where Klipper has told it to be, with at most its stalled push, and
# slips a whole cycle (4 full steps) each time it falls too far behind. The screw's friction works against whichever way it turns.
# Only when this file is run (cad.yml does): cad's parts import it for its constants, and these runs take seconds.
if __name__ == "__main__":
    import numpy as np
    _rows_0358 = len(rows)
    ST_LEAD = LCUR.LEAD             # m a turn
    ST_CYCLE = ST_LEAD / 50         # m: 4 full steps of 200 a turn, 0.16 mm
    ST_ROTOR = 82.0                 # g cm2 the lift motor's rotor [verified: https://static.maritex.eu/file/display/5sXxpHH1SP-JwnhJEZ0lhfX-xdYKZRi3/17HS19-2004S1_Full_Datasheet.pdf, 2026-12-23,
                                    # "82.00" in the row headed "ROTOR INERTIA(g-cm2)", the page's text only, its columns run together]; MOONS' 48.3 mm NEMA 17 has 82 as well, two other makers' 48 mm motors 68
    ST_DAMP = 0.02                  # [assumed] share of critical damping in the drive and in the beam: bolted joints and print
    ST_END = HEAD_DRAWN_KG + RG_BLOCK_KG + beam_kg_new / 4              # kg moving with the beam's end: head, its carriage, a quarter of the beam [assumed]
    _bar = lambda density, od, bore, length: density * math.pi / 4 * (od ** 2 - bore ** 2) * length * (od ** 2 + bore ** 2) / 8  # noqa: E731  kg m2, about its axis
    ST_TURN = {k: j * (2 * math.pi / ST_LEAD) ** 2 for k, j in (("rotor", ST_ROTOR * 1e-7), ("screw", _bar(7850, 0.0072, 0.0, SCREW_CUT / 1000)),   # a bar of the thread's mean diameter [assumed]
                                                                ("coupler", _bar(2700, CPL_D / 1000, 0.0065, CPL_L / 1000)))}      # kg at the nut

    def st_peak(way, speed, k_beam, k_drive, k_stop, push, eff, lifted_kg, end_kg, damp=ST_DAMP, dt=4e-5):
        """Largest (force through the beam, force at the nut), N, from the moment of contact until some ten slips have passed.

        way +1 going down onto something (the weight helps), -1 going up; speed mm/s; stiffnesses N/mm; push: the motor's stalled push
        at the nut, N. Any of the first five may be arrays. A soft beam met slowly is started part-way in, where nothing has moved yet."""
        way, v, kb, kd, ks = (np.asarray(a, float) for a in np.broadcast_arrays(way, speed, k_beam, k_drive, k_stop))
        v, kb, kd, ks = v / 1e3, kb * 1e3, kd * 1e3, ks * 1e3
        w, m_turn, m_car = lifted_kg * 9.81, sum(ST_TURN.values()), lifted_kg - end_kg
        top = push / eff                                                # the motor's peak at the nut before the screw's friction
        b0 = np.where(v <= 0.0101, 0.7 * np.maximum(push + way * w, 0.0), 0.0)
        n0 = b0 - way * w
        lag = np.arcsin(np.clip((n0 + np.abs(n0) * (1 / eff - 1)) / top, -1, 1))
        end = b0 / ks
        car = end + b0 / kb
        turn = car + n0 / kd
        v_turn, v_car, v_end, x0 = v.copy(), v.copy(), v.copy(), turn.copy()
        cb, cd = 2 * damp * np.sqrt(kb * m_car), 2 * damp * np.sqrt(kd * m_car)
        most_b, most_n = np.zeros_like(v), np.zeros_like(v)
        series = 1 / (1 / kb + 1 / kd + 1 / ks)
        span = float(np.max((1.1 * (push + way * w) - b0) / series / v + 10 * ST_CYCLE / v))
        for i in range(int(span / dt)):
            n = kd * (turn - car) + cd * (v_turn - v_car)
            b = kb * (car - end) + cb * (v_car - v_end)
            s = np.maximum(0.0, ks * end)
            m = top * np.sin(2 * np.pi * (x0 + v * i * dt - turn) / ST_CYCLE + lag)
            v_turn += dt * (m - n - np.abs(n) * (1 / eff - 1) * np.tanh(v_turn / 1e-3)) / m_turn
            v_car += dt * (n + way * w - b) / m_car
            v_end += dt * (b - s) / end_kg
            turn += dt * v_turn
            car += dt * v_car
            end += dt * v_end
            most_b, most_n = np.maximum(most_b, b), np.maximum(most_n, n)
        return most_b, most_n

    # (a) The moves, their speeds from machine.cfg (ICD-03 section 5), and what one dead switch makes of each
    _num = lambda pat: float(re.search(pat, _cfg, re.M).group(1))  # noqa: E731
    _zsec = _cfg[_cfg.index("[stepper_z]"):]
    ST_V = {"HOME, first approach": float(re.search(r"^homing_speed:\s*([\d.]+)", _zsec, re.M).group(1)), "HOME, second approach": float(re.search(r"^second_homing_speed:\s*([\d.]+)", _zsec, re.M).group(1)),
            "TOUCH, finding": _num(r"^variable_touch_fast:\s*([\d.]+)"), "TOUCH, measuring": float(re.search(r"^speed:\s*([\d.]+)", _cfg[_cfg.index("[probe]"):], re.M).group(1)),
            "travel": min(_num(r"^max_z_velocity:\s*([\d.]+)"), _num(r"^variable_f_z:\s*([\d.]+)") / 60)}
    _from = lambda d: min(ST_V["travel"], math.sqrt(2 * z_acc * 1000 * d / 2))  # noqa: E731  the most speed in a move of d mm, from rest to rest
    ST_MOVES = [
        ("up", "HOME, first approach, over a pocket and again in the well", ST_V["HOME, first approach"], "the ceiling switch never trips: the beam meets the bin or the lid over it"),
        ("up", "HOME, second approach", ST_V["HOME, second approach"], "the same, the switch dying between the two"),
        ("up", "LIFT, and a level change in the well", ST_V["travel"], "no switch is read; needs a head caught, or a track that lost its place"),
        ("up", "TOUCH's 2 mm rise; 3 mm before a second touch", _from(3.0), "no switch is read; short of full speed"),
        ("down", "TOUCH from travel height, finding (CAL_TOUCH too)", ST_V["TOUCH, finding"], "the cup's switch never opens: the cup is driven into the stack"),
        ("down", "TOUCH, measuring", ST_V["TOUCH, measuring"], "the same, the switch sticking after the first trip"),
        ("down", "a level change in the well", ST_V["travel"], "no switch is read; needs a track that lost its place"),
        ("down", "HOME's 1 mm step down", _from(1.0), "no switch is read; the head is under a ceiling it has just met"),
        ("down", "TRAY_RELEASE (not in the MVP)", 5.0, "no switch is read; 1.5 mm onto a latch")]

    # (b) The coupler as a spring: a helical cut through its wall. Its twist rate is a page's, of the same pattern; its pull rate follows
    # from that and the thickness of the turn left between cuts, which no page gives.
    CPL_KT = 52e3                   # N mm/rad [assumed: https://ooznest.co.uk/product/5x8mm-helical-beam-flexible-shaft-coupling, 2026-12-23, "52 Nm/rad" for a 20 x 25 mm one, read through a summary]
    CPL_TURN = (1.2, 1.6, 2.2)      # mm [assumed] the turn's thickness along the axis
    CPL_AXIAL = 0.2                 # mm [assumed: the same page's most axial movement, "+-0.2"]
    CPL_SHEAR = 0.58 * 240          # MPa [assumed] aluminium 6061-T6's yield in shear; no page names the alloy
    cpl_h, cpl_dm = (CPL_D - 6.5) / 2, (CPL_D + 6.5) / 2                # wall 5.75, mean diameter 12.25

    def cpl_spring(b):
        """(pull rate N/mm, shear MPa per N) of a cut coupler whose turn is b thick: a rectangular wire wound to cpl_dm, twist and pull on the same turns."""
        j = cpl_h * b ** 3 / 3 * (1 - 0.63 * b / cpl_h)
        i = b * cpl_h ** 3 / 12
        return CPL_KT * 4 * j / (2 * 1.33 * cpl_dm ** 2 * i), cpl_dm / 2 * (3 + 1.8 * b / cpl_h) / (cpl_h * b ** 2)

    # (c) The runs. Least and most stiffness of every part of the way
    ST_ROOT = (0.5, 1.0, 1.7, 3.0)  # [assumed] the root's stiffness over LC_K: half, as reckoned, and up to three times
    ST_STOP = (50.0, 400.0, 3000.0)                                     # N/mm [assumed] the stop: cup and cards squeezed solid, a printed floor, metal and print
    ST_DRIVE_UP = (300.0, 1000.0, 3000.0)                               # N/mm [assumed] screw, nut arm, shelf, motor, the screw pressed on the shaft
    ST_DRIVE_DOWN = tuple(1 / (1 / cpl_spring(b)[0] + 1 / 1000.0) for b in CPL_TURN)       # the screw is pulled up: the coupler is in the way
    ST_AT = {"front row": P.FRONT_ROW_Y_BIN_MM, "rear row": P.REAR_ROW_Y_BIN_MM, "beam's root": ROOT_Y0 - 9.0}      # y where the stop is met

    def st_beam(y, s):
        a, ei = ROOT_Y0 - y, EI_LO if s <= 1 else EI_HI
        return 1 / (a ** 3 / (3 * ei) + a ** 2 / (LC_K * s * 1000))

    def st_run(way, speed, push=STALL_PUSH_N):
        """{place: (N at a front-row cup that load the lift plate alike: least, most; N at the stop, most; N at the nut, most for each drive stiffness)}"""
        out = {}
        drives = ST_DRIVE_DOWN if way > 0 else ST_DRIVE_UP
        for place, y in ST_AT.items():
            if way > 0 and place == "beam's root":
                continue                                                # nothing under it: only the cup meets something going down
            kb, kd, ks = np.meshgrid([st_beam(y, s) for s in ST_ROOT], drives, ST_STOP, indexing="ij")
            b, n = st_peak(way, speed, kb, kd, ks, push, STALL_EFF, LCUR.MASS, ST_END)
            eq = b * (lift_front + PLATE_READ_T / 2 - y) / arm_f
            out[place] = (float(eq.min()), float(eq.max()), float(b.max()), [float(v) for v in n.max(axis=(0, 2))])
        return out

    ST_RUNS = {(w, v): st_run(w, v) for w, v in ((1, ST_V["TOUCH, measuring"]), (1, ST_V["TOUCH, finding"]), (1, ST_V["travel"]), (-1, ST_V["HOME, first approach"]), (-1, ST_V["travel"]))}
    st_eq = lambda w, v: max(r[1] for r in ST_RUNS[w, v].values())      # noqa: E731
    st_nut = {w: max(n for (w_, _), run in ST_RUNS.items() if w_ == w for r in run.values() for n in r[3]) for w in (1, -1)}
    ST_LIM_DOWN = min(LC_STALL_N * min(ALU_YIELD / plate_stall, PRINT_MPA / m4_seat, PRINT_MPA / lip_mpa), 1e9)      # 63.3, the lift plate; the M3s are not pulled this way
    ST_LIM_UP = m3_up_n * PRINT_MPA / m3_up                             # 38.6, the M3s' seats
    for w, v, lim, who in ((1, ST_V["TOUCH, measuring"], ST_LIM_DOWN, "TOUCH, measuring, the cup's switch dead"), (1, ST_V["TOUCH, finding"], ST_LIM_DOWN, "TOUCH, finding, the cup's switch dead"),
                           (1, ST_V["travel"], ST_LIM_DOWN, "a travel move down onto something"), (-1, ST_V["HOME, first approach"], ST_LIM_UP, "HOME, the ceiling switch dead"),
                           (-1, ST_V["travel"], ST_LIM_UP, "a travel move up, the head caught")):     # this last holds by a hair: see the finding
        at = max(ST_RUNS[w, v], key=lambda k: ST_RUNS[w, v][k][1])
        held = m3_up_n if w < 0 else LC_STALL_N
        check(f"T-0358 {who}, {v:.0f} mm/s: peak at the cup (N)", st_eq(w, v), lim, st_eq(w, v) <= lim,
              f"steady {held:.1f}; {ST_RUNS[w, v][at][0]:.1f} to {ST_RUNS[w, v][at][1]:.1f} from the softest to the stiffest, {at}; "
              + ("limit: the lift plate's yield" if w > 0 else f"limit: the M3s' seats; met at the beam's root {ST_RUNS[w, v][chr(98) + 'eam' + chr(39) + 's root'][2]:.0f} N, on a short arm"))
    _gr = gr_mpa["stem's front on the plate's underside"][0] / LC_STALL_N
    check("T-0358 the same, the worst: cart bridge's stem on its plate (MPa)", _gr * st_eq(1, ST_V["travel"]), PRINT_MPA, _gr * st_eq(1, ST_V["travel"]) <= PRINT_MPA, "the follower on; the first of the cart side's parts")
    st_full = stall_n * min(PRINT_MPA / max(na_section(x, stall_n)[1] for x in NA_CUTS), PRINT_MPA / shelf_mpa, PRINT_MPA / rib_tau, PRINT_MPA / rib_mpa)
    check("T-0358 peak at the nut as the motor slips, any of these: nut arm and motor shelf (N)", max(st_nut.values()), st_full, max(st_nut.values()) <= st_full,
          f"{st_nut[-1]:.0f} going up, {st_nut[1]:.0f} down, against {STALL_PUSH_N:.0f} steady: each slip throws the rotor at the screw. They are sized to the full current ({stall_n:.0f} N)")
    _hold = min(na_hold.values()) * STALL_PUSH_N
    check("T-0358 the same peak against the friction that holds the block square on the lift plate (N)", max(st_nut.values()), _hold, max(st_nut.values()) > _hold,
          f"does NOT hold: the block may turn until an M3's shank bears, {na_shift:.2f} mm at the cup. Remedy, nothing to change: calibrate again after any lift stall (C8)", known=True)
    ST_READ = 46.0                  # N the most steady push of the motor for which HOME and TOUCH, met at speed, still hold
    _up, _dn = (max(r[1] for r in st_run(w, v, ST_READ).values()) for w, v in ((-1, ST_V["HOME, first approach"]), (1, ST_V["TOUCH, finding"])))
    check("T-0358 a motor that pushes 46 N, HOME with its switch dead: peak at the cup (N)", _up, ST_LIM_UP, _up <= ST_LIM_UP)
    check("T-0358 a motor that pushes 46 N, TOUCH with its switch dead: peak at the cup (N)", _dn, ST_LIM_DOWN, _dn <= ST_LIM_DOWN,
          f"so B-002 step 39 (c)'s slow reading should stay under {ST_READ + LCUR.MASS * LCUR.G:.0f} N, {(ST_READ + LCUR.MASS * LCUR.G) / 9.81:.1f} kg")
    st_wash = (M3_WASHER ** 2 - M3_CLEAR ** 2) / (M3_SHCS_DK ** 2 - M3_CLEAR ** 2)      # what a washer under each M3's head makes of its seat
    check("T-0358 going up at 50 mm/s with a washer under each of the block's M3s (N)", st_eq(-1, ST_V["travel"]), ST_LIM_UP * st_wash, st_eq(-1, ST_V["travel"]) <= ST_LIM_UP * st_wash / 1.5,
          f"seat x{st_wash:.1f}. Without them the rows going up hold by a hair, and not at all if nothing damps the blow (39.0 and 39.5): so the washers go in, counterbores {PLATE_BOLT_CB[0]:.1f} (drawn, T-0365)")
    check("T-0358 the drawn counterbore against the washer (mm a side)", (PLATE_BOLT_CB[0] - M3_WASHER) / 2, 0.2, (PLATE_BOLT_CB[0] - M3_WASHER) / 2 >= 0.2)
    check("T-0358 that wider counterbore against the flange nut's slot (mm)", cb_dist, 0.5, cb_dist >= 0.5, "the nearest thing in the block; the counterbore is 0.5 deeper for the washer, so the screw keeps its 2.5 mm of thread in the plate")
    ST_SLOW = 30.0                  # mm/s the lift's travel speed that would keep such a motor inside the lift plate's yield
    _fast, _slow = (max(r[1] for r in st_run(1, v, ST_READ).values()) for v in (ST_V["travel"], ST_SLOW))
    check("T-0358 a motor that pushes 46 N, a travel move down onto something: peak at the cup (N)", _fast, ST_LIM_DOWN, _fast > ST_LIM_DOWN,
          f"does NOT hold. Remedy, cheapest first, only if (c) reads over {LC_STALL_N / 9.81:.1f} kg: `_CC.f_z` down to {ST_SLOW:.0f} mm/s (fw), then less current (elec)", known=True)
    check(f"T-0358 the same at {ST_SLOW:.0f} mm/s (N)", _slow, ST_LIM_DOWN, _slow <= ST_LIM_DOWN)

    # (d) Down the shaft. At rest and going up the screw presses on the motor's shaft; the shaft sees the motor's push, not the cup's force
    AX_LOW, AX_HIGH = 10.0, 26.7    # N a NEMA 17's most axial force. 10: [verified: https://static.chipdip.ru/lib/895/DOC005895964.pdf, 2026-12-23, "Max. axial force 10N"; Pimoroni's page the same];
                                    # 26.7: "max axial load 6 lb" [verified: https://www.farnell.com/datasheets/4782484.pdf, 2026-12-23]. 17HS19-2004S1's own sheet gives none along the shaft
    SCREW_KG = 7850 * math.pi / 4 * 0.0072 ** 2 * SCREW_CUT / 1000      # 0.056
    shaft_rest = (LCUR.MASS * (1 + z_acc / LCUR.G) + SCREW_KG) * LCUR.G
    check("T-0358 motor's shaft, lift at rest or starting up: over the lower maker's figure (N)", shaft_rest, AX_LOW, shaft_rest > AX_LOW,
          "does NOT hold, by the 1.1 kg taken at most. A one-piece motor with its lead screw is given the same 10 N, so it is no way out [Pololu staff on their 28 cm one: https://www.pololu.com/blog/277, 2026-12-23]. Accepted: watch it on the bench", known=True)
    check("T-0358 the same: against the higher maker's figure (N)", shaft_rest, AX_HIGH, shaft_rest <= AX_HIGH)
    check("T-0358 motor's shaft at a stall going up, steady (N)", STALL_PUSH_N, AX_HIGH, STALL_PUSH_N > AX_HIGH,
          f"does NOT hold by either figure, {st_nut[-1]:.0f} N at a slip. A fault, not service: turn the motor by hand after one. No figure for damage was found", known=True)

    # (e) Up the shaft. Only when something pushes the cup up by more than the lift weighs does the screw leave the shaft; then the set screws and the turns hold it
    left = LCUR.MASS * (LCUR.G - z_acc) - TOUCH_N
    check("T-0358 screw stays on the shaft at a touch: weight left on it (N)", left, 0.0, left > 0.0, "so the coupler is not stretched at all by a touch")
    SET_HOLD_N = 385 * 4.448        # N one #8 (4.2 mm) cup point holds along a shaft, tightened to 20 lb in [verified: https://wp.optics.arizona.edu/optomech/wp-content/uploads/sites/53/2016/08/UnBrako-fasteners.pdf,
                                    # p. 22, 2026-12-23: "#8 20 385"; that the column is the axial one is from the page's text]; "almost directly proportional to seating torque" (p. 20)
    SET_NM = 0.5                    # N m [assumed] what a short 2 mm key is turned to by hand; M4 by its 2 mm key. A chart says 1.0 to 1.4
    SET_PAIR = 1.3                  # two screws against one, opposed: the least of three layouts [verified: https://www.machinedesign.com/fastening-joining/article/21834719/setscrews, 2026-12-23]
    SET_THREAD = 0.5                # [assumed] on the lift screw's thread instead of a round shaft
    set_n = SET_HOLD_N * SET_NM / (20 * 0.11298) * SET_PAIR * SET_THREAD
    check("T-0358 set screws, one end's pair on the lift screw's thread: hold over a steady stall (x)", set_n / STALL_PUSH_N, 2.0, set_n / STALL_PUSH_N >= 2.0, f"{set_n:.0f} N; the maker asks 1.5 to 2 for a steady load. The other pair is on a flat and holds twice that")
    check("T-0358 the same: over the peak at a slip (x)", set_n / st_nut[1], 1.5, set_n / st_nut[1] >= 1.5, "the maker asks 4 to 8 for a load that goes on; this is a fault's few blows")
    cpl_k = [cpl_spring(b)[0] for b in CPL_TURN]
    check("T-0358 coupler's stretch at a steady stall, its softest (mm)", STALL_PUSH_N / cpl_k[0], CPL_AXIAL, STALL_PUSH_N / cpl_k[0] > CPL_AXIAL,
          f"does NOT stay inside a seller's 0.2: {STALL_PUSH_N / cpl_k[-1]:.2f} to {STALL_PUSH_N / cpl_k[0]:.2f}, at {cpl_k[-1]:.0f} to {cpl_k[0]:.0f} N/mm", known=True)
    _tau = [STALL_PUSH_N * cpl_spring(b)[1] for b in CPL_TURN]
    check("T-0358 the same: shear in its turns, the thinnest (MPa)", _tau[0], CPL_SHEAR, _tau[0] <= CPL_SHEAR, f"{_tau[-1]:.0f} for the thickest; it comes back")
    _nut_by = [max(r[3][k] for (w_, _), run in ST_RUNS.items() if w_ > 0 for r in run.values()) for k in range(len(CPL_TURN))]
    _tau_pk = [n * cpl_spring(b)[1] for n, b in zip(_nut_by, CPL_TURN)]
    check("T-0358 the same at a slip's peak, the thinnest (MPa)", _tau_pk[0], CPL_SHEAR, _tau_pk[0] <= CPL_SHEAR,
          f"only just, on an assumed thickness and alloy ({_tau_pk[1]:.0f} at {CPL_TURN[1]} mm, {_tau_pk[2]:.0f} at {CPL_TURN[2]}): it may still keep some of the stretch. Remedy, cheapest first: loosen the upper set screws, let the screw down onto the shaft, tighten")
    check("T-0358 a coupler left stretched, the lift hanging on it: give at a touch (mm)", TOUCH_N / cpl_k[0], TOUCH_SD, TOUCH_N / cpl_k[0] <= TOUCH_SD, "the same at every touch, so calibration has it; the count of cards does not go wrong")

    print()
    for way_, what_, v_, why_ in ST_MOVES:
        print(f"T-0358 {way_:<5}{v_:5.1f} mm/s  {what_}: {why_}")
    print(f"T-0358 the motor and screw look like {sum(ST_TURN.values()):.1f} kg at the nut (rotor {ST_TURN['rotor']:.1f}) beside the {LCUR.MASS} kg they lift")
    for name, value, limit, verdict, note in rows[_rows_0358:]:
        print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))

# ---- T-0417: the reach's home switch: where it stands, what presses it, what stops a head that runs on ----------------
# On the root block, never on the beam: the beam slides under its screws when the belt is tightened (C9 item 2), the block does not, so the
# zero stays where it was set. The D2F stands on edge beside the flat on the tower side, in front of the lift's home switch: hinge up, lever
# toward the head. A low striker on the head's plate runs under the case and pushes the lever's tip SIDEWAYS up a 45 degree ramp onto a flat:
# however far the head runs on, the lever goes no further than the flat. Frame: x from the mast, y in the bin frame, z from b; the
# striker (YH_ST_*) in the head's own frame, from the cup.
_rows_0417 = len(rows)
YH_CUP = P.REAR_ROW_Y_BIN_MM + P.REACH_HOME_TO_REAR_ROW_MM            # 155.5: the cup at the reach's zero
YH_LUG_Y = YH_CUP + CL_Y[1]                                          # 175.0: the belt clamp's rear face there, level with the plate's rear edge
YH_GAUGE = 1.5                  # mm the switch's own 1.5 mm hex key, held between that face and the nose while the switch is set; so also the room past the trip
YH_NOSE_Y = YH_LUG_Y + YH_GAUGE                                      # 176.5: the hard stop, a nose on the root's left column
YH_NOSE_X = (2.2, 5.6)          # mm [assumed design value] beside the front nut's slot (to x 1.8), 0.5 short of the belt's back
YH_NOSE_Z = (0.5, 8.3)          # mm [assumed design value] over the plate, under the flat
YH_TRIP_X = -18.85              # mm [assumed design value] the lever's tip A at the trip
YH_OVER = 0.28                  # mm [assumed design value] the striker's flat past the trip: about half of OT min
YH_TOP_Z = 14.8                 # mm [assumed design value] the case's upper (hinge) end, inside the 15 mm band
YH_CASE_Y = (168.7, 168.7 + SW[2])                                   # 168.7 to 174.5: in front of the web
YH_WEB_Y = (YH_CASE_Y[1], YH_CASE_Y[1] + WEB_T)                      # to 177.5
YH_SLOT = 1.8                   # mm the two holes are slotted this far either way along x, as the X home switch's
YH_NUT_DEEP = 1.0               # mm the nuts sink into the web's back, so M2 x 10 reaches through them
YH_ST_Z = (0.0, 1.6)            # mm [assumed design value] the striker on the head's plate
YH_ST_BACK = 19.35              # mm the ramp's low end behind the cup; the plate ends at 19.5
YH_ST_FRONT = 12.4              # mm [assumed design value] the flat's front end
YH_ST_INNER = -15.0             # mm [assumed design value] the striker's inner side: the cup switch's wire hole starts at -14.3
YH_PLAY_Z = 0.2                 # mm [assumed] M2 in 2.4 mm slots: the switch up or down
YH_LOCAL = 0.05                 # mm [assumed] ramp against flat, two faces 1 mm apart in one print
YH_YAW = 0.10                   # mm [assumed] the head to a side of where it was when the switch was set: carriage play, the beam squared again after tightening (C9)
YH_PRINT = 0.2                  # mm [assumed] the nose, and the clamp's rear face, each

YH_DATUM_X = YH_TRIP_X - SW_OP                                       # -25.65: the holes' line for a switch at the nominal OP
YH_A_Z = YH_TOP_Z - SW_A                                             # 0.85: the lever's tip A
YH_CASE_Z = (YH_TOP_Z - SW[0], YH_TOP_Z)                             # 2.0 to 14.8
YH_HOLES_Z = (YH_TOP_Z - (SW[0] + 6.5) / 2, YH_TOP_Z - (SW[0] - 6.5) / 2)   # 5.15 and 11.65
YH_LEVER_Y = (sum(YH_CASE_Y) / 2 - SW_LEVER_W / 2, sum(YH_CASE_Y) / 2 + SW_LEVER_W / 2)    # 170.1 to 173.1
YH_ST_TRIP = YH_LEVER_Y[0] - YH_CUP                                  # 14.6: the ramp's point that is under the lever's front edge at the trip
YH_ST_FLAT_X = YH_TRIP_X - YH_OVER                                   # -19.13
YH_ST_FLAT_Y = YH_ST_TRIP - YH_OVER                                  # 14.32: where the ramp meets the flat, 45 degrees
YH_ST_LOW_X = YH_TRIP_X + YH_ST_BACK - YH_ST_TRIP                    # -14.1: the ramp's low end

yh_sec = re.search(r"^\[stepper_y\]\n(.*?)(?=^\[)", _ht.MACHINE_CFG.read_text(), re.M | re.S).group(1)
yh_speed, yh_turn = (float(re.search(rf"^{key}:\s*([\d.]+)", yh_sec, re.M).group(1)) for key in ("homing_speed", "rotation_distance"))   # 40 mm/s, 32 mm [read from machine.cfg]
yh_run = (yh_speed * (1 / (3200 / yh_turn * yh_speed) + (_ht.SAMPLES - 1) * _ht.SAMPLE_S + _ht.BOUNCE_S) + _ht.RANGES["rotor_steps"][1] * yh_turn / 200
          + yh_speed / (2 * math.pi * _ht.RANGES["mode_hz"][0]))
check("T-0417 reach home: the head's run past the trip on a lever pressed straight on, at the homing speed (mm)", yh_run, SW_OT, yh_run > SW_OT,
      f"does NOT hold: {yh_speed:g} mm/s from machine.cfg, counted as for the X home. Reason the lever is pushed sideways, by a ramp that ends", down=True)
yh_err = XH_SET_TOL + YH_LOCAL + YH_YAW
check("T-0417 reach home: the lever pushed past its trip, at most, however far the head runs (mm)", YH_OVER + yh_err, SW_OT, YH_OVER + yh_err <= SW_OT,
      f"{YH_OVER} and the setting {XH_SET_TOL}, the print {YH_LOCAL}, the head to a side {YH_YAW}")
check("T-0417 reach home: the same at least: the switch trips on the ramp, before the flat (mm)", YH_OVER - yh_err, 0.0, YH_OVER - yh_err >= 0.02)
check("T-0417 reach home: trip to the hard stop, against the head's run (mm)", YH_GAUGE, yh_run, YH_GAUGE >= yh_run + 0.2, "so homing never ends on the stop while the switch works")
check("T-0417 reach home: at the hard stop the flat is still in front of the lever's front edge (mm)", YH_LEVER_Y[0] - (YH_CUP + YH_GAUGE + YH_ST_FRONT), 0.3,
      YH_LEVER_Y[0] - (YH_CUP + YH_GAUGE + YH_ST_FRONT) >= 0.3)
yh_rest = YH_DATUM_X + SW_OP_TOL + SW_FP                              # -14.15: A at rest, the switch with the least OP set in place, at the sheet's FP max.
check("T-0417 reach home: the ramp's low end is past the lever's tip at rest, the worst switch the sheet allows (mm)", YH_ST_LOW_X - yh_rest, 0.0, YH_ST_LOW_X - yh_rest >= 0.0,
      "or the striker would meet the lever's edge instead of its face")
check("T-0417 reach home: slots take the operating point's spread (mm either way)", SW_OP_TOL + XH_SET_TOL + YH_PRINT, YH_SLOT, SW_OP_TOL + XH_SET_TOL + YH_PRINT <= YH_SLOT + 1e-9)
check("T-0417 reach home: the striker passes under the case, the switch at its lowest (mm)", YH_CASE_Z[0] - YH_PLAY_Z - YH_ST_Z[1], 0.1, YH_CASE_Z[0] - YH_PLAY_Z - YH_ST_Z[1] >= 0.1)
check("T-0417 reach home: the lever's tip over the head's plate, the switch at its lowest (mm)", YH_A_Z - YH_PLAY_Z, 0.5, YH_A_Z - YH_PLAY_Z >= 0.5)
check("T-0417 reach home: and under the striker's top, the switch at its highest (mm)", YH_ST_Z[1] - (YH_A_Z + YH_PLAY_Z), 0.3, YH_ST_Z[1] - (YH_A_Z + YH_PLAY_Z) >= 0.3)
yh_hinge_z = YH_TOP_Z - SW_HINGE_IN
yh_at = lambda z: (YH_DATUM_X + SW_OP_TOL + SW_TOP + SW_HINGE_UP) + (SW_FP - SW_TOP - SW_HINGE_UP) * (yh_hinge_z - z) / SW_LEVER_L + SW_LEVER_T   # noqa: E731  the lever's face at z, at rest, worst switch
check("T-0417 reach home: the lever at rest clear of the beam's edge, the worst switch (mm)", -FLAT_HALF - yh_at(under_flat), 0.15, -FLAT_HALF - yh_at(under_flat) >= 0.15, "the beam moves only along itself")
yh_front = RAIL_X - RG_BLOCK_W / 2
check("T-0417 reach home: the lever at rest beside the carriage (mm)", yh_front - yh_rest - SW_LEVER_T, 0.5, yh_front - yh_rest - SW_LEVER_T >= 0.5)
check("T-0417 reach home: the web's nuts in front of the Z home lever's tip (mm)", ZH_A_Y - (YH_WEB_Y[1] - YH_NUT_DEEP + 1.6), 1.0, ZH_A_Y - (YH_WEB_Y[1] - YH_NUT_DEEP + 1.6) >= 1.0)
yh_grip = SW[2] + WEB_T - YH_NUT_DEEP + 1.6
check("T-0417 reach home: M2 x 10 past its nut (mm)", 10.0 - yh_grip, 0.3, 10.0 - yh_grip >= 0.3, "F-008 and F-009, as the other D2Fs")
yh_side = SW_OF_MAX * math.tan(math.radians(45) + math.atan(0.3))
yh_mpa = 6 * yh_side * SW_LEVER_L / (SW_LEVER_T * SW_LEVER_W ** 2)
check("T-0417 reach home: the ramp's push across the lever: bending on edge at its hinge (MPa)", yh_mpa, 200.0, yh_mpa <= 200.0, f"{yh_side:.2f} N, friction 0.3 [assumed]; annealed stainless yields over 200 [assumed]")
yh_stall = R11_NM / (PULLEY_PITCH_R / 1000.0)
yh_nose_mm2 = (min(YH_NOSE_X[1], CL_LUG_X[1]) - max(YH_NOSE_X[0], CL_LUG_X[0])) * (YH_NOSE_Z[1] - YH_NOSE_Z[0])
check("T-0417 hard stop: the reach motor's stall on the clamp's end (MPa)", yh_stall / yh_nose_mm2, PRINT_MPA, yh_stall / yh_nose_mm2 <= PRINT_MPA, f"{yh_stall:.0f} N at the full holding torque on {yh_nose_mm2:.1f} mm2")
check("T-0417 hard stop: the nose beside the belt (mm)", x_in - BELT_T / 2 - YH_NOSE_X[1], 0.4, x_in - BELT_T / 2 - YH_NOSE_X[1] >= 0.4)
yh_off_rail = (YH_CUP + YH_GAUGE + 2 * YH_PRINT + RG_BLOCK_L / 2) - (rail_y0 + 150.0)
check("T-0417 hard stop: the carriage's rear end past the rail's, head on the stop, beam as drawn (mm)", yh_off_rail, 4.0, yh_off_rail <= 4.0,
      "4: its plastic end cap; its balls stay on the rail [assumed: the steel body is about 9 shorter than the carriage]. Without the nose the clamp ran 5 mm on")
yh_zero = XH_SET_TOL + 2 * YH_PRINT
check("T-0417 reach home: the zero off its drawn place, as built (mm)", yh_zero, 1.0, yh_zero <= 1.0,
      "a fixed offset, which calibration takes up [assumed limit]; tightening the belt adds nothing but the head's shift to a side")
print()
for name, value, limit, verdict, note in rows[_rows_0417:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
print(f"reach home switch: D2F on edge, hinge up, lever toward the head, its holes' line x {YH_DATUM_X:.2f} +-{YH_SLOT}, z b + {YH_HOLES_Z[0]:.2f} and {YH_HOLES_Z[1]:.2f}; case y {YH_CASE_Y[0]:.1f} to {YH_CASE_Y[1]:.1f}, "
      f"z b + {YH_CASE_Z[0]:.1f} to {YH_CASE_Z[1]:.1f}; tip A b + {YH_A_Z:.2f}, trips at x {YH_TRIP_X}. Striker on the plate: flat x {YH_ST_FLAT_X:.2f}, ramp y cup + {YH_ST_FLAT_Y:.2f} to {YH_ST_BACK}, low end x {YH_ST_LOW_X:.2f}. "
      f"Runs on {yh_run:.2f} at {yh_speed:g} mm/s; hard stop y {YH_NOSE_Y} against the clamp, {YH_GAUGE} past the trip")

# ---- T-0372: how far the screws go into the three bought motors ----------------------------------------------------------
# A screw that reaches the bottom of its hole feels tight and clamps nothing; one that takes under two turns strips the motor's
# soft end plate. Most: the longest screw through the thinnest plate, against the least depth the sheet allows. Least: the other
# way round. No sheet gives a most depth ("MIN" only), and a deeper hole takes no thread from a screw that does not fill it.
_rows_0372 = len(rows)
MS_HOLE = {"reach": 4.0,        # mm the least depth of thread. Reach, 11HS20-0674S [verified: https://www.skysmotor.co.uk/images/upload/File/11HS20-0674S.pdf, 2026-12-24, by T-0391], a reseller's copy read by OCR
           "track": 4.5,        # 17HS15-1504S1, "4-M3 DEPTH 4.5MIN" [verified: https://files.omc-stepperonline.com/17HS15-1504S1_Full_Datasheet.pdf, 2026-12-27]
           "lift": 4.5}         # 17HS19-2004S1, the same words [verified: https://static.maritex.eu/file/display/5sXxpHH1SP-JwnhJEZ0lhfX-xdYKZRi3/17HS19-2004S1_Full_Datasheet.pdf, 2026-12-27]
MS_LEN_TOL = {6: 0.24, 8: 0.29, 10: 0.29}    # mm either way, ISO 4762's lengths [verified: https://id.misumi-ec.com/pdf/tech/mech/p2847.pdf, 2026-12-27, "6 5.76 6.24", "8 7.71 8.29"]; 10, and the countersunk ones, taken alike [assumed]
MS_PLATE_TOL = 0.2              # mm [assumed] a printed plate under the head thicker or thinner than drawn: one layer
MS_TURNS = 2.0                  # turns [T-0372's criterion]
MS_THREAD_MPA = 60.0            # MPa [assumed] shear a cast end plate's thread takes, low for any aluminium or zinc casting
_tm = cad_part("track_motor_mount.py")[1]
_tm_plate = cad_part("retriever_envelope.py")[1]["TM_MOUNT_DEPTH"] - _tm["M3_HEAD_H"]      # 4.8: 8 mm of plate less the counterbore
MS = {"reach, front pair (M2.5 x 6, socket head)": ("reach", 6, MOUNT_T, 0.0, 2.5, 0.45),                          # F-019
      "reach, back pair (M2.5 x 6, countersunk)": ("reach", 6, MOUNT_T, CSK_CLEAR / 2, 2.5, 0.45),    # the wider cone lets the head sink by half of what it is wider
      "track (M3 x 8)": ("track", 8, _tm_plate, 0.0, 3.0, 0.5),
      "lift (M3 x 10, on its washer)": ("lift", 10, SHELF_T + PLATE_WASHER_T, 0.0, 3.0, 0.5)}


def screw_in(length, plate, sink):
    """mm of screw past the motor's face: least and most. The sink is only counted where it hurts."""
    tol = MS_LEN_TOL[length] + MS_PLATE_TOL
    return length - plate - tol, length - plate + sink + tol


for who, (mot, length, plate, sink, d, pitch) in MS.items():
    lo, hi = screw_in(length, plate, sink)
    check(f"T-0372 {who}: the most it goes in, against the hole's least depth (mm)", hi, MS_HOLE[mot], hi <= MS_HOLE[mot] + 1e-9, f"{length - plate + sink:.2f} as drawn")
    check(f"T-0372 {who}: turns it holds by at the least", lo / pitch, MS_TURNS, lo / pitch >= MS_TURNS, f"{lo:.2f} mm; {(length - plate) / pitch:.1f} turns as drawn; the tip's own chamfer, about a turn, not taken off")
# what the reach motor's screws carry: both strands of the belt, over the face, tip the motor on the mount's underside
ms_pull = 2 * BT_RANGE[1] * (belt_z - R11_FACE) / R11_HOLE / 2      # N a screw, the two on the far side
ms_hold = math.pi * 2.5 * (screw_in(6, MOUNT_T, 0.0)[0] - 0.45) / 2 * MS_THREAD_MPA      # its full turns only, half the cylinder
check("T-0372 reach's M2.5 x 6, shortest and without the tip's turn: the thread's hold over the belt's pull (x)", ms_hold / ms_pull, 5.0, ms_hold / ms_pull >= 5.0,
      f"{ms_hold:.0f} N against {ms_pull:.0f} at the belt's most tension")
check("T-0372 the same over the preload of a screw driven as gently as the flange's (x)", ms_hold / preload, 2.0, ms_hold / preload >= 2.0,
      f"{M25_TIGHTEN_NMM:.0f} N mm, {preload:.0f} N: the driver pinched by its bare shank (T-0374); a full grip strips it")
for who, sink in (("socket head", 0.0), ("countersunk", CSK_CLEAR / 2)):
    _c8 = screw_in(8, MOUNT_T, sink)[1]
    check(f"T-0372 the reach's {who} pair 8 mm long instead: the most it goes in (mm)", _c8, MS_HOLE["reach"] - 0.1, _c8 > MS_HOLE["reach"] - 0.1,
          "does NOT leave 0.1 mm at the worst" + ("; the head sinks in its wide cone" if sink else "") + ". Reason all four stay 6", down=True)

print()
for name, value, limit, verdict, note in rows[_rows_0372:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))

# ---- T-0486: the side load on the track motor's shaft when the cart jams -------------------------------------------------
# The rack pushes the pinion along the wall by the motor's force and away from the curb by the teeth's slope: the shaft feels both. The
# motor's sheet allows 21 N at 20 mm of shaft. The pinion sits a little nearer the motor, where the same bearings take a little more.
_rows_0486 = len(rows)
TR_SHEET_N, TR_SHEET_AT = 21.0, 20.0    # N, mm: "DYNAMIC RADIAL LOAD @ SHAFT LENGTH 20mm: 21N MAX" [verified: https://files.omc-stepperonline.com/17HS15-1504S1_Full_Datasheet.pdf, 2026-12-27, by T-0372]; from the mounting face [assumed]
TR_OTHER = ((16.5, 30.0), (24.0, 21.0)) # mm, N: another maker's size 17 with a 5 mm shaft, "20,000 Hour L10 Bearing Life" [verified: https://logicbus.com.mx/pdf/276/Stepper-Motor-Life-data-110817.pdf, 2026-12-29]
TR_OTHER_H = 20000.0                    # h [verified: same]
TR_STATIC_N = 660.0                     # N a 625 bearing's static rating, the lower of two [verified: https://kramp.com/shop-us/en/p/deep-groove-ball-bearing-5x16x5mm-ina-fag--625, 2026-12-29; RS 0146094 gives 670]; that the motor has a 625 is [assumed]
TR_SPAN = 20.0                          # mm [assumed] least distance between the motor's two bearings; its body is 39
TR_YIELD = 350.0                        # MPa [assumed] the shaft's yield: a plain medium-carbon steel; no sheet names the steel
_tm_pin = [_tm["FACE_Z"] - z for z in _tm["PIN_TEETH_Z"]]           # 23 and 13 mm: the teeth's far and near end from the motor's face, as cad draws them
tr_at, tr_far = sum(_tm_pin) / 2, max(_tm_pin)                      # 18, 23
_khk = cad_part("../bought/khk_ss1_20a.py")[1]
tr_r = _khk["PITCH_D"] / 2                                          # 10 mm, the bought pinion as drawn
tr_slope = 1 / math.cos(math.radians(PRESSURE_DEG))                 # 1.064


def tr_allow(at):
    """N the sheet's 21 N at 20 mm comes to at `at` mm, for the same load on the front bearing. The bearings' distance is taken as the
    whole body's length, more than it can be: so the gain from sitting nearer the motor is the least it can be."""
    return TR_SHEET_N * (TR_SHEET_AT + TM_LEN) / (at + TM_LEN)


def tr_push(asked_a, peak=False):
    """N at the pitch line at a stall for a current asked of Klipper. The rated current read as RMS, or (peak) as a peak: 1.41 times more."""
    amp = LCUR.klipper_choice(asked_a)[0] * (math.sqrt(2) if peak else 1.0)
    return TM_NM * min(1.0, amp / TM_AMP) / (tr_r / 1000.0)


TRACK_RUN_A, TRACK_HOLD_A = (pin_file_run_a(PIN_FILE.read_text(encoding="utf-8"), "stepper_x", k) for k in ("run_current", "hold_current"))     # 0.8, 0.4 [read from the pin file]
tr_lim = tr_allow(tr_at)                                            # 21.7
tr_jam, tr_jam_hi = (tr_push(TRACK_RUN_A, p) * tr_slope for p in (False, True))     # 25.4, 35.9 [derived from assumed]
(_x1, _f1), (_x2, _f2) = TR_OTHER
tr_other = _f1 + (_f2 - _f1) * (tr_at - _x1) / (_x2 - _x1)          # 28.2, on the line between its two points
check("T-0486 track motor's shaft, cart jammed at run current: side load against its sheet's (N)", tr_jam, tr_lim, tr_jam > tr_lim,
      f"does NOT hold: {tr_push(TRACK_RUN_A):.1f} N along the wall at {TRACK_RUN_A:g} A, {tr_at:g} mm down the shaft; up to {tr_jam_hi:.1f} if the maker's current is a peak. Accepted: a jam lasts seconds and the figure is one for running", over=True)
check("T-0486 the same against another maker's figure for 20,000 h of running (N)", tr_jam, tr_other, tr_jam <= tr_other, "this row turns red if the run current is raised")
tr_work = need_x * tr_slope
check("T-0486 the same in service: speeding up, the drag added (N)", tr_work, tr_lim / 2, tr_work <= tr_lim / 2, f"{tr_lim / tr_work:.1f} times inside the sheet, {tr_allow(tr_far) / tr_work:.1f} with the load all at the teeth's far end")
tr_hold = tr_push(TRACK_HOLD_A, True) * tr_slope
check("T-0486 the same once the move has ended, held at hold current, at most (N)", tr_hold, tr_lim, tr_hold <= tr_lim, f"so the load over the sheet ends with the move, whoever clears the jam and when; {tr_push(TRACK_HOLD_A) * tr_slope:.1f} as rated")
_x_max = float(re.search(r"^position_max:\s*([\d.]+)", _x_sec, re.M).group(1))
tr_s = 1.5 * _x_max / XH_SPEED                                      # 33 s: Klipper drives a homing axis 1.5 times its range before it gives up [derived: the rule T-0466 measured on the lift with Klipper's own code]
tr_life = (tr_jam_hi / tr_other) ** 3 * tr_s / 3600 / TR_OTHER_H    # share of L10 life, load to the third power (ball bearings)
check("T-0486 the longest one command pushes at a jam: HOME that never finds its switch (s)", tr_s, 40.0, tr_s <= 40.0,
      f"[assumed limit]; then HOME fails and the service stops. A move to a pocket ends within {_x_max / MW_TRAVEL + 0.2:.1f} s. It uses 1 part in {1 / tr_life / 1e3:.0f} thousand of a bearing's life at {tr_jam_hi:.0f} N")

if __name__ == "__main__":
    # A jammed motor slips: 50 times a turn the rotor falls back across the backlash and is thrown at the teeth again. One mass (the
    # rotor, at the pitch line), a spring (teeth, mount, cart), the motor's pull toward where Klipper has told it to be; the cart stands.
    TR_J = 57.0                         # g cm2 the rotor [assumed]: the usual figure for a 39 mm size 17. From 27 to 68 the peak moves by a few percent
    TR_K = np.array([50.0, 150.0, 400.0, 1000.0])                       # N/mm [assumed] from a loose cart to little but the teeth and the shaft

    def tr_slip(top, speed, k, damp=ST_DAMP, dt=1e-5):
        """Largest force between the teeth (N), either flank, over ten slips."""
        m, cyc, v, k, gap = TR_J * 1e-7 / (tr_r / 1000) ** 2, PIN_T * RACK_PITCH / 50 / 1000, speed / 1000, k * 1000, BACKLASH_NOM / 1000
        x, u, most, c = np.zeros_like(k), np.full_like(k, v), np.zeros_like(k), 2 * damp * np.sqrt(k * m)
        for i in range(int(10 * cyc / v / dt)):
            f = np.where(x > 0, np.maximum(0, k * x + c * u), np.where(x < -gap, np.minimum(0, k * (x + gap) + c * u), 0))
            u = u + dt * (top * np.sin(2 * np.pi * (v * i * dt - x) / cyc) - f) / m
            x = x + dt * u
            most = np.maximum(most, np.abs(f))
        return most

    tr_pk = np.maximum(*(tr_slip(tr_push(TRACK_RUN_A, True), v, TR_K) for v in (XH_SPEED, MW_TRAVEL))) * tr_slope
    tr_front = tr_pk[-1] * (tr_at + TR_SPAN) / TR_SPAN
    check("T-0486 the blow at a slip: the motor's front bearing against its static rating (N)", tr_front, TR_STATIC_N, tr_front <= TR_STATIC_N,
          f"{tr_pk[0]:.0f} to {tr_pk[-1]:.0f} N at the teeth from the softest to the stiffest, {tr_jam_hi:.0f} steady: no dents")
    tr_mpa = max(tr_pk[-1] * tr_at / (math.pi / 32 * 5.0 ** 3), tr_pk[-1] * (tr_at - (TM_SHAFT - 15.0)) / (math.pi / 32 * 4.5 ** 3))
    check("T-0486 the same: the shaft's bending at the motor's face, or where its flat begins (MPa)", tr_mpa, TR_YIELD, tr_mpa <= TR_YIELD,
          f"{tr_mpa * tr_far / tr_at:.0f} if the teeth met at their far end only; {tr_jam_hi * tr_far / (math.pi / 32 * 5.0 ** 3):.0f} steady")

# ---- T-0515: the printed rack's teeth at that jam ----------------------------------------------------------------------
# One tooth takes it all, at its tip: with the axis opened for backlash little more than one pair is in mesh, and a print shares nothing one
# can count on. The base prints lying as it stands in the machine, so the teeth grow upward: every layer is a whole tooth outline, and the
# bending pulls ALONG the lines of each layer, not layer from layer. The tooth is thin enough to be all wall lines [assumed].
# The strengths are those of plain bars, so the stress carries what the rounded corner at the root adds (_rack.py ROOT_R, T-0561, T-0592), by the
# gear makers' formula. It is one for steel; an elastic model of this tooth gives about a quarter more again (lanes/mech/rack_root_fe.py), and notched
# printed PLA loses less than an elastic figure says (lanes/mech/findings/T-0592.md). So: about right, not a proof of breaking. TH-J2t tries it.
_rack = cad_part("_rack.py")[1]
RK_H = _rack["ADDENDUM"] + _rack["DEDENDUM"]                        # 2.25 mm tip to root, as cad draws it
RK_ROOT = _rack["THICKNESS"] + 2 * _rack["DEDENDUM"] * math.tan(math.radians(_rack["PRESSURE_DEG"]))   # 2.48 mm thick at the root
RK_FACE = PIN_FACE              # 10 mm: the pinion's width; the tooth is 13 tall, the rest is not counted
PLA_UTS = 40.0                  # MPa printed PLA pulled along its layers, the lowest of four makers' sheets (40 to 49.5) [verified: https://cdn.shopify.com/s/files/1/0380/5149/files/Raise3D-Premium_PLA_TDS_V5.1_EN.pdf, 2026-12-30]; that S-086 is as strong is [assumed]


RK_TAN = math.tan(math.radians(_rack["PRESSURE_DEG"]))
RK_TIP = _rack["THICKNESS"] / 2 - _rack["ADDENDUM"] * RK_TAN        # 0.42 mm half the tip's width: the push comes in at the flank, not on the middle line
RK_ARM = RK_H - RK_TIP * RK_TAN                                     # 2.10 mm up the middle line, where the push's own line crosses it


def rk_corner():
    """How many times the rounded corner raises the stress: Dolan and Broghamer's fit, as in AGMA 908-B89, H + (t/r)^L (t/h)^M [verified: signs and
    coefficients https://apps.dtic.mil/sti/pdfs/ADA303700.pdf, eq. 40-42, and https://ik.imagekit.io/agmamedia/gt/issues/0103x/rao.pdf, p. 26, 2026-12-31]"""
    phi = math.radians(_rack["PRESSURE_DEG"])
    return 0.331 - 0.436 * phi + (RK_ROOT / _rack["ROOT_R"]) ** (0.324 - 0.492 * phi) * (RK_ROOT / RK_ARM) ** (0.261 + 0.545 * phi)


def rk_mpa(along):
    """MPa on the pulled side of the root for `along` N along the wall at the tip: bending, less the press of the tooth's slope down the tooth, times
    the corner. Friction on the flank is left out (at 0.2 it moves this by about 7 % either way)."""
    return rk_corner() * (along * RK_ARM / (RK_FACE * RK_ROOT ** 2 / 6) - along * RK_TAN / (RK_FACE * RK_ROOT))


def pla_blows(n):
    """MPa printed PLA takes n times, nine bars of ten surviving: a tenth of its strength at 2 million, slope 5.5, on the cycle's highest stress
    [verified: https://eprints.whiterose.ac.uk/146276/1/3D-printed%20PLA_plain%20Fatigue_IJFatigue.pdf, section 4.3, 2026-12-30; tested from 400 cycles up]"""
    return min(PLA_UTS, 0.1 * PLA_UTS * (2e6 / n) ** (1 / 5.5))


rk_steady = rk_mpa(tr_push(TRACK_RUN_A, True))
check("T-0515 rack tooth, cart jammed: bending at the root under the steady push (MPa)", rk_steady, PRINT_MPA, rk_steady > PRINT_MPA,
      f"does NOT hold with the maker's current read as a peak, the higher; {rk_mpa(tr_push(TRACK_RUN_A)):.1f} as rated. The corner is {rk_corner():.2f} times of it. Limit: this file's for a load "
      f"that stays [assumed]; this one ends with the command, within {tr_s:.0f} s. Accepted until TH-J2t (T-0592)", over=True)
rk_hold = rk_mpa(tr_push(TRACK_HOLD_A, True))
check("T-0592 the same once the move has ended, at hold current, for as long as the jam stands (MPa)", rk_hold, PRINT_MPA, rk_hold <= PRINT_MPA, "the load that does stay")
# The hardest a blow can be: nothing gives but the tooth and the motor's shaft. The mount, the cart and whatever jams it all soften it.
G_STEEL, NU_PLA = 79_000.0, 0.35                                    # MPa, - [assumed] textbook
_ys = [RK_H * (i + 0.5) / 200 for i in range(200)]                  # from the tip down
_ts = [RK_ROOT - 2 * (RK_H - y) * math.tan(math.radians(_rack["PRESSURE_DEG"])) for y in _ys]
rk_soft = sum((y ** 2 / (E_PLA * RK_FACE * t ** 3 / 12) + 1.2 / (E_PLA / (2 * (1 + NU_PLA)) * RK_FACE * t)) * RK_H / 200 for y, t in zip(_ys, _ts))
_d4 = math.pi * 5.0 ** 4
sh_soft = tr_at ** 2 * (tr_at + TR_SPAN) / (3 * E_STEEL * _d4 / 64) + tr_r ** 2 * tr_at / (G_STEEL * _d4 / 32)     # bent between its bearings, and twisted
rk_k = 1 / (rk_soft + sh_soft)                                      # N/mm
rk_n = tr_s * XH_SPEED / (rot_dist_x / 50)                          # blows in one HOME that never finds its switch: one each 1.25 mm asked for

if __name__ == "__main__":
    def rk_blow(k, amps=TRACK_RUN_A):
        """MPa at the root at the worst blow, for each stiffness, at the slower and the faster of the two speeds a jam meets."""
        return rk_mpa(np.maximum(*(tr_slip(tr_push(amps, True), v, np.asarray(k, float)) for v in (XH_SPEED, MW_TRAVEL))))

    _ks = np.linspace(30.0, rk_k, 130)
    _bl = rk_blow(_ks)
    rk_worst, rk_lim = float(_bl.max()), pla_blows(rk_n)
    _soft = lambda lim: _ks[np.argmax(_bl > lim) - 1]               # N/mm the stiffest jam under a limit
    check("T-0515 rack tooth, the worst blow at a slip, once (MPa)", rk_worst, PLA_UTS, rk_worst > PLA_UTS,
          f"does NOT hold with nothing giving but tooth and shaft ({rk_k:.0f} N/mm). It holds up to about {_soft(PLA_UTS):.0f} N/mm. Accepted until TH-J2t (T-0592)", over=True)
    check("T-0515 the same, as often as one failed HOME slips (MPa)", rk_worst, rk_lim, rk_worst > rk_lim,
          f"does NOT hold: {rk_n:.0f} blows. It holds while the jammed cart gives, up to about {_soft(rk_lim):.0f} N/mm. "
          f"Accepted until B-006 step 4.12 tries it (TH-J2t). Less current is no cure: {float(rk_blow(_ks, 0.65).max()):.0f} MPa at 0.65 A", over=True)

print()
for name, value, limit, verdict, note in rows[_rows_0486:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))

# no row may say ok beside a note that says it is not (T-0607): give it its word, `down`, `known` or `over`
fails += [f"{r[0]} (prints ok beside: {r[4]})" for r in rows if r[3] == "ok" and re.search(r"\bdo(es)? NOT\b|cannot be done|runs OFF", r[4])]
if fails:
    sys.exit("section check FAILED: " + "; ".join(fails))
_over = [r[0] for r in rows if r[3] == "OVER"]
print(f"section check passed; {len(_over)} rows are OVER their limit and accepted for now: " + "; ".join(_over))
print(f"{sum(r[3] == 'TURNED DOWN' for r in rows)} rows record a way that was TURNED DOWN and still does not pass; "
      f"{sum(r[3] == 'KNOWN' for r in rows)} a limit passed in a KNOWN case, which the note names.")
