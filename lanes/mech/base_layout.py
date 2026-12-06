#!/usr/bin/env python3
"""Does everything that stands still in the base fit, and where does each part go? (T-0089)

    python3 lanes/mech/base_layout.py        prints the layout and every check; exits non-zero if any fails

ADR-0027 section 5 puts every wired part of the machine in the starter: the tower base and the bases under columns 1
and 2 (base 1, base 2). This script gives each part a body envelope and a keep-clear envelope round it (plugs, wire
bends, air), a position, and asserts:

  1. every keep-clear box lies inside the starter's bases, under the bins and inside its own base's walls;
  2. no two keep-clear boxes overlap;
  3. none enters a keep-out: the trough the cart, lift motor and mast foot sweep (ICD-01 section 6), the cable loop's
     floor lanes and bend (ADR-0027 section 4), the joint hardware along each facing side wall, the floor wire lane,
     the decks themselves;
  4. the Pi, where it is put, reaches the camera on its 150 mm cable and the screen on a 457 mm cable at every routing
     factor and screen height `lanes/elec/scripts/pi_reach.py` sweeps;
  5. heat (RK-11): the air between each warm part and the nearest PLA, against an [assumed] least gap.

Frame: ICD-01 bin frame. X along the wall from the first bin's left edge (tower base -120 to 0, base 1 0 to 216,
base 2 216 to 432); Y from the front of the pocket block (base front wall -3 to 0, rear wall 241 to 244); Z up from
the underside of the bottom bins (base underside -70, inside floor -67, base top 0).
Copied, not imported, from `cad/parts/bin_shell.py` (needs build123d) and `lanes/mech/section_check.py` (prints
everything): each constant carries its source. This is arithmetic on a layout, not a drawing; nothing is measured.
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "simulation" / "twin"))
sys.path.insert(0, str(ROOT / "lanes" / "elec" / "scripts"))
import params as P  # noqa: E402
import pi_reach as R  # noqa: E402

# --- the starter's bases (cad/parts/bin_shell.py build_base, finding T-0067) --------------------------------------
SHELL = P.ENCLOSURE_SHELL_MM                      # 3 mm walls and floor [assumed]
W = P.PITCH_X_MM * P.POCKET_COLS_PER_BLOCK        # 216 a base (and a bin) along the wall
TOWER = P.ENCLOSURE_TOWER_MM                      # 120
FLOOR_Z = -P.ENCLOSURE_BASE_MM + SHELL            # -67: inside floor
TOP_Z = 0.0                                       # the bins' underside
TOP_GAP = 2.0                                     # mm [assumed] least air under the bin floor (the bins are PLA)
Y_BACK = 241.0                                    # inner face of the rear wall [cad: bin_shell.py Y_BACK]
TROUGH_Y0 = 128.0                                 # front edge of the trough [cad: bin_shell.py TROUGH_Y0]
TROUGH_KEEP_Z = -64.0                             # nothing fixed behind y 128 above this (ICD-01 section 6) [derived there]
BASES = {                                         # name: (x of inner faces); the tower base's left wall is the outer wall
    "tower base": (-TOWER + SHELL, -SHELL),       # -117 to -3
    "base 1": (SHELL, W - SHELL),                 # 3 to 213
    "base 2": (W + SHELL, 2 * W - SHELL),         # 219 to 429
}
JOINT_RESERVE = 12.0      # mm [assumed design value] kept clear along every side wall that faces another base, in front of
                          # the trough: the bow-tie key ribs drawn today (x 3 to 9, y -2 to 12 and 108 to 122,
                          # bin_shell.py KEY_Y, KEY_L), ADR-0027's pins, latch and joint contacts, the wall notches
PORT = (40.0, 100.0, -30.0, -10.0)   # y0, y1, z0, z1 of the cable port in each facing side wall [cad: bin_shell.py PORT]
WIRE_LANE = (0.0, 6.0, FLOOR_Z, FLOOR_Z + 6.0)   # y0, y1, z0, z1: the floor along the front wall, for the 24 V pair, the X home
                          # pair and the tray wires through 10 x 6 mm floor notches at y 20 to 60 (ICD-02 section 7) [assumed]

# --- the cable loop (ADR-0027 section 4; lanes/mech/section_check.py, block T-0166) ---------------------------------
LANE_FIX_Y, LANE_MOVE_Y = (85.0, 100.0), (138.0, 153.0)   # [assumed design value] there
LOOP_TOP_Z = -50.0        # chain lies on the floor, 17 mm high (ADR-0027 section 4) [assumed]
LOOP_FIX_X, LOOP_R, CHAIN_LEN, LOOP_ARM_X, HOME_OVER = 425.0, 26.5, 600.0, 44.0, 3.0   # [section_check.py]
WELL_X = P.WELL_X_MM + P.PITCH_X_MM / 2           # -37: the mast at home, bin frame (twin X -73 plus half a pitch; ICD-01 section 1)
home_move = WELL_X - HOME_OVER + LOOP_ARM_X
bend_home = (LOOP_FIX_X + home_move + math.pi * LOOP_R - CHAIN_LEN) / 2
LOOP_X0 = bend_home - LOOP_R - 5.0                # the bend's outside at home, less 5 mm: the loop never comes further left

# --- the deck (ADR-0027 section 4: "electronics over y 85 to 128 stand on a deck 20 mm up") ------------------------
DECK_T = 2.0              # mm [assumed design value]
DECK_TOP = FLOOR_Z + 20.0 # -47: its top; its underside 1 mm over the loop's 17 mm
DECK_WALL = (83.0, 85.0)  # y of the wall that carries the deck's front edge, floor to deck, in base 1 and base 2 [assumed design value]
PI_SHELF = (15.0, 110.0, 60.0, DECK_WALL[0])      # base 1 only: the deck runs forward over the front compartment under the Pi
                          # (x0, x1, y0, y1), same height; under it the front compartment keeps z -67 to -49

GAP_PLA = {"board": 7.0, "pump": 5.0, "regulator": 2.0, "track motor": 3.0}   # mm [assumed] least air to PLA, RK-11

# --- the parts --------------------------------------------------------------------------------------------------
# name: (base, body size (x, y, z), body centre (x, y, z), keep-clear growth (-x, +x, -y, +y, -z, +z), size tag, why)
# Growth is the room for plugs, wire bends and air on each face; a face with a plug gets 15 to 40 mm.
PARTS = {
    "control board": ("base 2", (103.75, 70.25, 20.0), (356.0, 45.125, -50.0), (6, 6, 2.5, 2.5, 0, 15),
                      "103.75 x 70.25 [verified: https://manuals.plus/grobotronics/btt-skr-mini-e3-3d-printer-controller-board-manual, 2026-12-01, via ADR-0005]; 20 tall with headers [assumed]",
                      "front compartment, on four slotted PETG standoffs 7 mm tall (holes unread, T-0052); plugs enter from above"),
    "pump": ("base 2", (35.0, 70.0, 45.0), (262.5, 41.5, -39.5), (5, 5, 0.5, 2.5, 5, 5),
             "70 x 35 x 45 [assumed] (S-007, the seller states none; B-002 measures)",
             "front compartment, long side front to back, on four rubber feet; ports up"),
    "valve": ("base 2", (40.0, 22.0, 30.0), (315.0, 105.0, -32.0), (5, 5, 4, 4, 0, 5),
              "40 x 22 x 30 [assumed] (S-007)", "on the deck"),
    "tee": ("base 2", (37.0, 25.0, 10.0), (372.5, 105.0, -42.0), (4, 4, 2.5, 2.5, 0, 5),
            "37 x 25 x 10 [assumed] (S-014)", "on the deck, 34 mm from the loop's fixed end (x 425)"),
    "Raspberry Pi 4": ("base 1", (85.0, 56.0, 17.0), (60.0, 98.0, -36.5), (2.5, 0, 0, 0, 0, 0),
                       "85 x 56 x 17 [assumed] (S-001)",
                       "on the Pi shelf (the deck run forward), long side along X, rotation 0: USB end toward base 2, USB-C edge toward the front"),
    "Pi USB-A plug (board link)": ("base 1", (38.0, 38.0, 17.0), (121.5, 91.0, -36.5), (0, 0, 0, 0, 0, 0),
                                   "plug body and bend [assumed]", "the USB lead to the board leaves along X"),
    "Pi USB-C plug (power)": ("base 1", (14.0, 30.0, 10.0), (28.7, 55.0, -39.0), (2, 2, 0, 0, 0, 2),
                              "plug body and bend [assumed]; socket 11.2 mm from the SD end [assumed, Pi 4 drawing not read as text]",
                              "the cord runs forward and left to the tower base's left wall"),
    "Pi GPIO plugs (I2C, trays)": ("base 1", (52.0, 8.0, 18.0), (58.0, 122.0, -19.0), (0, 0, 0, 0, 0, 0),
                                   "40-pin header 51 x 5 [assumed]; jumper plugs 10 tall [assumed]", "wires leave forward, never behind y 128"),
    "vacuum sensor": ("base 1", (17.8, 16.7, 7.5), (162.5, 107.5, -43.25), (3.6, 3.6, 4.2, 4.2, 0, 4.5),
                      "17.8 x 16.7 x 7.5 [verified: https://www.adafruit.com/products/3965, 2026-12-04, via demo/components.json]",
                      "on base 1's deck, 60 mm from the Pi's I2C pins; tube from the tee through the side-wall ports"),
    "light regulator": ("base 1", (25.0, 25.0, 10.0), (137.5, 27.5, -60.0), (5, 5, 5, 5, 2, 5),
                        "25 x 25 x 10 [assumed]; not chosen (T-0052)", "front compartment floor, on 2 mm feet"),
    "24 V jack": ("tower base", (38.0, 14.0, 12.0), (-98.0, 30.0, -45.0), (0, 2, 3, 3, 1.5, 1.5),
                  "14 x 38 x 12 body [assumed]; barrel 2.5 x 5.5 [verified: https://parts-express.com/2.5-x-5.5mm-Power-Jack-to-Screw-Terminals-335-373, 2026-12-04, via components.json]",
                  "through the tower base's left (outer) wall, barrel out; screw terminals inside (ICD-02 section 7)"),
    "Pi power cord entry": ("tower base", (8.0, 8.0, 6.0), (-113.0, 52.0, -45.0), (0, 0, 0, 0, 0, 0),
                            "cord grommet 8 x 6 [assumed]", "beside the jack in the same wall: both cords leave at one place"),
}
LIMIT_TOP = TOP_Z - TOP_GAP
PLA_FLOOR = FLOOR_Z

rows, fails = [], []


def check(name, value, limit, ok, note=""):
    rows.append((name, value, limit, "ok" if ok else "FAIL", note))
    if not ok:
        fails.append(name)


def box_of(size, centre, grow=(0, 0, 0, 0, 0, 0)):
    (sx, sy, sz), (cx, cy, cz) = size, centre
    return (cx - sx / 2 - grow[0], cx + sx / 2 + grow[1], cy - sy / 2 - grow[2], cy + sy / 2 + grow[3],
            cz - sz / 2 - grow[4], cz + sz / 2 + grow[5])


def overlap(a, b):
    """Depth of overlap of two boxes (0 if they only touch or are apart)."""
    d = [min(a[2 * i + 1], b[2 * i + 1]) - max(a[2 * i], b[2 * i]) for i in range(3)]
    return min(d) if min(d) > 1e-9 else 0.0


bodies = {n: box_of(p[1], p[2]) for n, p in PARTS.items()}
clear = {n: box_of(p[1], p[2], p[3]) for n, p in PARTS.items()}

# keep-outs: everything a fixed part may not enter
KEEP = {
    "trough (cart, lift motor, mast foot, rail, rack)": (BASES["tower base"][0], BASES["base 2"][1], TROUGH_Y0, Y_BACK, TROUGH_KEEP_Z, TOP_Z),
    "trough floor (rail saddles, rack curb, loop's moving lane)": (BASES["tower base"][0], BASES["base 2"][1], TROUGH_Y0, Y_BACK, FLOOR_Z, TROUGH_KEEP_Z),
    "cable loop: lanes and bend, 17 mm on the floor": (LOOP_X0, BASES["base 2"][1], LANE_FIX_Y[0], LANE_MOVE_Y[1], FLOOR_Z, LOOP_TOP_Z),
    "floor wire lane along the front wall": (BASES["tower base"][0], BASES["base 2"][1], *WIRE_LANE),
    "X home pair's floor channel along the tower base's left wall": (BASES["tower base"][0], BASES["tower base"][0] + 3.0, 0.0, Y_BACK, FLOOR_Z, FLOOR_Z + 3.0),
    "deck wall, base 1": (BASES["base 1"][0], BASES["base 1"][1], *DECK_WALL, FLOOR_Z, DECK_TOP),
    "deck wall, base 2": (BASES["base 2"][0], BASES["base 2"][1], *DECK_WALL, FLOOR_Z, DECK_TOP),
    "deck, base 1": (BASES["base 1"][0], BASES["base 1"][1], DECK_WALL[1], TROUGH_Y0, DECK_TOP - DECK_T, DECK_TOP),
    "deck, base 2": (BASES["base 2"][0], BASES["base 2"][1], DECK_WALL[1], TROUGH_Y0, DECK_TOP - DECK_T, DECK_TOP),
    "Pi shelf, base 1": (PI_SHELF[0], PI_SHELF[1], PI_SHELF[2], PI_SHELF[3], DECK_TOP - DECK_T, DECK_TOP),
}
for side, (x0, x1) in BASES.items():
    faces = [x1] if side == "tower base" else [x0, x1]          # the tower base's left wall faces nothing
    for xf in faces:
        a, b = (xf, xf + JOINT_RESERVE) if xf == x0 else (xf - JOINT_RESERVE, xf)
        KEEP[f"joint hardware, {side} at x {xf:.0f}"] = (a, b, 0.0, TROUGH_Y0, FLOOR_Z, TOP_Z)

# 1. inside the starter, in its own base, under the bins
for n, (base, *_rest) in PARTS.items():
    c = clear[n]
    x0, x1 = BASES[base]
    x0w = x0 - (SHELL if n in ("24 V jack", "Pi power cord entry") else 0.0)   # these two pass through the outer wall
    inside = c[0] >= x0w - 1e-9 and c[1] <= x1 + 1e-9 and c[2] >= 0.0 and c[3] <= Y_BACK and c[4] >= FLOOR_Z and c[5] <= LIMIT_TOP + 1e-9
    check(f"{n}: inside {base}, under the bins", min(c[0] - x0w, x1 - c[1], c[2], LIMIT_TOP - c[5], c[4] - FLOOR_Z), 0.0, inside,
          f"x {c[0]:.1f} to {c[1]:.1f}, y {c[2]:.1f} to {c[3]:.1f}, z {c[4]:.1f} to {c[5]:.1f}")

# 2. no two overlap
names = list(PARTS)
worst = (0.0, "")
for i, a in enumerate(names):
    for b in names[i + 1:]:
        o = overlap(clear[a], clear[b])
        if o > worst[0]:
            worst = (o, f"{a} / {b}")
check("no two keep-clear boxes overlap (deepest overlap, mm)", worst[0], 0.0, worst[0] == 0.0, worst[1] or f"{len(names)} parts, {len(names) * (len(names) - 1) // 2} pairs")

# 3. no keep-out entered
worst = (0.0, "")
for n in names:
    for k, kb in KEEP.items():
        o = overlap(clear[n], kb)
        if o > worst[0]:
            worst = (o, f"{n} in {k}")
check("no part enters a keep-out (deepest, mm)", worst[0], 0.0, worst[0] == 0.0, worst[1] or f"{len(KEEP)} keep-outs")
on_deck = [n for n in names if overlap(bodies[n], (BASES["base 1"][0], BASES["base 2"][1], DECK_WALL[1], TROUGH_Y0, FLOOR_Z, TOP_Z)) > 0
           and PARTS[n][0] != "tower base"]
for n in on_deck:
    check(f"{n}: stands on the deck or shelf, over the loop", bodies[n][4] - DECK_TOP, 0.0, bodies[n][4] >= DECK_TOP - 1e-9)
check("deck: its underside over the loop's 17 mm (mm)", DECK_TOP - DECK_T - LOOP_TOP_Z, 1.0, DECK_TOP - DECK_T - LOOP_TOP_Z >= 1.0 - 1e-9)
check("the loop's bend at home, less 5 mm, right of the X home channel (x)", LOOP_X0, BASES["tower base"][0] + 3.0,
      LOOP_X0 > BASES["tower base"][0] + 3.0, f"bend's outside at x {bend_home - LOOP_R:.1f} [section_check.py: -70.4]; the channel runs the whole depth left of it")
check("Pi shelf: the front compartment keeps room under it (mm)", DECK_TOP - DECK_T - FLOOR_Z, 15.0, DECK_TOP - DECK_T - FLOOR_Z >= 15.0,
      "for wires and a part up to 15 mm tall")

# 4. the Pi reaches the camera and the screen
pi = PARTS["Raspberry Pi 4"]
R.PI_Z = bodies["Raspberry Pi 4"][5]                # cables leave from its top face
cases = [(k, dz) for k in R.ROUTE_FACTORS for dz in R.DISPLAY_Z]
ok_cases = sum(R.fits(pi[2][0], pi[2][1], 0, 457.0, k, dz) for k, dz in cases)
check("Pi: camera (150 mm) and screen (457 mm) cables reach, cases of 9", ok_cases, len(cases), ok_cases == len(cases),
      f"centre ({pi[2][0]:.0f}, {pi[2][1]:.0f}), top face z {R.PI_Z:.1f}, rotation 0 [derived: lanes/elec/scripts/pi_reach.py, socket positions assumed there]")
in_box = 30.0 <= pi[2][0] <= 80.0 and 95.0 <= pi[2][1] <= 190.0
check("Pi: centre inside the box T-0142 found (X 30 to 80, Y 95 to 190)", pi[2][1], 95.0, in_box)
check("Pi: whole board in front of the trough (mm)", TROUGH_Y0 - bodies["Raspberry Pi 4"][3], 0.0, bodies["Raspberry Pi 4"][3] <= TROUGH_Y0)

# 5. heat against RK-11: air between a warm part's body and the nearest PLA
board_floor = bodies["control board"][4] - FLOOR_Z
check("RK-11: control board above the PLA floor (mm of air)", board_floor, GAP_PLA["board"], board_floor >= GAP_PLA["board"] - 1e-9,
      "drivers on top; standoffs and the board tray in PETG (cad's material rule, C-09)")
board_wall = min(bodies["control board"][0] - (BASES["base 2"][0]), BASES["base 2"][1] - bodies["control board"][1], bodies["control board"][2], DECK_WALL[0] - bodies["control board"][3])
check("RK-11: control board to the nearest PLA wall (mm of air)", board_wall, 2.0, board_wall >= 2.0, "the deck wall (y 83) is nearest; the drivers' heatsinks face up, 40 mm under the bin")
check("RK-11: control board top under the bin floor (mm of air)", TOP_Z - bodies["control board"][5], 30.0, TOP_Z - bodies["control board"][5] >= 30.0)
pump_air = min(bodies["pump"][4] - FLOOR_Z, bodies["pump"][2] - 0.0, DECK_WALL[0] - bodies["pump"][3], bodies["pump"][0] - (BASES["base 2"][0] + JOINT_RESERVE))
check("RK-11: pump to the nearest PLA (mm of air)", pump_air, GAP_PLA["pump"], pump_air >= GAP_PLA["pump"] - 1e-9,
      "on rubber feet [assumed 5 mm]; runs only while a card is held")
reg_air = bodies["light regulator"][4] - FLOOR_Z
check("RK-11: light regulator above the PLA floor (mm of air)", reg_air, GAP_PLA["regulator"], reg_air >= GAP_PLA["regulator"] - 1e-9, "a buck converter of a few watts [assumed]; not chosen")
TM_TOP = -3.0             # the track motor's top, 3 mm under the bin floor [section_check.py T-0166 block, TM_TOP_Z]
check("RK-11: riding track motor under the bin floor (mm of air)", TOP_Z - TM_TOP, GAP_PLA["track motor"], TOP_Z - TM_TOP >= GAP_PLA["track motor"],
      "the closest warm part to PLA in the machine: parks under bin 1. Needs Klipper's idle timeout and a run current under 1 A")

# the budget, against ADR-0027 section 5
floor_used = sum((c[1] - c[0]) * (c[3] - c[2]) for n, c in clear.items() if "plug" not in n and "entry" not in n) / 100.0
check("floor and deck used by the parts with their room (cm2); ADR-0027 budgeted 270 of 517", floor_used, 349.0 + 168.0, floor_used <= 349.0 + 168.0)

for name, value, limit, verdict, note in rows:
    print(f"{name:<86}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
print()
print("Layout (bin frame, body box; keep-clear box grows it by the plug and air room):")
for n, (base, size, centre, grow, tag, why) in PARTS.items():
    b = bodies[n]
    print(f"  {n:<28} {base:<10} centre ({centre[0]:7.2f}, {centre[1]:6.2f}, {centre[2]:6.2f})  x {b[0]:7.2f}..{b[1]:7.2f}  "
          f"y {b[2]:6.2f}..{b[3]:6.2f}  z {b[4]:6.2f}..{b[5]:6.2f}  {why}")
print(f"Deck: base 1 and base 2, y {DECK_WALL[1]:.0f} to {TROUGH_Y0:.0f}, top z {DECK_TOP:.0f}, {DECK_T:.0f} mm, on a wall at y {DECK_WALL[0]:.0f} to {DECK_WALL[1]:.0f}; "
      f"Pi shelf x {PI_SHELF[0]:.0f} to {PI_SHELF[1]:.0f}, y {PI_SHELF[2]:.0f} to {PI_SHELF[3]:.0f}, same height. Loop's bend at home: outside at x {bend_home - LOOP_R:.1f}")
if fails:
    sys.exit("base layout FAILED: " + "; ".join(fails))
print("base layout passed")
