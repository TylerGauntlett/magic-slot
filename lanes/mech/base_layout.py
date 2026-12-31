#!/usr/bin/env python3
"""Does everything that stands still in the starter's bases fit, and is each part where its source says? (T-0089, T-0186)

    python3 lanes/mech/base_layout.py        prints every check and the layout; exits non-zero if any fails

ADR-0027 section 5 puts every wired part of the machine in the starter: the tower base and the bases under columns 1
and 2 (base 1, base 2). cad draws the seats (T-0183). This script puts each bought part on its seat, with a keep-clear
envelope round it (plugs, wire bends, air), and asserts:

  0. the sources agree: cad's loop room and lanes with `section_check.py`'s, the seats with `demo/components.json`;
  1. every keep-clear box lies inside its own base, under the bins;
  2. no two keep-clear boxes overlap;
  3. none enters a keep-out: the trough the cart sweeps, the track rail's saddles and end stop, the cable loop's room,
     the decks, their walls, posts and ribs, the joint hardware, the floor wires (lane, jogs, notches), the tray wires,
     the screen's and the camera's flat cables;
  4. the wires' own routes pass what is drawn: the X home pair under the end stop, the jogs past the joint hardware;
  5. the X home switch, its bending stem and the stop post against the base, the cart and what the cart's plate must reach (T-0373);
  6. the Pi reaches the camera and the screen, by `lanes/elec/scripts/pi_reach.py`'s own rule (ICD-02 section 5);
  7. heat (RK-11): the air between each warm part and the nearest PLA, against an [assumed] least gap.

A row marked KNOWN is a conflict in another lane's drawing that this script found and reports but does not fail on; its
note says which. It turns to "ok" by itself when the drawing changes.

Nothing here is typed twice. Seats come from `cad/parts/bin_shell.py` (read with `ast`, so no build123d is needed), the
loop, the cart and the track motor from `lanes/mech/section_check.py` (run, its printing dropped), the Pi's sockets from
`pi_reach.py`. What is typed is what no drawing states: the bought parts' heights, the plugs, the room round a part.

Frame: ICD-01 bin frame. X along the wall from the first bin's left edge (tower base -120 to 0, base 1 0 to 216,
base 2 216 to 432); Y from the front of the pocket block (base front wall -3 to 0, rear wall 241 to 244); Z up from
the underside of the bottom bins (base underside -70, inside floor -67, base top 0). A base piece's own frame is
z + 70, and for the tower base x + 120. This is arithmetic on a layout, not a drawing; nothing is measured.
"""
import ast
import contextlib
import io
import json
import math
import re
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "simulation" / "twin"))
sys.path.insert(0, str(ROOT / "lanes" / "elec" / "scripts"))
import params as P  # noqa: E402
import pi_reach as R  # noqa: E402


def _run_section_check():
    """section_check.py's names, or its failure: a layout on constants that do not pass is worth nothing."""
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            return SimpleNamespace(**runpy.run_path(str(ROOT / "lanes" / "mech" / "section_check.py")))
        except SystemExit as exc:
            raise SystemExit(f"base layout: section_check.py does not pass, so its constants cannot be used: {exc}") from None


S = _run_section_check()


class Cad:
    """Module-level constants of a cad part, worked out from its source without importing it (it needs build123d)."""

    def __init__(self, path, names):
        self._path, self._known, self._src = path, dict(names), {}
        for node in ast.parse(path.read_text()).body:
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    for i, n in enumerate(t.elts if isinstance(t, ast.Tuple) else [t]):
                        if isinstance(n, ast.Name):
                            self._src[n.id] = (node.value, i if isinstance(t, ast.Tuple) else None)

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        if name not in self._known:
            if name not in self._src:
                raise KeyError(f"{name} is not a constant in {self._path}: re-read it here")
            node, i = self._src[name]
            scope = {n.id: getattr(self, n.id) for n in ast.walk(node)
                     if isinstance(n, ast.Name) and (n.id in self._known or n.id in self._src)}
            value = eval(compile(ast.Expression(node), str(self._path), "eval"), {"math": math, **scope})  # our own source
            self._known[name] = value if i is None else value[i]
        return self._known[name]


B = Cad(ROOT / "cad" / "parts" / "bin_shell.py", {"P": P, "_rack": SimpleNamespace(S=S), "_S": S})
SF = Cad(ROOT / "cad" / "parts" / "screen_frame.py", {"P": P, "PR": R})
CC = Cad(ROOT / "cad" / "parts" / "_camera_cable.py", {})
PS = Cad(ROOT / "cad" / "bought" / "pi_supply_15w.py", {})
RG = Cad(ROOT / "cad" / "bought" / "ddr15g5.py", {})
PH_W = Cad(ROOT / "cad" / "parts" / "photo_station.py", {}).CABLE_W
COMPONENTS = {c["id"]: c for c in json.loads((ROOT / "demo" / "components.json").read_text())["components"]}

# --- the starter's bases, as cad draws them -----------------------------------------------------------------------
SHELL, W, TOWER = B.SHELL, B.W, B.TOWER            # 3 walls and floor [assumed], 216 a base, 120 the tower [assumed: ADR-0016]
DZ = -B.BASE_H                                     # a base piece's z to the bin frame: -70 [assumed: ADR-0015]
FLOOR_Z = SHELL + DZ                               # -67: inside floor [derived]
TOP_Z = 0.0                                        # the bins' underside
TOP_GAP = 2.0                                      # mm [assumed] least air under the bin floor (the bins are PLA)
LIMIT_TOP = TOP_Z - TOP_GAP
Y_BACK, TROUGH_Y0 = B.Y_BACK, B.TROUGH_Y0          # 241, 128 [derived from assumed: cad]
TROUGH_KEEP_Z = S.MAST_FOOT_Z                      # -64: the cart's lowest sweep; nothing fixed behind y 128 above it (ICD-01 section 6)
BASES = {                                          # name: (x of inner faces); the tower base's left wall is the outer wall
    "tower base": (-TOWER + SHELL, -SHELL),        # -117 to -3
    "base 1": (SHELL, W - SHELL),                  # 3 to 213
    "base 2": (W + SHELL, 2 * W - SHELL),          # 219 to 429
}
STARTER = (BASES["tower base"][0], BASES["base 2"][1])
JOINT_RESERVE = B.FIT_RESERVE                      # 12 mm [assumed design value] along every wall that faces another base
DECK_TOP, DECK_UNDER = B.DECK_TOP + DZ, B.DECK_TOP - B.DECK_T + DZ    # -47, -49 [derived from assumed]
CHAIN_H = 17.4                                     # mm the chain lying on the floor, S-039's outside width (cad's drag_chain.py; held to it in part 0, T-0445)
LOOP_TOP_Z = FLOOR_Z + CHAIN_H                     # -49.6
LOOP_GAP = 1.0                                     # mm [assumed design value] kept beside the bend at home: cad draws it 1.04 off the stop post's foot (T-0445; was 5 beside a bend taken 4.6 further right, T-0393)
LOOP_X0 = S.loop_left - LOOP_GAP                   # -75.96: the bend's outside at homing's farthest, less that: the loop never comes further left

rows, fails, known = [], [], []


def check(name, value, limit, ok, note="", accept=None):
    """One row. `accept`: who owns a conflict this script may only report; the row is then KNOWN, not a FAIL."""
    verdict = "ok" if ok else "KNOWN" if accept else "FAIL"
    rows.append((name, value, limit, verdict, note if ok or not accept else f"{note}; {accept}"))
    if verdict == "FAIL":
        fails.append(name)
    elif verdict == "KNOWN":
        known.append(name)


def box_of(size, centre, grow=(0, 0, 0, 0, 0, 0)):
    (sx, sy, sz), (cx, cy, cz) = size, centre
    return (cx - sx / 2 - grow[0], cx + sx / 2 + grow[1], cy - sy / 2 - grow[2], cy + sy / 2 + grow[3],
            cz - sz / 2 - grow[4], cz + sz / 2 + grow[5])


def overlap(a, b):
    """Depth of overlap of two boxes (0 if they only touch or are apart)."""
    d = [min(a[2 * i + 1], b[2 * i + 1]) - max(a[2 * i], b[2 * i]) for i in range(3)]
    return min(d) if min(d) > 1e-9 else 0.0


def deepest(boxes, others):
    """(depth, "a in b") of the deepest overlap between two dicts of boxes."""
    return max(((overlap(a, b), f"{n} in {k}") for n, a in boxes.items() for k, b in others.items()), default=(0.0, ""))


# --- the Pi's sockets (all from the board's SD-card end, HDMI/USB-C edge = y 0) ---------------------------------------
# [verified: https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/
# RP-008343-DS-1-raspberry-pi-4-mechanical-drawing.pdf, 2026-12-23], sha256 a5c88057..., the picture CI rendered in run
# 47637578241 (elec-board.yml), read again by T-0186:
PI_USBC = (3.5 + 7.7, 3.2)        # x 11.2 ("3.5", "7.7"); socket "Z=3.2"
PI_GPIO = (3.5 + 29.0, 56.0 - 3.5, 8.5)   # centre (32.5, 52.5): on the upper holes' line ("29" each way), top "Z=8.5"
PI_USBA = (9.0, 27.0, 16.0)       # y of the two USB-A stacks' centres, "Z=16.0"
PI_ETH = (45.75, 13.5)            # y of the Ethernet jack's centre, "Z=13.5"
PI_OVER = 3.0                     # mm the jacks stand past the board's edge [derived: scaled off the same drawing, 43 px at 14.3 px/mm]
PI_UNDER = DECK_TOP + B.PI_STANDOFF[1]            # -45: the board's underside
PI_FACE = PI_UNDER + R.PCB_T                      # -43.5: its component side; PCB 1.5 [assumed]
PI_X0, PI_Y0 = R.PI_AT[0] - R.BOARD[0] / 2, R.PI_AT[1] - R.BOARD[1] / 2   # (17.5, 70): from cad's PI_HOLES


def seat(b, dx=0.0, dz=0.0):
    """((size), (centre)) of a box x0, x1, y0, y1, z0, z1."""
    return (b[1] - b[0], b[3] - b[2], b[5] - b[4]), ((b[0] + b[1]) / 2 + dx, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2 + dz)


def on(xy, height, z0):
    return seat((*xy[0], *xy[1], z0, z0 + height))


def middle(points, size, z0):
    (x0, x1), (y0, y1) = [(min(v), max(v)) for v in zip(*points)]
    return size, ((x0 + x1) / 2, (y0 + y1) / 2, z0 + size[2] / 2)


BOARD_SIZE = (103.75, 70.25, 20.0)
bx, by = B.BOARD_AT
_reg, _comb, _fuse = B.REG_BODY, B.LEVER_CELL, B.FUSE
SENSOR = (25.4, 25.4, 8.0)
REG_Z = (FLOOR_Z + B.REG_FEET, FLOOR_Z + B.REG_FEET + RG.WIDTH)
REG_WIRES_Y = (B.REG_BODY[2] + RG.STEP_1_AT, B.REG_SIDE[0])   # y 34.2 to 54.5: the terminal blocks' ends, behind the case's step and in front of cad's side stops
REG_WIRES_TAG = "10 mm of terminal room past the case's end [assumed]; the sheet does not show where in the end the wires go in"
PLUG, CORD_BEND = PS.PLUG, 13.0                   # mm the Pi supply's plug; room past its sleeve for the 4 mm cord to turn, about 2 1/2 cords inside the bend [assumed]
PUMP_FEET_H = 5.0                                 # mm rubber feet [assumed]


LEVER_TALL, LEVER_NAME = max((max(_comb[2], d), n) for n, (_, _, d) in B.LEVER_BODY.items())   # 18.8, 221-412: either type may stand in any cell
LEVER_TAG = (f"three cells for WAGO 221-412 or 221-413, each connector standing on end on its closed end, wires up: {LEVER_TALL} tall, the {LEVER_NAME}'s depth "
             f"[verified: the maker's two sheets, 2026-12-27, their addresses beside cad's LEVER_BODY (T-0478)] (the comb's own wall is {_comb[2]:g}); {B.LEVER_WIRE:g} above for the wires to turn over [assumed: cad LEVER_WIRE]")


def comb(which):
    """A comb with a connector standing on end in every cell: the comb's outline, as tall as the tallest connector (T-0484).
    That a connector fits its cell across and along, and is held by the wall, is cad's to check (`lever_checks()`)."""
    x0, y0, n, deck = B.LEVER_RACKS[which]
    cw, cd, _, t = _comb
    return on(((x0, x0 + n * (cw + t) + t), (y0, y0 + cd + 2 * t)), LEVER_TALL, DECK_TOP if deck else FLOOR_Z)


# --- the parts ----------------------------------------------------------------------------------------------------
# name: (base, body size, body centre, keep-clear growth (-x, +x, -y, +y, -z, +z), size tag, where)
# Growth is the room for plugs, wire bends and air on each face; every growth is an [assumed design value].
PARTS = {
    "control board": ("base 2", BOARD_SIZE, (bx + BOARD_SIZE[0] / 2, by + BOARD_SIZE[1] / 2, FLOOR_Z + B.BOARD_UNDER + BOARD_SIZE[2] / 2), (6, 2.5, 2.5, 2.5, 0, 15),
                      "103.75 x 70.25 [verified: ICD-02 section 7, the maker's SIZE drawing, T-0159]; 20 tall with headers [assumed]",
                      "front compartment, on the PETG tray's four standoffs at its outer holes (cad BOARD_AT, BOARD_HOLES); plugs enter from above"),
    "control board's far end": ("base 2", *seat((bx + BOARD_SIZE[0] + 2.5, bx + BOARD_SIZE[0] + 6.0, by - 2.5, B.DECK_POST_Y0["board"], FLOOR_Z + B.BOARD_UNDER, FLOOR_Z + B.BOARD_UNDER + 20.0)), (0, 0, 0, 0, 0, 15),
                                "6 of room [assumed], 2.5 of it beside the deck's post", "in front of the deck's third post (cad DECK_POSTS), which stands 2.6 off the board from y 68 back"),
    "pump": ("base 2", *middle(B.PUMP_FEET, (27.0, 61.0, 27.0), FLOOR_Z + PUMP_FEET_H), (5, 5, 0.5, 2.5, 5, 5),
             "27 x 61 x 27 [verified: https://shop12456.sfstatic.io/upload_dir/shop/slangepumper/catalogues/Kamoer-OEM-Catalogue-2025.pdf, 2026-12-29] p. 30: (S-007, KVP04; T-0534)",
             "front compartment, on four rubber feet in collars (cad PUMP_FEET)"),
    "valve": ("base 2", *middle([(x, y) for x in B.STRAPS[0][0] for y in B.STRAPS[0][1]], (22.2, 22.2, 39.6), DECK_TOP), (14, 14, 3.5, 3.5, 0, 5),
              "22.2 x 22.2 x 39.6 [verified: https://www.clippard.com/downloads/PDF_Documents/Clippard%20Full%20Line%20Catalog/Clippard%20Catalog%20by%20Section/electronic-valves.pdf, 2026-12-29] pp. 10, 16: (S-089, EV-3-24; T-0534)",
              "upright on the deck in the middle of cad's STRAPS place: a fitting left and right, the vent hole on top; its two screws come up through the deck (cad valve_screws())"),
    "tee": ("base 2", *on(B.STRAPS[1], 19.4, DECK_TOP + B.TEE_AXIS - 4.1), (4, 4, 2.5, 2.5, 0, 12), "30.6 x 8.2 x 19.4 [verified: https://docs.rs-online.com/35f3/A700000013284524.pdf, 2026-12-31] p. 120 (S-014, KQ2T04-00A; T-0558, T-0563), on a pad of 0.9; 12 over it for a tube turning at 10 [assumed]",
            "standing in its seat on the deck, a tie over each arm, the third mouth up (cad tee_seat(), tee_ties())"),
    "Raspberry Pi 4": ("base 1", (*R.BOARD, 17.0), (*R.PI_AT, PI_UNDER + 8.5), (2.5, 0, 0, 0, 0, 0.5),
                       "85 x 56 [verified: RP-008343]; 17 tall [assumed], 17.5 with the USB stacks' 16.0 over a 1.5 board",
                       "on the Pi shelf's four standoffs (cad PI_HOLES), rotation 0: USB end toward base 2, USB-C edge to the front"),
    "Pi USB-A plug (board link)": ("base 1", *seat((PI_X0 + R.BOARD[0], PI_X0 + R.BOARD[0] + 38.0, PI_Y0 + 2.0, PI_Y0 + 40.0, PI_UNDER, PI_UNDER + 17.0)), (0, 0, 0, 0, 0, 0.5),
                                   "plug and bend 38 long, across both stacks [assumed]; stacks at y 9 and 27 [verified: RP-008343]", "the USB lead to the board leaves along X"),
    "Pi Ethernet jack": ("base 1", *seat((PI_X0 + R.BOARD[0], PI_X0 + R.BOARD[0] + PI_OVER, PI_Y0 + 40.0, PI_Y0 + PI_ETH[0] + 8.0, PI_FACE, PI_FACE + PI_ETH[1])), (0, 0, 0, 0, 0, 0),
                         "3 past the edge [derived: RP-008343]; no cable in it (ADR-0013: Wi-Fi)", "stands past the board's USB end"),
    "Pi USB-C plug (power)": ("base 1", (PLUG[0], PLUG[2], PLUG[1]), (PI_X0 + PI_USBC[0], PI_Y0 - PLUG[2] / 2, PI_FACE + PI_USBC[1] / 2), (2, 2, CORD_BEND, 0, 1, 3),
                              f"plug 12 x 6.65, body 30 [verified: {PS.BRIEF}, 2026-12-30]; {CORD_BEND:.0f} more for the cord to bend [assumed]; socket 11.2 from the SD-card end, middle 1.6 over the board [verified: RP-008343]",
                              "the cord runs forward and left to the tower base's left wall"),
    "Pi GPIO plugs (I2C, trays)": ("base 1", *seat((PI_X0 + PI_GPIO[0] - 26.0, PI_X0 + PI_GPIO[0] + 26.0, PI_Y0 + PI_GPIO[1] - 4.0, PI_Y0 + PI_GPIO[1] + 4.0, PI_UNDER + 17.5, -10.0)), (0, 0, 0, 0, 0, 0),
                                   "header centred 32.5 from the SD-card end, 3.5 from the rear edge, top 8.5 up (z -35) [verified: RP-008343]; plugs and wire bend to z -10 [assumed]",
                                   "drawn from the top of the Pi's own box up; wires leave forward, never behind y 128"),
    "vacuum sensor": ("base 1", SENSOR, (*B.SENSOR_C, DECK_TOP + B.SENSOR_BOSS[1] + SENSOR[2] / 2), (6, 6, 2, 2, 2, 5),
                      "25.4 x 25.4 x 8 [assumed] (SparkFun SEN-16476, demo/components.json); Qwiic plugs 6 mm a side [assumed]",
                      "on two bosses on base 1's deck (cad SENSOR_C); tube from the tee through the side-wall ports"),
    "light regulator": ("base 1", *seat((*_reg, *REG_Z)), (2.5, 0.5, 0.5, 1, 2, 5),
                        f"DDR-15G-5, 90 x 58.4 x 17.5 over its DIN-rail feet [verified: {RG.SHEET}, 2026-12-30]; its spring tab stands 2.2 past the left end [scaled off the drawing]",
                        "front compartment floor, on two rails, printed face to the front (cad REG_BODY)"),
    "regulator's input wires": ("base 1", *seat((_reg[0] - 10.0, _reg[0] - 2.5, *REG_WIRES_Y, *REG_Z)), (0, 0, 0, 0, 2, 5), REG_WIRES_TAG, "at its left end, in front of the side stop (cad REG_SIDE)"),
    "regulator's output wires": ("base 1", *seat((_reg[1] + 0.5, _reg[1] + 10.0, *REG_WIRES_Y, *REG_Z)), (0, 0, 0, 0, 2, 5), REG_WIRES_TAG, "at its right end, in front of the side stop, toward the floor comb"),
    "lever connectors on end, floor comb": ("base 1", *comb("pi"), (0, 0, 0, 0, 0, B.LEVER_WIRE), LEVER_TAG, "beside the regulator (cad LEVER_RACKS)"),
    "lever connectors on end, deck comb": ("base 2", *comb("board"), (0, 0, 0, 0, 0, B.LEVER_WIRE), LEVER_TAG, "on base 2's deck (cad LEVER_RACKS)"),
    "24 V jack": ("tower base", *seat(B.JACK_BODY, -TOWER, DZ), (0, 2, 3, 3, 1.5, 1.5),
                  "38 x 14 x 12 body [assumed]; barrel 2.5 x 5.5 [verified: https://parts-express.com/2.5-x-5.5mm-Power-Jack-to-Screw-Terminals-335-373, 2026-12-04, via components.json]",
                  "through the tower base's left (outer) wall, on its cradle (cad JACK_BODY)"),
    "Pi power cord entry": ("tower base", *seat((SHELL, SHELL + 8.0, B.GROMMET[0] - B.GROMMET[2] / 2, B.GROMMET[0] + B.GROMMET[2] / 2, B.GROMMET[1] - B.GROMMET[3] / 2, B.GROMMET[1] + B.GROMMET[3] / 2), -TOWER, DZ), (0, 0, 0, 0, 0, 0),
                            "grommet 8 x 6 [assumed]", "beside the jack in the same wall (cad GROMMET)"),
    "fuse holder": ("tower base", *seat((*_fuse[:4], SHELL, SHELL + 12.0), -TOWER, DZ), (10, 10, 2, 2, 0, 3),
                    "40 x 16 x 12 [assumed: ADR-0019 decision 1]; 10 mm of lead room each end, 2 mm cheeks", "in its cradle on the floor (cad FUSE)"),
    "stop button (knockout)": ("tower base", *seat((SHELL, SHELL + 30.0, B.KNOCKOUT[0] - 9.0, B.KNOCKOUT[0] + 9.0, B.KNOCKOUT[1] - 9.0, B.KNOCKOUT[1] + 9.0), -TOWER, DZ), (0, 0, 0, 0, 0, 0),
                               "a 16 mm panel button, 18 across and 30 deep behind the wall [assumed]; not bought (ADR-0019 decision 5)", "room kept behind the knockout (cad KNOCKOUT)"),
}
THROUGH_WALL = ("24 V jack", "Pi power cord entry", "stop button (knockout)")   # these pass through the outer wall
GAP_PLA = {"board": 7.0, "pump": 5.0, "regulator": 2.0, "track motor": 3.0}      # mm [assumed] least air to PLA, RK-11

bodies = {n: box_of(p[1], p[2]) for n, p in PARTS.items()}
clear = {n: box_of(p[1], p[2], p[3]) for n, p in PARTS.items()}

# --- keep-outs: everything a fixed part may not enter -----------------------------------------------------------------
SADDLE_HALF = B.SADDLE_W / 2
SAD_Y, SAD_TOP = (B.TRACK_Y - SADDLE_HALF, B.TRACK_Y + SADDLE_HALF), B.TRACK_Z0 + DZ       # y 153 to 177, up to the rail at z -31
_end0 = -TOWER + SHELL + B.RAIL_END_GAP             # -111: the rail's end
SADDLES = {"track rail's end stop": (-TOWER + SHELL, _end0, *SAD_Y, FLOOR_Z, SAD_TOP + B.END_STOP_H),
           "end saddle": (_end0, _end0 + B.SADDLE_L, *SAD_Y, FLOOR_Z, SAD_TOP),
           "tower base's second saddle": (-30.0 - B.SADDLE_L / 2, -30.0 + B.SADDLE_L / 2, *SAD_Y, FLOOR_Z, SAD_TOP)}   # x -30 [cad: build_base()]
for i in (0, 1):
    for x in B.SADDLE_X:
        SADDLES[f"base {i + 1}'s saddle at x {i * W + x:.0f}"] = (i * W + x - B.SADDLE_L / 2, i * W + x + B.SADDLE_L / 2, *SAD_Y, FLOOR_Z, SAD_TOP)
    SADDLES[f"base {i + 1}'s seam saddle"] = ((i + 1) * W - B.SEAM_SADDLE_L, (i + 1) * W + B.SEAM_TONGUE, *SAD_Y, FLOOR_Z, SAD_TOP)

# the floor wires (ICD-02 section 7): the lane is elec's, the notches and the groove are drawn
LANE_Y, LANE_H = 6.0, 6.0                           # mm [assumed design value] along the front wall, in front of every seat
N0, N1, NH = B.WIRE_NOTCH                           # y 30 to 40, 6 high
JOG_W = 6.0                                         # mm [assumed design value] a jog's width along the wall, as the lane's
JOGS = {}
for xw in (0.0, W):
    for s in (-1, 1):
        xj = xw + s * JOINT_RESERVE
        JOGS[f"jog lane to notch at x {xj:.0f}"] = (xj - JOG_W / 2, xj + JOG_W / 2, 0.0, N1, FLOOR_Z, FLOOR_Z + NH)
    JOGS[f"crossing at the wall x {xw:.0f}"] = (xw - JOINT_RESERVE, xw + JOINT_RESERVE, N0, N1, FLOOR_Z, FLOOR_Z + NH)
c0, c1, deep, gy = B.XHOME
GROOVE = {"groove along the outer wall": (c0 - TOWER, c1 - TOWER, 0.0, gy + 1.5, FLOOR_Z - deep, FLOOR_Z),
          "groove across to the switch": (c0 - TOWER, B.XHOME_SWITCH_X + 1.5, gy - 1.5, gy + 1.5, FLOOR_Z - deep, FLOOR_Z)}
# The three tray pairs come down inside the tower base's right wall. Route chosen here (T-0186) [assumed design value]:
# in at the base's top, forward over the side port (its top is z -10), down between the front pin's boss and the port,
# into the notch.
PORT_Y, PORT_Z = B.PORT[:2], (B.PORT[2] + DZ, B.PORT[3] + DZ)
TRAY_W = 6.0
TRAY_WIRES = {"tray wires, forward over the port": (-SHELL - TRAY_W, -SHELL, N0 + 2, PORT_Y[1] + 3, LIMIT_TOP - 6, LIMIT_TOP),
              "tray wires, down into the notch": (-SHELL - TRAY_W, -SHELL, N0 + 2, N1 - 2, FLOOR_Z + NH, LIMIT_TOP)}
# the two flat cables, as drawn
_cw = SF.CABLE_W / 2
sx0, sx1 = SF.SLOT_X - _cw, SF.SLOT_X + _cw         # -99 to -83
px, py, _ = SF.PI_SOCKET
run = (SF.FLOOR_Z, SF.FLOOR_Z + SF.CABLE_T)         # z -21 to -20
SCREEN_CABLE = {"screen cable, down the tower front": (sx0, sx1, SF.LANE_Y, SF.LANE_Y + SF.CABLE_T, run[0], TOP_Z),
                "screen cable, back across the tower base": (sx0, sx1, SF.LANE_Y, SF.PORT_RUN_Y + 2 * _cw, *run),
                "screen cable, through the port": (sx0, px + _cw, SF.PORT_RUN_Y, SF.PORT_RUN_Y + 2 * _cw, *run),
                "screen cable, back over the Pi": (px - _cw, px + _cw, SF.PORT_RUN_Y, py + SF.CABLE_T, *run),
                "screen cable, its 71 mm of slack folded": (sx0, sx1, 10.0, 50.0, run[0] - 10.0, run[0])}   # two 40 mm folds [assumed]
cs = B.CAM_SLOT
CAMERA_CABLE = {"camera cable and light leads, slot to the run under bin00": (cs[0], cs[1], cs[2], cs[3], CC.RUN_Z, TOP_Z),
                "camera cable, forward and across over the Pi": (cs[0], CC.PI_CORNER_X, CC.PI_CSI[1] - PH_W / 2, cs[3], CC.RUN_Z, TOP_Z)}
WIRES = {"floor wire lane": (*STARTER, 0.0, LANE_Y, FLOOR_Z, FLOOR_Z + LANE_H), **JOGS, **TRAY_WIRES, **SCREEN_CABLE, **CAMERA_CABLE}

KEEP = {
    "trough (cart, lift motor, mast foot, rail, rack)": (*STARTER, TROUGH_Y0, Y_BACK, TROUGH_KEEP_Z, TOP_Z),
    "trough floor (saddles, rack curb, loop's moving lane)": (*STARTER, TROUGH_Y0, Y_BACK, FLOOR_Z, TROUGH_KEEP_Z),
    "cable loop: lanes and bend, 17.4 mm on the floor": (LOOP_X0, BASES["base 2"][1], S.LANE_FIX_Y[0], S.LANE_MOVE_Y[1], FLOOR_Z, LOOP_TOP_Z),
    **WIRES, **GROOVE, **SADDLES,
}
sh = B.PI_SHELF
KEEP["Pi shelf, base 1"] = (*sh, DECK_UNDER, DECK_TOP)
for which, base, ox in (("pi", "base 1", 0.0), ("board", "base 2", W)):
    dx0, dx1 = B.DECK_X[0] + ox, B.DECK_X[1] + ox
    KEEP[f"deck wall, {base}"] = (dx0, dx1, *B.DECK_WALL_Y, FLOOR_Z, DECK_UNDER)
    KEEP[f"deck, {base}"] = (dx0, dx1, B.DECK_WALL_Y[0], TROUGH_Y0, DECK_UNDER, DECK_TOP)
    for i, (xa, xb, _, _) in enumerate(B.DECK_POSTS[which]):
        KEEP[f"deck post {i + 1}, {base}"] = (xa, xb, B.DECK_POST_Y0[which], B.DECK_WALL_Y[0], FLOOR_Z, DECK_TOP)
    for i, r in enumerate(B.DECK_RIBS[which]):
        KEEP[f"deck rib {i + 1}, {base}"] = (*r, DECK_TOP, DECK_TOP + B.DECK_RIB_H)
for side, (x0, x1) in BASES.items():
    for xf in ([x1] if side == "tower base" else [x0, x1]):         # the tower base's left wall faces nothing
        a, b = (xf, xf + JOINT_RESERVE) if xf == x0 else (xf - JOINT_RESERVE, xf)
        KEEP[f"joint hardware, {side} at x {xf:.0f}"] = (a, b, 0.0, TROUGH_Y0, FLOOR_Z, TOP_Z)

# 0. the sources agree ---------------------------------------------------------------------------------------------------
sys.path[:0] = [str(ROOT / "cad" / "parts"), str(ROOT / "cad")]
import _loops as CL  # noqa: E402  the chain as cad draws it (T-0406): its room on the starter's floor must lie in the room this layout keeps clear
room = CL.track_room(3)[0]
off = max(LOOP_X0 - room[0], room[1] - S.LOOP_FIX_X, S.LANE_FIX_Y[0] - room[2], room[3] - S.LANE_MOVE_Y[1], abs(B.LOOP_LANES_Y[0] - S.LANE_FIX_Y[0]))
check("sources: cad's drawn loop inside the room and lanes of section_check.py (mm outside)", max(off, 0.0), 0.05, off <= 0.05,
      f"bend at home x {S.loop_left:.1f}, fixed end {S.LOOP_FIX_X:.0f}, lanes y {S.LANE_FIX_Y[0]:.0f} to {S.LANE_MOVE_Y[1]:.0f}; cad draws x {room[0]:.1f} to {room[1]:.0f}, y {room[2]:.2f} to {room[3]:.2f}")
off = max(abs(B.TRACK_Y - S.TRACK_Y), abs(SAD_Y[1] - S.SADDLE_Y1), abs(FLOOR_Z - S.FLOOR_Z), abs(_end0 - S.rail_x0))
check("sources: the chain's height on the floor against cad's drawn chain (mm off)", abs(CHAIN_H - CL.C10["w"]), 0.0, abs(CHAIN_H - CL.C10["w"]) < 1e-9)
check("sources: cad's track rail, saddles and floor against section_check.py's (mm off)", off, 0.0, off < 1e-9)
SAME = {"control board": "board", "pump": "pump", "valve": "valve", "tee": "tee", "Raspberry Pi 4": "pi", "vacuum sensor": "vacuum-sensor",
        "light regulator": "regulator", "24 V jack": "dc-jack"}
off, who = max((max(abs(a - b) for a, b in zip(bodies[n], box_of(COMPONENTS[c]["size_mm"], COMPONENTS[c]["position_mm"]))), n) for n, c in SAME.items())
check("sources: parts on cad's seats against demo/components.json (mm off, 8 parts)", off, 0.0, off < 1e-6, who if off else "")

# 1. inside the starter, in its own base, under the bins
for n, (base, *_rest) in PARTS.items():
    c = clear[n]
    x0, x1 = BASES[base]
    x0w = x0 - (SHELL if n in THROUGH_WALL else 0.0)
    room_in = min(c[0] - x0w, x1 - c[1], c[2], Y_BACK - c[3], LIMIT_TOP - c[5], c[4] - FLOOR_Z)
    check(f"{n}: inside {base}, under the bins", room_in, 0.0, room_in >= -1e-9,
          f"x {c[0]:.1f} to {c[1]:.1f}, y {c[2]:.1f} to {c[3]:.1f}, z {c[4]:.1f} to {c[5]:.1f}")

# 2. no two overlap
names = list(PARTS)
worst = max((overlap(clear[a], clear[b]), f"{a} / {b}") for i, a in enumerate(names) for b in names[i + 1:])
check("no two keep-clear boxes overlap (deepest overlap, mm)", worst[0], 0.0, worst[0] == 0.0,
      worst[1] if worst[0] else f"{len(names)} parts, {len(names) * (len(names) - 1) // 2} pairs")

# 3. no keep-out entered
worst = deepest(clear, KEEP)
check("no part enters a keep-out (deepest, mm)", worst[0], 0.0, worst[0] == 0.0, worst[1] if worst[0] else f"{len(KEEP)} keep-outs")

# 3a. the valve's two tubes (T-0562): the runs drawn in demo/components.json, held to the bend their maker allows and to what stands on
# the deck. The boxes above say nothing of them: two ribs stood in their way until 2026-12-30 (finding T-0555)
TUBE_BEND = 10.0                                    # mm least radius of S-011 [verified: https://pneumaticdepot.com/u-5-32-2-5-100f-w.html, 2026-12-29]
TUBE_AIR = 0.5                                      # mm [assumed design value] least air beside a tube laid by hand
VALVE_TUBES = {p["id"]: p for p in json.loads((ROOT / "demo" / "components.json").read_text())["paths"] if p["id"] in ("t-pump-valve", "t-valve-tee")}


def least_bend(points):
    """The least radius of a run drawn as points: of the circle through every three that follow each other. A corner drawn as one point is
    a small circle, so a run whose bends are not drawn fails."""
    out = math.inf
    for a, b, c in zip(points, points[1:], points[2:]):
        ab, bc, ac = math.dist(a, b), math.dist(b, c), math.dist(a, c)
        half = (ab + bc + ac) / 2
        area = math.sqrt(max(half * (half - ab) * (half - bc) * (half - ac), 0.0))
        out = min(out, ab * bc * ac / (4 * area)) if area > 1e-6 else out
    return out


def tube_air(points, d, boxes):
    """(mm, name): the least air between a round tube of diameter `d` along `points` and the boxes, every 0.1 mm; below 0 it is inside one."""
    best = (math.inf, "")
    for a, b in zip(points, points[1:]):
        n = max(1, math.ceil(math.dist(a, b) / 0.1))
        for k in range(n + 1):
            p = [u + (v - u) * k / n for u, v in zip(a, b)]
            for name, x in boxes.items():
                gap = [max(x[2 * i] - p[i], p[i] - x[2 * i + 1]) for i in range(3)]
                far = math.hypot(*(max(g, 0.0) for g in gap)) if max(gap) > 0 else max(gap)
                best = min(best, (far - d / 2, name))
    return best


def beside_the_tubes(ribs=None, comb_x=None):
    """What stands on base 2's deck near the valve's tubes. `ribs`, `comb_x`: another deck's, for the test that this check bites."""
    out = {f"deck rib {i + 1}": (*r, DECK_TOP, DECK_TOP + B.DECK_RIB_H) for i, r in enumerate(ribs or B.DECK_RIBS["board"])}
    c = bodies["lever connectors on end, deck comb"]
    x = c[0] if comb_x is None else comb_x
    out["the lever connectors' comb"] = (x, x + c[1] - c[0], *c[2:])
    out["the motor cables' coil"] = (*B.COIL_X, *B.COIL_Y, DECK_TOP + B.COIL_SADDLE[2], LIMIT_TOP)      # however high it is wound
    for i, (xa, xb) in enumerate(B.COIL_SADDLES):
        out[f"coil saddle {i + 1}"] = (xa, xb, *B.COIL_SADDLE[:2], DECK_TOP, DECK_TOP + B.COIL_SADDLE[2])
    out["the deck"] = KEEP["deck, base 2"]
    out["the pump"] = (*bodies["pump"][:3], bodies["pump"][3] - 9.0, *bodies["pump"][4:])      # its body without the 9 mm of its ports [assumed: cad/bought/kvp04.py]
    return out


for tid, t in VALVE_TUBES.items():
    pts, bend = t["points_mm"], least_bend(t["points_mm"])
    check(f"{tid}: its tightest bend (mm)", bend, TUBE_BEND, bend >= TUBE_BEND, "S-011's own least radius" if bend < math.inf else "straight")
    air, where = tube_air(pts, t["diameter_mm"], beside_the_tubes())
    check(f"{tid}: past the deck's ribs, the comb and the coil (mm of air)", air, TUBE_AIR, air >= TUBE_AIR - 1e-9, f"nearest: {where}")
check("the valve's two tubes are drawn", len(VALVE_TUBES), 2, len(VALVE_TUBES) == 2)

over_loop = (*STARTER, B.DECK_WALL_Y[1], TROUGH_Y0, FLOOR_Z, TOP_Z)
for n in names:
    if PARTS[n][0] != "tower base" and overlap(bodies[n], over_loop) > 0:
        check(f"{n}: stands on the deck or shelf, over the loop", bodies[n][4] - DECK_TOP, 0.0, bodies[n][4] >= DECK_TOP - 1e-9)
DECK_AIR = 0.5                                      # mm [assumed design value] was 1.0 over a chain taken as 17 mm; the bought one is 17.4 and leaves 0.6 (T-0445).
# That is enough: under its own load the deck comes down 0.18 at most (lanes/cad/deck_sag.py), and where it stands lowest over the
# chain, at the fixed end, the chain is tied up against it on purpose. More air costs the parts on the deck their height
check("deck: its underside over the loop's 17.4 mm (mm)", DECK_UNDER - LOOP_TOP_Z, DECK_AIR, DECK_UNDER - LOOP_TOP_Z >= DECK_AIR - 1e-9,
      "less than the 1.0 asked of a 17 mm chain: the deck's own sag is 0.18, and the fixed end is tied up against it")
check("the loop's bend at home, less 1 mm, right of the X home groove (x)", LOOP_X0, GROOVE["groove along the outer wall"][1],
      LOOP_X0 > GROOVE["groove along the outer wall"][1], f"bend's outside at x {S.loop_left:.1f}")
check("Pi shelf: the front compartment keeps room under it (mm)", DECK_UNDER - FLOOR_Z, 15.0, DECK_UNDER - FLOOR_Z >= 15.0, "for wires and a part up to 15 mm tall")

# 4. the wires' own routes
rib = {"X home pair as T-0089's channel, 3 mm on the floor": (-TOWER + SHELL, -TOWER + SHELL + 3.0, 0.0, Y_BACK, FLOOR_Z, FLOOR_Z + 3.0)}
o, where = deepest(rib, SADDLES)
check("X home pair on the floor along the outer wall: into the end stop (mm)", o, 0.0, o > 0.0,
      f"does NOT pass ({where.split(' in ')[-1]}, x {-TOWER + SHELL:.0f} to {_end0:.0f}, y {SAD_Y[0]:.0f} to {SAD_Y[1]:.0f}): reason for the groove")
o, where = deepest(GROOVE, SADDLES)
check("X home pair in cad's groove: into a saddle or the end stop (mm)", o, 0.0, o == 0.0,
      where if o else f"the route past the stop: under it, {deep:.0f} mm deep in the floor, back to y {gy:.1f}, then across to x {B.XHOME_SWITCH_X}")
WIRE_24, WIRE_18, CORD = 1.3, 2.2, 4.0              # mm outer diameters of 24 AWG, 18 AWG and the Pi's cord [assumed] (ICD-02 section 7)
check("X home groove: its floor left under it (mm)", SHELL - deep, 0.8, SHELL - deep >= 0.8, "four 0.2 mm layers [assumed limit]")
check("X home groove: two 24 AWG wires side by side (mm)", 2 * WIRE_24, c1 - c0, 2 * WIRE_24 <= c1 - c0 and WIRE_24 <= deep, f"and {deep - WIRE_24:.1f} mm under the floor's face, so the cart's sweep is untouched")
area = math.pi / 4 * (2 * WIRE_18 ** 2 + 2 * WIRE_24 ** 2 + CORD ** 2 + 6 * WIRE_24 ** 2)
FILL = 0.6                                          # of the notch [assumed limit]: loose round wires leave about 40 % air
check("wire notch, tower base / base 1: wire in it (mm2)", area, FILL * (N1 - N0) * NH, area <= FILL * (N1 - N0) * NH,
      f"24 V pair, X home pair, Pi cord, three tray pairs; {100 * area / ((N1 - N0) * NH):.0f} % full, {100 * FILL:.0f} % allowed")
# the joint hardware as drawn, both faces of a wall (cad PIN_*, LATCH_*, CONTACT_YZ), for what must pass through its reserve
HW = {}
half = B.PIN_BOSS / 2
for i, (y, z) in enumerate(B.PIN_YZ):
    HW[f"pin {i + 1}'s boss"] = (y - half, y + half, z - half + DZ, z + half + DZ)
HW["latch"] = (B.LATCH_Y[0] - B.LATCH_BARB, B.LATCH_Y[1], B.LATCH_Z[0] + DZ, B.LATCH_Z[1] + DZ)
fy, fz = B.CONTACT_HALF["plug"][:2]
HW["joint contact"] = (B.CONTACT_YZ[0] - fy / 2 - 3.0, B.CONTACT_YZ[0] + fy / 2 + 3.0, B.CONTACT_YZ[1] - fz / 2 - 3.0 + DZ, B.CONTACT_YZ[1] + fz / 2 + 3.0 + DZ)   # 3 mm frame [assumed]
HW["loop's notch"] = (*B.LOOP_LANES_Y, FLOOR_Z, LOOP_TOP_Z + 1.0)
hw = {f"{n} at x {xw:.0f}": (xw - JOINT_RESERVE, xw + JOINT_RESERVE, *b) for n, b in HW.items() for xw in (0.0, W)}
o, where = deepest(JOGS, hw)
check("wire lane's jogs to the notches: into the joint hardware (mm)", o, 0.0, o == 0.0, where if o else f"{len(JOGS)} boxes: y 0 to {N1:.0f}, under z {FLOOR_Z + NH:.0f}; {len(HW)} pieces a wall")
port = {"side port": (-JOINT_RESERVE, JOINT_RESERVE, *PORT_Y, *PORT_Z)}
o, where = deepest(TRAY_WIRES, {**hw, **port, **SCREEN_CABLE})
check("tray wires: into the joint hardware, the port or the screen cable (mm)", o, 0.0, o == 0.0,
      where if o else f"in at the tower base's top at y {PORT_Y[1] + 3:.0f}, forward over the port, down at y {N0 + 2:.0f} to {N1 - 2:.0f}, into the notch")
o, where = deepest(CAMERA_CABLE, SCREEN_CABLE)
check("the two flat cables: into each other (mm)", o, 0.0, o == 0.0, where if o else f"over the Pi the camera's runs {CC.RUN_Z - run[1]:.0f} mm above the screen's")
off = math.dist((px, py), R.connector(R.PI_AT, 0, R.DSI_ON_BOARD))
check("screen cable: cad's Pi socket against the maker's drawing, in plan (mm off)", off, 1.0, off <= 1.0,
      f"cad ({px:.0f}, {py:.0f}), drawing {R.connector(R.PI_AT, 0, R.DSI_ON_BOARD)}")
off = abs(SF.PI_SOCKET[2] - R.SOCKET_Z)
check("screen cable: the same socket in height (mm off)", off, 1.0, off <= 1.0, f"cad z {SF.PI_SOCKET[2]:.0f}, read from pi_reach.py (T-0197)")

# 5. the X home switch on its bending stem, and the stop post (section_check.py block "T-0373" sizes them; cad draws them next)
EN = Cad(ROOT / "cad" / "parts" / "retriever_envelope.py", {"P": P, "B": B, "S": S})      # what rides, as boxes from the mast
XHC = COMPONENTS["x-home-switch"]
sx, sy, sz = XHC["size_mm"]
turned = XHC["rotation_deg"] == [0, 90, 0]          # the model's lever side (+z) toward the cart (+x), its hinge end (-x) up
sw = box_of((sz, sy, sx) if turned else (sx, sy, sz), XHC["position_mm"])
M2_NUT, M2_HEAD = 1.6, 2.0                          # mm behind the web and in front of the case [verified: lanes/bom F-008, F-009 (DIN 912, "1.6 mm high")]
web_x = (S.XH_DATUM_X - S.XH_SLOT - S.HS_HOLE / 2 - 2.0, S.XH_NIB_X)     # 2 mm of web past the slots' far ends
SEAT = {"X home switch": sw,
        "X home switch's screws": (sw[0], S.XH_DATUM_X + S.XH_SLOT + 2.0, sw[2] - M2_HEAD, S.XH_WEB_Y[1] + M2_NUT, sw[4], sw[5]),
        "X home stem's web and nib": (*web_x, *S.XH_WEB_Y, S.XH_NIB_Z[0], sw[5] + 1.0),
        "X home stem's head": (web_x[0], S.XH_STEM_X + S.XH_LEG_T / 2, S.XH_LEGS_Y[0][0], S.XH_LEGS_Y[1][1], -16.0, S.XH_NIB_Z[0]),
        **{f"X home stem's leg {i + 1}": (S.XH_STEM_X - S.XH_LEG_T / 2, S.XH_STEM_X + S.XH_LEG_T / 2, *y, FLOOR_Z, -16.0) for i, y in enumerate(S.XH_LEGS_Y)}}
POST_STEP = (-76.0, -48.0)                          # x, z: under this height the post's face stands back out of the cable loop's room
POST = {"stop post": (POST_STEP[0] - S.XH_POST_D, S.XH_POST_X, *S.XH_POST_Y, POST_STEP[1], S.CART_PLATE_Z[1] + 0.5),
        "stop post's foot": (POST_STEP[0] - S.XH_POST_D, POST_STEP[0], *S.XH_POST_Y, FLOOR_Z, POST_STEP[1])}
want = (S.XH_DATUM_X - S.SW_DATUM, sum(S.XH_CASE_Y) / 2, sum(S.XH_CASE_Z) / 2)
off = max(abs(a - b) for a, b in zip(want, XHC["position_mm"])) if turned else 99.0
check("X home switch: demo/components.json against section_check.py's place (mm off)", off, 0.05, off <= 0.05,
      f"case centre ({want[0]:.2f}, {want[1]:.1f}, {want[2]:.2f}), turned 90 degrees about y: hinge up, lever toward the cart")
RAIL_BOX = {"track rail": (_end0, 0.0, B.TRACK_Y - S.RAIL / 2, B.TRACK_Y + S.RAIL / 2, SAD_TOP, SAD_TOP + S.RAIL)}
o, where = deepest({**SEAT, **POST}, {**SADDLES, **RAIL_BOX, **SCREEN_CABLE, **TRAY_WIRES})
check("X home switch, stem and stop post: into the rail, a saddle or a flat cable (mm)", o, 0.0, o == 0.0, where if o else f"{len(SEAT) + len(POST)} boxes")
o, where = deepest(POST, {"loop": (LOOP_X0, 0.0, S.LANE_FIX_Y[0], S.LANE_MOVE_Y[1], FLOOR_Z, LOOP_TOP_Z), **GROOVE})
check("stop post: into the cable loop's room or the groove (mm)", o, 0.0, o == 0.0, where if o else f"its foot stands back to x {POST_STEP[0]:.0f} under z {POST_STEP[1]:.0f}")
gap_y = (S.XH_LEGS_Y[0][1], S.XH_LEGS_Y[1][0])
room_g = min(gy - 1.5 - gap_y[0], gap_y[1] - gy - 1.5)
check("X home groove: runs between the stem's legs, not under one (mm each side)", room_g, 0.3, room_g >= 0.3, f"groove y {gy - 1.5} to {gy + 1.5}, legs' gap y {gap_y[0]} to {gap_y[1]}")
end_g = B.XHOME_SWITCH_X + 1.5
check("X home groove: its end from the stem's back, where the wires rise to the lugs (mm)", abs(end_g - SEAT["X home stem's leg 1"][0]), 3.0,
      abs(end_g - SEAT["X home stem's leg 1"][0]) <= 3.0, f"it ends at x {end_g}: cad's XHOME_SWITCH_X stands")
# what the cart does to them: at the trip nothing but the plate is near; past it the plate pushes the stem ahead of everything else that rides
x_well, x_stop = -S.well_from_edge, S.xh_stop_mast                   # -37, -39.75
edge = EN.CART["cart plate"][0]                                      # -32.75 from the mast
check("X home switch: the plate's edge drawn by cad where section_check.py has it (mm off)", abs(edge + S.KP_SIDE / 2), 0.0, abs(edge + S.KP_SIDE / 2) < 1e-9)


def apart(a, b):
    return max(max(a[2 * i] - b[2 * i + 1], b[2 * i] - a[2 * i + 1]) for i in range(3))


def riding(mast):
    """Every box on the cart and on the lift (swept from its lowest pick up over the top level) but the plate, the mast at x."""
    top = S.b_low + 100.0 * EN.NZ
    for n, c in EN.CART.items():
        if n != "cart plate":
            yield n, c[0], (c[0] + mast, c[1] + mast, *c[2:])
    for n, c in EN.LIFT.items():
        yield n, c[0], (c[0] + mast, c[1] + mast, c[2], c[3], c[4] + S.b_low, c[5] + top)


plate_well = (edge + x_well, x_well - edge, *EN.CART["cart plate"][2:])
case_gap = apart(sw, plate_well)
check("X home switch: its case clear of the cart plate at the well (mm)", case_gap, 0.3, case_gap >= 0.3)
under = sw[4] - S.CART_PLATE_Z[1]
check("X home switch: its case over the plate's top, so the plate can never push it (mm)", under, S.XH_PLATE_Z_TOL, under >= S.XH_PLATE_Z_TOL)
near = min((apart(b, r), f"{n} from {k}") for k, b in {**SEAT, **POST}.items() for n, left, r in riding(x_stop)
           if not (left >= edge and b[1] <= S.XH_NIB_X + 1e-9))      # behind the plate's edge, which is on the nib or the post: it cannot reach them
check("X home switch, stem and post: anything else that rides, the plate on the post (mm)", near[0], S.GAP, near[0] >= S.GAP,
      f"nearest: {near[1]}; what lies behind the plate's edge cannot pass it")
reach = min(S.xh_trip_edge) - (S.XH_POST_X + S.XH_PRINT)
check("X home switch: the plate's edge reaches the lever before the post (mm)", reach, S.xh_run[S.XH_SPEED], reach >= S.xh_run[S.XH_SPEED],
      f"it trips at x {min(S.xh_trip_edge):.2f} to {max(S.xh_trip_edge):.2f}, the post's face is at {S.XH_POST_X}; the cart runs on {S.xh_run[S.XH_SPEED]:.2f} at most")
cover = min(S.XH_A_Z - S.CART_PLATE_Z[0], S.CART_PLATE_Z[1] - S.XH_A_Z)
check("X home switch: the lever's tip within the plate's thickness (mm)", cover, S.XH_PLATE_Z_TOL, cover >= S.XH_PLATE_Z_TOL, f"tip z {S.XH_A_Z}, plate z {S.CART_PLATE_Z[0]} to {S.CART_PLATE_Z[1]}")

# 6. the Pi reaches the camera and the screen (pi_reach.py's rule; ICD-02 section 5)
cases = [(k, dz) for k in R.ROUTE_FACTORS for dz in R.DISPLAY_Z]
ok_cases = sum(R.fits(*R.PI_AT, 0, SF.CABLE_LIMIT, k, dz) for k, dz in cases)
check(f"Pi: camera ({R.CSI_CABLE:.0f} mm) and screen ({SF.CABLE_LIMIT:.0f} mm) cables reach, cases of {len(cases)}", ok_cases, len(cases), ok_cases == len(cases),
      f"centre {R.PI_AT}, rotation 0 [derived: lanes/elec/scripts/pi_reach.py; the region is its diamond, not T-0142's box]")
used = R.camera_cable((*R.connector(R.PI_AT, 0, R.CSI_ON_BOARD), R.SOCKET_Z), max(R.UNDER_FACTORS))
check("Pi: camera cable used at the worst slack factor (mm)", used, R.CSI_LIMIT, used <= R.CSI_LIMIT, "ICD-02 section 5")
check("Pi: whole board in front of the trough (mm)", TROUGH_Y0 - bodies["Raspberry Pi 4"][3], 0.0, bodies["Raspberry Pi 4"][3] <= TROUGH_Y0)

# 7. heat against RK-11: air between a warm part's body and the nearest PLA
board, pump = bodies["control board"], bodies["pump"]
check("RK-11: control board above the PLA floor (mm of air)", board[4] - FLOOR_Z, GAP_PLA["board"], board[4] - FLOOR_Z >= GAP_PLA["board"] - 1e-9,
      "drivers on top; standoffs and the board tray in PETG (cad's material rule, C-09)")
board_wall = min(board[0] - BASES["base 2"][0], BASES["base 2"][1] - board[1], board[2], B.DECK_WALL_Y[0] - board[3])
check("RK-11: control board to the nearest PLA wall (mm of air)", board_wall, 2.0, board_wall >= 2.0, "the deck wall is nearest; the drivers' heatsinks face up, 40 mm under the bin")
check("RK-11: control board top under the bin floor (mm of air)", TOP_Z - board[5], 30.0, TOP_Z - board[5] >= 30.0)
pump_air = min(pump[4] - FLOOR_Z, pump[2], B.DECK_WALL_Y[0] - pump[3], pump[0] - (BASES["base 2"][0] + JOINT_RESERVE))
check("RK-11: pump to the nearest PLA (mm of air)", pump_air, GAP_PLA["pump"], pump_air >= GAP_PLA["pump"] - 1e-9, "on rubber feet [assumed 5 mm]; runs only while a card is held")
reg_air = bodies["light regulator"][4] - FLOOR_Z
check("RK-11: light regulator above the PLA floor (mm of air)", reg_air, GAP_PLA["regulator"], reg_air >= GAP_PLA["regulator"] - 1e-9, "15 W converter (S-057)")
check("RK-11: riding track motor under the bin floor (mm of air)", TOP_Z - S.TM_TOP_Z, GAP_PLA["track motor"], TOP_Z - S.TM_TOP_Z >= GAP_PLA["track motor"],
      "the closest warm part to PLA in the machine: parks under bin 1. Needs Klipper's idle timeout and a run current under 1 A")

for name, value, limit, verdict, note in rows:
    print(f"{name:<86}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
print()
print("Layout (bin frame, body box; keep-clear box grows it by the plug and air room):")
for n, (base, size, centre, grow, tag, why) in PARTS.items():
    b = bodies[n]
    print(f"  {n:<34} {base:<10} centre ({centre[0]:7.2f}, {centre[1]:6.2f}, {centre[2]:6.2f})  x {b[0]:7.2f}..{b[1]:7.2f}  "
          f"y {b[2]:6.2f}..{b[3]:6.2f}  z {b[4]:6.2f}..{b[5]:6.2f}  {why}. Size: {tag}")
floor_used = sum((c[1] - c[0]) * (c[3] - c[2]) for n, c in clear.items() if "Pi " not in n and "button" not in n) / 100.0
print(f"Floor and deck used by the parts with their room: {floor_used:.0f} cm2; ADR-0027 section 5 budgeted 270 of 517. A figure, not a check: checks 1 to 3 decide what fits")
if known:
    print("KNOWN, for another lane to fix: " + "; ".join(known))
if fails:
    sys.exit("base layout FAILED: " + "; ".join(fails))
print("base layout passed")
