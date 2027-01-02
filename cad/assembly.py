#!/usr/bin/env python3
"""The assembly manifest and web meshes the blueprint draws from (ADR-0017 decision 2.1, T-0079).

  python3 cad/assembly.py                    write cad/out/blueprint/assembly.json and cad/out/blueprint/meshes/*.glb
  python3 cad/assembly.py --out DIR          somewhere else
  python3 cad/assembly.py --check            also fail if two static instances interfere or a pocket is not where the twin says

`cad/build.py` calls `export()` after the print files, so CI publishes both from one build.

Where every instance of every part sits in the MVP wall is stated here and nowhere else. Printed pieces come from
`parts/bin_shell.wall_assembly()`, which the print files are also cut from; nothing is typed twice.

Frame (the bin frame of ICD-01, as `bin_shell.py` uses it), millimetres:
  x  along the wall, 0 at the left edge of the first storage bin (the lift tower is at negative x)
  y  front to back, 0 at the front of the pocket block (the front face is at y = -3)
  z  up, 0 at the underside of the bottom bins (the base module is below)

Fidelity (ADR-0017 decision 3):
  designed     drawn in cad/ and passing its checks; has a mesh
  placeholder  its place and seat are not drawn yet: a box from the numbers in ADR-0016. Never dress one up as a part.
The retriever's parts are `designed` envelopes (T-0112): their places are drawn and checked everywhere the machine goes
(parts/retriever_envelope.py), their shapes are the boxes the real parts must stay inside; "envelope" names the box.
Every file in parts/ must give the manifest a part or be named in NOT_IN_THE_WALL; export() fails otherwise.
A bought part with a "model" block (cad/bought, ADR-0026) has its real shape from the maker's datasheet whichever
of the two it is: what a part looks like and how settled its place is are separate questions. Its mesh fills the box.
An instance with "position_mm": null is a part ADR-0016 names that has no drawn seat yet: it is listed, not placed.
"""
import argparse
import json
import pickle
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "parts"))
sys.path.insert(0, str(HERE))

SCHEMA = 1
LINEAR_TOL_MM = 0.1         # mesh chord error; the print files are exported separately at build123d's default
ANGULAR_TOL = 0.3           # rad
# Parts full of small holes and rounds, meshed coarser: a bought part's mesh stays under 60 kB and the page under 3 MB (ADR-0026
# decision 6; T-0453). 12 or 8 flats to a turn: a multiple of four, so a round's mesh is still as wide as the round.
COARSE_TOL = {**{n: 0.53 for n in ("track_wheels_front", "track_wheels_rear", "lift_wheels_left", "lift_wheels_right", "coupler", "reach_pulley",
                                   "reach_idler", "beam_root", "bin_base_board", "lens_film_cap", "lens_film_ring",
                                   "kq2t04", "kvp04", "ev3")},   # the last three are loose models, all bodies of each (T-0536)
              **{n: 0.79 for n in ("track_cart", "lift_carriage", "beam", "contact_plug", "contact_socket", "pump_foot", "valve_screw", "follower_bearing")}}
MAX_TOTAL_BYTES = 10_000_000   # T-0079: the page must stay light enough to load from GitHub Pages
EPS_MM3 = 0.5               # shared volume above this is an interference (bin_shell.verify() uses 0.01 on the printed wall)

NEMA17 = 42.3               # mm flange [assumed] ADR-0016
MOTOR_L = 48.0              # mm body [verified, ADR-0005] via ADR-0016


def _shell():
    import bin_shell
    return bin_shell


# Printed pieces: name inside wall_assembly() -> (part name, the print file's stem in cad/parts, module)
PRINTED = {
    "bin": ("bin_shell", "bin_shell"), "io": ("bin_shell_io", "bin_shell_io"), "back": ("bin_back", "bin_back"),
    "lid": ("bin_lid", "bin_lid"), "base": ("bin_base", "bin_base"), "pane": ("bin_window", "bin_window"),
    "clip": ("bin_clip", "bin_clip"), "tray": ("bin_tray", "bin_tray"),
    "tower": ("bin_tower", "bin_tower"), "tower_lid": ("bin_tower_lid", "bin_tower_lid"),
    "tower_base": ("bin_tower_base", "bin_tower_base"), "cap": ("bin_cap", "bin_cap"),
    "cap_lid": ("bin_cap_lid", "bin_cap_lid"), "cap_base": ("bin_cap_base", "bin_cap_base"),
    "tower_top": ("bin_tower_top", "bin_tower_top"), "cap_top": ("bin_cap_top", "bin_cap_top"),
    "keeper_top": ("bin_keeper_top", "bin_keeper"), "keeper_back": ("bin_keeper_back", "bin_keeper"),   # one print, two ways in
    "reed_holder": ("bin_reed_holder", "bin_reed_holder"),   # clips a back cover's reed in the rear slot (T-0308)
    "base_pi": ("bin_base_pi", "bin_base_pi"), "base_board": ("bin_base_board", "bin_base_board"),   # the starter's (T-0183)
    "deck_pi": ("bin_deck_pi", "bin_deck_pi"), "deck_board": ("bin_deck_board", "bin_deck_board"),   # their decks (T-0311)
    "board_tray": ("bin_board_tray", "bin_board_tray"), "bin_cam": ("bin_shell_cam", "bin_shell_cam"),
    "plug": ("bin_plug", "bin_plug"),   # closes a seated switch's window in the input/output bin's face (T-0182)
    "lid_first": ("bin_lid_first", "bin_lid_first"), "back_first": ("bin_back_first", "bin_back_first"),   # T-0251
    "frame": ("bin_frame", "bin_frame"),   # the joint frame at every column's right edge (ADR-0027, T-0251)
    "strut": ("bin_strut", "bin_strut"),   # its front piece, lifted out to add a column (ADR-0027 Amendment 4, T-0332)
    "tower_stop": ("bin_tower_stop", "bin_tower_stop"),   # the lift's stop under the tower lid (ADR-0016 Amendment 4 D4, T-0253)
    "cord_bung": ("bin_cord_bung", "bin_cord_bung"),   # closes the Pi cord's slot in the tower base (T-0412)
}


def _module(tag, piece):
    """Which module of the machine an instance belongs to: what comes off together when the wall is taken apart."""
    if piece in ("tower", "tower_top", "tower_lid", "tower_base", "tower_stop", "cord_bung"):
        return "tower"
    if piece in ("cap", "cap_top", "cap_lid", "cap_base"):
        return "cap"
    if piece in ("base", "base_pi", "base_board", "board_tray", "deck_pi", "deck_board"):
        return "base"
    if piece in ("lid", "lid_first", "keeper_top", "keeper_back", "reed_holder", "frame", "strut"):
        return "lid"                              # the lid plates, the keepers and reed clips in the top guide rail, which is module "lid"
    if piece in ("back", "back_first"):
        return "back"                             # one back cover per bin column, base to lid (ADR-0018)
    if piece in ("tray", "plug"):
        return "trays"
    digits = "".join(ch for ch in tag if ch.isdigit())
    return f"bin-c{digits[0]}-l{digits[1]}"       # bin, back, pane and clip of the bin in column c, level l


# --- the wall as a starter and add-on columns (ADR-0027, Tyler's O-5; T-0192) ---------------------------------------
# `module` above says what comes off together for service. `unit` says what is bought, printed and joined together: the
# 2 x 2 starter (tower, the first two columns and everything that is not shell), each 1 x 2 add-on column pushed on from
# the right, and the end cap, which comes off the old end and goes onto the new one. `unit_errors()` checks the grouping
# against the drawing; nothing here moves a part.
CAP_PIECES = ("cap", "cap_top", "cap_lid", "cap_base")
# What one add-on column is, piece for piece (ADR-0027 section 3): its base with the rack, seam saddle and leaf; two
# storage bins with their panes; three clips under the upper bin; the joint frame at its right edge, in two pieces; a lid and a back
# cover between frames with their four magnets, and the four keepers and magnets that hold them in the top rail's
# slots; one 216 mm piece of each rail. No tray, no electronics, no wiring but the base's contact halves (R15).
ADDON_KIT = {"bin_base": 1, "bin_shell": 2, "bin_window": 2, "bin_clip": 3, "bin_frame": 1, "bin_strut": 1, "bin_lid": 1, "bin_back": 1,
             "bin_keeper_top": 2, "bin_keeper_back": 2, "bin_reed_holder": 1, "cover_magnet_z": 5, "cover_magnet_y": 5, "cover_reed": 2,
             "contact_plug": 1, "contact_socket": 1, "track_rail_addon": 1, "top_guide_rail_addon": 1}   # T-0270: + the lid's and back cover's sensing magnet and reed; T-0308: the clip


def _unit(tag, piece, starter_columns):
    """The unit a printed piece of `bin_shell.wall_assembly()` belongs to: "starter", "addon-k" (k from 1) or "cap"."""
    if piece in CAP_PIECES:
        return "cap"
    digits = "".join(ch for ch in tag if ch.isdigit())
    if piece.startswith("tower") or piece in ("tray", "plug", "board_tray", "deck_pi", "deck_board") or not digits:
        return "starter"                          # the tower, and what only the starter has: the trays and the board's tray
    column = int(digits[0])
    return "starter" if column < starter_columns else f"addon-{column - starter_columns + 1}"


def _units(B, P, manifest):
    """The `wall.units` block: each unit's columns, its span along the wall, its instances and its parts by count."""
    nx, n0, w = P.BLOCKS_WIDE, P.COLUMNS_MIN, B.W
    spans = [("starter", list(range(n0)), -B.TOWER, n0 * w,
              "the 2 x 2 starter: the lift tower, the first two columns, the retriever, the screen, the photo station, "
              "the electronics and both rails' 543 mm pieces; the smallest wall, and complete with the cap on its right face")]
    spans += [(f"addon-{k}", [n0 + k - 1], (n0 + k - 1) * w, (n0 + k) * w,
               "a 1 x 2 add-on column, pushed on from the right: base, two bins, joint frame, lid, back cover and one "
               "216 mm piece of each rail (ADR-0027 section 3)") for k in range(1, nx - n0 + 1)]
    spans.append(("cap", [], nx * w, nx * w + B.CAP,
                  "the end cap: base with the rack stub and striker, two segments, lid. Passive; it moves one column "
                  "width to the right each time a column is added"))
    out = []
    for uid, columns, x0, x1, what in spans:
        mine = [i for i in manifest["instances"] if i.get("unit") == uid]
        count = {}
        for i in mine:
            count[i["part"]] = count.get(i["part"], 0) + 1
        out.append({"id": uid, "what": what, "columns": columns, "x_mm": [_r(x0), _r(x1)],
                    "joins_at_x_mm": None if uid == "starter" else _r(x0),
                    "printed_pieces": sum(1 for i in mine if manifest["parts"][i["part"]]["kind"] == "printed"),
                    "parts": dict(sorted(count.items())), "instances": [i["id"] for i in mine]})
    return out


def _r(v):
    return round(float(v) + 0.0, 3)


def _bbox(solid):
    b = solid.bounding_box()
    return [[_r(b.min.X), _r(b.min.Y), _r(b.min.Z)], [_r(b.max.X), _r(b.max.Y), _r(b.max.Z)]]


def axes():
    """The four ways anything in the machine moves, in the frame above. Travel from the twin (ICD-01 section 4)."""
    from simulation.twin import params as P
    return {
        "X": {"what": "track: the whole retriever along the wall", "direction": [1, 0, 0], "travel_mm": P.TRAVEL_X_MM,
              "zero": "cup over the well centre"},
        "Z": {"what": "lift: carriage, beam and head up the mast", "direction": [0, 0, 1], "travel_mm": P.TRAVEL_Z_MM,
              "zero": "cup lip on the empty floor of a level-0 storage pocket"},
        "Y": {"what": "reach: the head along the fixed beam, toward the front", "direction": [0, -1, 0],
              "travel_mm": P.TRAVEL_Y_MM, "zero": "cup 10 mm behind the rear-row centre"},
        "TRAY": {"what": "a tray pulled out through the front, by hand", "direction": [0, -1, 0],
                 "travel_mm": P.TRAY_EJECT_MM, "zero": "shut, on its hook"},
    }


def _placeholders(B, P):
    """Everything ADR-0016 names that is not drawn in cad/parts on this branch.

    Returns (parts, instances). A box is [x0, y0, z0, x1, y1, z1] in the wall frame. The retriever is not here any
    more: `_retriever()` registers the solids `parts/retriever_envelope.py` draws and checks (T-0068, T-0112).
    All sizes and places are [assumed] or [derived from assumed] in ADR-0016 "The section, as numbers".
    """
    nx = P.BLOCKS_WIDE
    span = (-B.TOWER + B.SHELL + 2, nx * B.W + B.CAP - B.SHELL - 2)         # the clear length bin_shell.verify() keeps
    src = "docs/decisions/ADR-0016-bin-module-mechanics.md"
    rows = [
        # name, kind, module, moves, box, note
        # the track motor rides the cart (ADR-0027 Amendment 1): drawn by parts/track_motor_mount.py with the retriever (T-0190)
        # the track belt and its idler went with ADR-0027 (a printed rack and a bought pinion): removed by T-0151
        # the track loop is drawn link by link since T-0406: _loops() below
    ]
    parts, instances = {}, []
    for name, kind, module, moves, b, note in rows:
        lo, hi = [_r(v) for v in b[:3]], [_r(v) for v in b[3:]]
        parts[name] = {"kind": kind, "fidelity": "placeholder", "mesh": None, "print_file": None, "source": src,
                       "bbox_mm": [[0.0, 0.0, 0.0], [_r(h - l) for l, h in zip(lo, hi)]], "note": note}
        instances.append({"id": name, "part": name, "module": module, "position_mm": lo, "rotation_deg": [0, 0, 0],
                          "moves_with": moves})
    # ADR-0016's hook, eject springs and release went with Amendment 4 (a magnet pair and a lip hold a tray; T-0165): the
    # seated switches sit in the input/output bin's lintel behind the plugs (drawn by T-0182), and demo/components.json
    # places each switch from its plug's instance. Nothing of the trays is left unplaced.
    unplaced = []
    # The arm-release upgrade's finger (ADR-0016) is not listed either (T-0472): a rigid finger beside the cup lands on the wall between
    # two pockets (finding T-0068 item 2), and nothing the machine does asks for one.
    for name, kind, per_tray, size, note in unplaced:
        parts[name] = {"kind": kind, "fidelity": "placeholder", "mesh": None, "print_file": None, "source": src,
                       "bbox_mm": [[0.0, 0.0, 0.0], [_r(v) for v in size]], "note": note + "; no drawn seat yet"}
        for t in range(len(P.TRAY_POCKETS)):
            for k in range(per_tray):
                instances.append({"id": f"{name}{t}{k if per_tray > 1 else ''}", "part": name, "module": "trays",
                                  "position_mm": None, "rotation_deg": [0, 0, 0], "moves_with": None})
    pose = {"X": 0.0, "Y": 0.0, "Z": P.LIFT_REACH_ABOVE_LEVEL_MM,
            "what": "parked in the well on level 0, head at the home end of the beam, lift at travel height"}
    return parts, instances, pose


# The retriever (T-0068, T-0112): every envelope `parts/retriever_envelope.py` draws, under the id the blueprint already
# knows it by. An envelope is the box the real part must stay inside: drawn here and checked by that file's verify()
# at every position the machine uses, and by the collision sweep, so its place is designed; its shape is a box until
# the part is drawn (the head by T-0060, the beam and reach drive after T-0055) or, for a bought part, modelled from its
# datasheet (cad/bought, ADR-0026). The held card is not a part of the machine and is left out.
RETRIEVER = {
    # envelope name in retriever_envelope.py: (manifest id, kind, note)
    "cart plate": ("track_cart", "bought", "the kit's 65.5 x 65.5 x 3 gantry plate over the track rail, ending at y 197.75, on its own 6 mm spacers, eccentrics in "
                   "front; the cart bridge grips its rear edge (ADR-0016 C7 item 9)"),
    # the heads on it: swept with the cart by verify(), not drawn, as no screw of the retriever is
    "cart axle heads, front": (None, None, None), "cart axle heads, rear": (None, None, None), "cart bridge's screw head": (None, None, None),
    "track wheels, front": ("track_wheels_front", "bought", "V-wheels on the front face of the track rail"),
    "track wheels, rear": ("track_wheels_rear", "bought", "V-wheels on the rear face of the track rail"),
    # the cart bridge (ADR-0016 Amendment 3 C7, T-0248, T-0319): these nine envelopes are filled by the drawn bridge (BRIDGE below)
    "cart bridge, ledge": (None, None, None), "cart bridge, pads": (None, None, None), "cart bridge, stem": (None, None, None),
    "cart bridge, haunch": (None, None, None), "cart bridge, web": (None, None, None),
    "cart bridge, foot": (None, None, None), "cart bridge, shelf": (None, None, None), "cart bridge, rib": (None, None, None),
    "cart bridge, lug": (None, None, None),
    "lift motor": ("lift_motor", "bought", "NEMA 17 in the base trough, left of the mast; turns the lift screw"),
    "coupler": ("coupler", "bought", "flexible coupler, motor shaft to lift screw"),
    "lift screw": ("lift_screw", "bought", "T8 leadscrew beside the mast, level with its top"),
    "mast": ("mast", "bought", "one-piece 2020 column standing on the cart; its top runs under the top guide rail"),
    # the mast loop (T-0406): drawn link by link by _loops(); these boxes are the room it needs over the lift's whole travel
    "mast umbilical": (None, None, None), **{f"mast umbilical, bend {k}": (None, None, None) for k in range(1, 8)},
    # what holds the two loops' ends (T-0406): the loop arm and the mast loop's foot are LOOPS below; the post is the track motor
    # mount's, the tongue the reach motor mount's
    **{f"loop arm, {k}": (None, None, None) for k in ("foot", "nuts", "post", "beam", "leg", "sole")}, "wall-end web, post": (None, None, None), "wall-end web, tab": (None, None, None),
    "mast loop foot, flange": (None, None, None), "mast loop foot, plate": (None, None, None), "reach motor mount, tongue": (None, None, None), "reach motor mount, tab": (None, None, None),
    "lift plate": ("lift_carriage", "bought", "the kit's 65.5 x 65.5 x 3 gantry plate on its V-wheels, 1.5 mm in front of the mast (ADR-0016 C7 item 8)"),
    "lift wheels, left": ("lift_wheels_left", "bought", "V-wheels on the mast's left face"),
    "lift wheels, right": ("lift_wheels_right", "bought", "V-wheels on the mast's right face"),
    "reach motor": ("reach_motor", "bought", "NEMA 11 (11HS20-0674S) riding the lift beside the plate on the cap side, shaft up; "
                                             "drives the head along the beam (ADR-0016 Amendment 3, C3)"),
    "reach motor mount": (None, None, None), "reach motor mount, flange": (None, None, None),   # drawn: BRIDGE below (T-0248)
    # the reach guide and drive (ADR-0016 Amendment 3), drawn by parts/beam_root.py (T-0168): these envelopes are filled
    # by the drawn pieces in REACH below and get no box of their own
    "beam band": (None, None, None), "beam root clamp": (None, None, None), "reach drive": (None, None, None),
    "beam root block": (None, None, None), "beam root block, hook": (None, None, None), "beam root block, lip": (None, None, None), "reach pulley": (None, None, None),
    "beam root block, arm": (None, None, None), "beam root block, neck": (None, None, None),     # the lift nut's arm, one print with the block (T-0365)
    "beam root block, neck's back": (None, None, None), "beam root block, root": (None, None, None),
    "z home switch": (None, None, None),     # the Z home switch's cradle, drawn on the root block (T-0182); the switch is demo's
    "y home switch": (None, None, None),     # the reach's home switch on its seat on the same block (T-0417); the switch is demo's
    # the track drive riding the cart (ADR-0027 Amendment 1, T-0190): the motor is dressed as bought by cad/bought; the
    # pinion and the printed mount are drawn by parts/track_motor_mount.py (TRACK below) and get no box of their own
    "track motor": ("track_motor", "bought", "17HS15-1504S1 riding the cart, shaft down, under the rear pocket row beyond the reach motor; "
                                             "turns the pinion on the rack in the bases (ADR-0027 Amendment 1, ICD-01 section 6)"),
    "track pinion": (None, None, None), "track motor mount": (None, None, None),
    # the wall-end switch behind the track motor and the web that carries it (T-0305), drawn by the same file (TRACK below)
    "wall-end web": (None, None, None), "wall-end web, head": (None, None, None),
    "wall-end switch": (None, None, None), "wall-end lever": (None, None, None),
    "head": ("pick_head", "printed", "head carriage, plunger and suction cup: 40 mm from cup lip to the beam (T-0060 draws it)"),
}
# The head is drawn (T-0060): parts/pick_head.py draws its pieces and checks them inside the envelope "head", which
# stays the box the collision sweep and the demo's bought parts are placed by. The cage keeps the envelope's id.
HEAD = {
    # piece in pick_head.in_place(): (manifest part, print file stem, note)
    "pick_head": ("pick_head", "pick_head", "P-003 cage: the plunger's lip and guide, the switch's slotted shelf; hangs from the mount plate on two M3 screws and one M2"),
    "pick_head_plunger": ("pick_head_plunger", "pick_head_plunger", "P-003 plunger: the cup and the tube's fitting screw into it; carries the switch "
                          "ramp, the spring's tube and the two post legs; rises 4 mm, the switch trips at 1 mm"),
    "pick_head_mount": ("pick_head_mount", "pick_head_mount", "P-003 mount plate: bolted to the reach carriage's face (b); seats the spring beside "
                        "the carriage and clamps the reach belt's inner strand, both in the band under the flat"),
    # one print, two ways round, so two meshes: the page draws translations only (as bin_keeper)
    "peel_post_left": ("peel_post_2_5_left", "peel_post_2_5", "P-004 peel post, the 2.5 mm variant, tip outward (2 and 3 mm are the bench's other two)"),
    "peel_post_right": ("peel_post_2_5_right", "peel_post_2_5", "P-004 peel post, the same print as the left one turned half round, tip outward"),
}
# The reach guide and drive (T-0168): piece in beam_root.in_place() -> (manifest part, kind, bought model module or None, note).
# Pieces of one shape share a part. The carriage rides with the head; every other piece rides the lift.
REACH = {
    "beam": ("beam", "bought", None, "the beam: 3/32 x 1-1/4 in (2.381 x 31.75 mm) ground O-1 steel flat, y 18.5 to 210, screwed to "
                                     "the root block from y 180 back; the rail hangs under it (ADR-0016 Amendment 3, C1)"),
    "reach_shim": ("reach_shim", "bought", None, "0.5 mm steel shim strip between rail and flat: the idlers' 8.5 mm under the flat"),
    "reach_rail": ("reach_rail", "bought", "mgn7", "LDO MGN7H-1R-150 rail, 150 mm, hung upside down at x -4.5 from the cup's axis"),
    "reach_carriage": ("reach_carriage", "bought", "mgn7", "its MGN7H carriage, preload Z1; the head's mount plate is bolted to its face"),
    "beam_root": ("beam_root", "printed", None, "P-028 root block: two columns carry the flat in the band; its body stands in "
                                                "front of the lift plate, hooks over its top and goes down its face as a lip; bosses carry the corner idlers; an arm toward the tower carries the lift nut"),
    "root_washer_left": ("root_washer", "bought", "washer_m3", "M3 washer under the head of the root block's M3 into the lift plate (T-0358); the screws are not drawn"),
    "root_washer_right": ("root_washer", "bought", "washer_m3", None),
    "reach_idler_tip": ("reach_idler", "bought", "f623zz", "idler: two F623ZZ back to back on a 3 mm pin pressed through the flat"),
    "reach_idler_corner_outer": ("reach_idler", "bought", "f623zz", None),
    "reach_idler_corner_inner": ("reach_idler", "bought", "f623zz", None),
    "reach_pin_tip": ("reach_pin_tip", "bought", "dowel", "3 x 10 mm dowel pin: the tip idler's axle, pressed into the flat"),
    "reach_pin_corner_outer": ("reach_pin_corner", "bought", "dowel", "3 x 16 mm dowel pin: a corner idler's axle, in the root block's boss"),
    "reach_pin_corner_inner": ("reach_pin_corner", "bought", "dowel", None),
    "reach_pulley": ("reach_pulley", "bought", "gt2_16t", "GT2 16-tooth pulley, 5 mm bore, on the NEMA 11's shaft"),
    "reach_belt": ("reach_belt", "bought", None, "6 mm GT2 belt, the L-shaped loop: along the beam, round the tip idler, turned 90 "
                                                 "degrees at the root by the two corner idlers to the pulley; the head clamps its inner strand"),
}
# The track drive (T-0190): piece in track_motor_mount.in_place() -> (manifest part, kind, note).
TRACK = {
    "track_motor_mount": ("track_motor_mount", "printed", "track motor mount (no P-number yet: T-0202): an 8 mm plate under the motor's face, "
                                                          "four M3 from below in counterbores, and an arm onto the cart bridge's lug "
                                                          "and against its cap-side face, two M3 down through it into nuts in the lug; behind the "
                                                          "motor a slotted web carries the wall-end switch (T-0305)"),
    "track_pinion": ("track_pinion", "bought", "KHK SS1-20A, module 1, 20 teeth, on the track motor's shaft, hub up; meshes with the rack "
                                               "in every base at 0.45 mm of backlash (axis y 203.62, ICD-01 section 6)"),
    "wall_end_switch": ("wall_end_switch", "bought", "wall-end switch: a D2F-01FL on edge behind the track motor, two M2 x 10 through its web's slots; "
                                                     "the end cap's striker leaf trips it 5 mm past the last column, and the travel is the "
                                                     "column count (ICD-01 section 6, T-0305)"),
    "wall_end_lever": ("wall_end_lever", "bought", "the wall-end switch's hinge lever, toward the cap, drawn at rest"),
}
# The cart bridge and the reach motor mount (ADR-0016 Amendment 3 C7, T-0248): piece -> (manifest part, kind, group, note).
BRIDGE = {
    "cart_bridge": ("cart_bridge", "printed", "cart", "P-030 cart bridge: grips the bought plate's rear edge (ledge over, stem under between "
                    "the wheels, one M5 through the plate's own middle hole), rises as a web 2 mm in front of the root block's lip, holds the mast's lowest "
                    "28.3 mm in a socket in its foot (two M5 on washers into the column's front slot), the lift motor under a shelf tied in "
                    "by a rib (three M3), and the track motor mount's arm on a lug"),
    "reach_motor_mount": ("reach_motor_mount", "printed", "lift", "P-029 reach motor mount: a 4.5 mm plate on the NEMA 11's face "
                          "(pilot in a blind recess, four M2.5) and a flange screwed along x to the root block's side face by two "
                          "M2.5 into nuts in the block; the mast loop's moving end is tied to a tongue on its cap side (T-0406)"),
}
# The cable loops (T-0406): what holds their ends on the cart, printed. The chains themselves are placed by _loops().
LOOPS = {
    "loop_arm": ("P-034 loop arm: on the track motor mount's arm (two M3 x 16 into nuts in its underside), up in front of the corridor, "
                 "over the track rail and down to a sole the track loop's moving end is tied under"),
    "mast_loop_foot": ("P-035 mast loop's foot: an angle on the wall-end web's post (two M2 x 10), its plate between the mast loop's legs; "
                       "the fixed end is tied to it over the track motor"),
}
RIDES = {"cart": ["X"], "lift": ["X", "Z"], "head": ["X", "Z", "Y"]}
# What rides the top guide rail (ADR-0016 Amendment 2, drawn by T-0147) is drawn as itself, not as its two envelopes:
# parts/mast_cap.py draws the printed cap and places the bought pin and bearings; retriever_envelope.verify() holds them
# inside the envelopes "mast cap" and "top follower" and on the rail's rear lip.
FOLLOWER = {
    # piece in mast_cap.in_place(): (manifest part, kind, note)
    "mast_cap": ("mast_cap", "printed", "P-027, mast cap: pressed onto the column's top by two prongs in its front and rear slots; "
                                       "carries the roller's pin and a backstop tongue 0.3 mm in front of the rail's rear lip (O-3)"),
    "follower_pin": ("follower_pin", "bought", "2 x 10 mm steel dowel pin, pressed 5 mm into the mast cap: the roller's axle"),
    "follower_bearing_lower": ("follower_bearing", "bought", "MR52ZZ bearing, one of two stacked on the pin: the roller that runs on the "
                                                             "top guide rail's rear lip (O-3)"),
    "follower_bearing_upper": ("follower_bearing", "bought", None),
}


# The screen on the lift tower's front (ADR-0025, drawn by T-0144): parts/screen_frame.py draws the printed frame, places
# the display as bought (cad/bought/touch_display2.py) and draws the flat cable's way to the Pi.
SCREEN = {
    # piece in screen_frame.in_place(): (manifest part, kind, note)
    "screen_frame": ("screen_frame", "printed", "the screen's frame (no P-number yet: T-0106's list is numbering the shell): fixed by four M3 x 8 screws to the lower tower segment "
                                                "only, 1 mm clear of the upper one, so stacking needs no tools and it carries nothing between them"),
    "touch_display": ("touch_display", "bought", "Raspberry Pi Touch Display 2, 5-inch, upright (ADR-0025), on four M2.5 screws into the frame"),
    "display_cable": ("display_cable", "bought", "457 mm flat cable, display to the Pi's DSI socket (ICD-02 section 5); drawn along its "
                                                 "route: slot, inside of the tower front left of the well, tower base, the side port, the Pi"),
}


def _screen():
    """(parts, instances, solids) of the screen's frame, the display and its cable, where they sit on the tower."""
    import screen_frame as SF
    from bought import _model, drawn_model, touch_display2 as TD
    from build123d import Pos
    parts, instances, solids = {}, [], {}
    for piece, placed in SF.in_place().items():
        name, kind, note = SCREEN[piece]
        lo = _bbox(placed)[0]
        local = Pos(-lo[0], -lo[1], -lo[2]) * placed
        solids[name], solids["@" + piece] = local, placed
        parts[name] = {"kind": kind, "fidelity": "designed", "mesh": f"meshes/{name}.glb", "print_file": None,
                       "source": "cad/parts/screen_frame.py", "bbox_mm": _bbox(local), "note": note}
        if kind == "printed":
            parts[name]["print_file"] = "screen_frame.stl"
        elif name == "touch_display":
            parts[name]["model"] = _model("Raspberry Pi Touch Display 2, 5-inch", "touch_display2", "S-043", TD.EVIDENCE, TD.ENVELOPE, TD.COLOUR)
        else:
            parts[name]["model"] = drawn_model("Flex cable for a Raspberry Pi display, 457 x 16 mm, Adafruit 1730", "cad/parts/screen_frame.py", "S-056",
                                               f"{SF.CABLE_LIMIT:g} x {SF.CABLE_W:g} mm [verified: https://www.adafruit.com/products/1730, 2026-12-09]; drawn along its route, "
                                               f"{SF.CABLE_T:g} mm thick with its fold [assumed]", (SF.CABLE_LIMIT, SF.CABLE_W, SF.CABLE_T), (0.90, 0.90, 0.88, 1.0))
            parts[name]["note"] += f"; {SF.cable_length():.0f} mm of route with the bends, {SF.CABLE_LIMIT - SF.cable_length():.0f} mm folded in the tower base"
        instances.append({"id": piece, "part": name, "module": "tower", "position_mm": lo, "rotation_deg": [0, 0, 0],
                          "moves_with": None})
    return parts, instances, solids


def _loops(P):
    """(parts, instances, solids) of the two cable chains and the two prints that hold them (T-0406), at the reference pose.

    A chain changes its shape as the machine moves, which no other part does. Its part carries `loop` (the law the page rolls
    the links by) and `room_mm`, the boxes it stays inside over every move, which the collision sweep takes instead of the
    links' boxes at this one pose. The track loop's instance stands (`moves_with` null): only its moving end rides the cart."""
    import _loops as L
    import loop_arm
    import mast_loop_foot
    import retriever_envelope as R
    from bought import _model, drag_chain as DC
    from build123d import Pos
    x, b = R.X_WELL, R.b_travel(0)
    parts, instances, solids = {}, [], {}
    tr, ma = L.track(x), L.mast(x, b)
    at = lambda bx: [_r(v) for v in (bx[0], bx[2], bx[4], bx[1], bx[3], bx[5])]   # noqa: E731
    rooms = {"base_umbilical": [at(bx) for bx in L.track_room(P.BLOCKS_WIDE)],
             "mast_umbilical": [at(R._shift(bx, x)) for n, bx in R.CART.items() if n.startswith("mast umbilical")]}
    rows = (("base_umbilical", tr, "track", "base", None, L.data(tr, None, "track"),
             "track loop: 30 links, 600 mm of the 10 x 10 mm cable chain flat on the starter's floor (ADR-0027 section 4); fixed end tied up "
             "under the board's deck, moving end under the loop arm on the cart"),
            ("mast_umbilical", ma, "mast", "retriever", RIDES["cart"], L.data(ma, "track", "lift"),
             "mast loop: 13 links, 217 mm of a 7 x 7 mm cable chain standing over the track motor, bend up; foot tied to the mast loop's "
             "foot, moving end to the reach motor mount. The 10 x 10 chain does not fit where ICD-02 has this loop (T-0406)"))
    for iid, lp, what, module, moves, data, note in rows:
        c, placed = DC.CHAINS[lp["size"]], L.solid(lp)
        lo = _bbox(placed)[0]
        solids[iid], solids["@" + iid] = Pos(-lo[0], -lo[1], -lo[2]) * placed, placed
        parts[iid] = {"kind": "bought", "fidelity": "designed", "mesh": f"meshes/{iid}.glb", "print_file": None,
                      "source": "cad/parts/_loops.py", "bbox_mm": _bbox(solids[iid]), "note": note, "loop": data, "room_mm": rooms[iid],
                      "model": _model(f"Cable drag chain, {lp['size'].replace('x', ' x ')} mm inside, bend R{c['r']:g}", "drag_chain", c["bom"], c["evidence"],
                                      (c["pitch"], c["h"], c["w"]), DC.COLOUR)}
        instances.append({"id": iid, "part": iid, "module": module, "position_mm": lo, "rotation_deg": [0, 0, 0], "moves_with": moves})
    for piece, mod in (("loop_arm", loop_arm), ("mast_loop_foot", mast_loop_foot)):
        placed = mod.in_place(x)[piece]
        lo = _bbox(placed)[0]
        solids[piece] = Pos(-lo[0], -lo[1], -lo[2]) * placed
        parts[piece] = {"kind": "printed", "fidelity": "designed", "mesh": f"meshes/{piece}.glb", "print_file": f"{piece}.stl",
                        "source": f"cad/parts/{piece}.py", "bbox_mm": _bbox(solids[piece]), "note": LOOPS[piece] + ". " + mod.PRINT_NOTE}
        instances.append({"id": piece, "part": piece, "module": "retriever", "position_mm": lo, "rotation_deg": [0, 0, 0], "moves_with": RIDES["cart"]})
    return parts, instances, solids


def _retriever(P):
    """(parts, instances, solids) of the retriever at the manifest's reference pose (parked in the well on level 0,
    head at the home end of the beam, lift at travel height), as `retriever_envelope.retriever()` places it."""
    import retriever_envelope as R
    cup_y = R.ROW_REAR + P.REACH_HOME_TO_REAR_ROW_MM                     # 155.5: Y = 0, the home end of the beam
    drawn = R.retriever(R.X_WELL, R.b_travel(0), cup_y, card=False)
    names = [n for n, _, _ in drawn]
    if sorted(names) != sorted(list(RETRIEVER) + list(R.FOLLOWER)):
        raise ValueError(f"retriever_envelope.py draws {sorted(set(names) ^ set(RETRIEVER) ^ set(R.FOLLOWER))} that RETRIEVER "
                         "does not name, or the other way round: register every envelope here")
    parts, instances, solids = _follower(R)
    for env, group, bx in drawn:
        if env in R.FOLLOWER:
            continue
        if env == "head":
            _head(bx, parts, instances, solids)
            continue
        if env == "beam band":
            _reach(R, bx, cup_y, parts, instances, solids)
        if env == "track motor mount":
            _track(bx, parts, instances, solids)
        if env == "cart bridge, web":
            _bridge("cart_bridge", (bx[0] + bx[1]) / 2, 0.0, parts, instances, solids)
        if env == "reach motor mount":
            _bridge("reach_motor_mount", bx[0] - R.S.MOUNT_LAP[1], bx[4] - R.S.R11_FACE, parts, instances, solids)
        name, kind, note = RETRIEVER[env]
        if name is None:
            continue
        lo, hi = [_r(v) for v in (bx[0], bx[2], bx[4])], [_r(v) for v in (bx[1], bx[3], bx[5])]
        size = [_r(h - l) for l, h in zip(lo, hi)]
        solids[name] = _shell().box(0.0, size[0], 0.0, size[1], 0.0, size[2])
        parts[name] = {"kind": kind, "fidelity": "designed", "mesh": f"meshes/{name}.glb", "print_file": None,
                       "source": "cad/parts/retriever_envelope.py", "envelope": env, "bbox_mm": [[0.0, 0.0, 0.0], size],
                       "note": note + "; drawn as its envelope, the box the real part must stay inside [assumed sizes]"}
        instances.append({"id": name, "part": name, "module": "retriever", "position_mm": lo, "rotation_deg": [0, 0, 0],
                          "moves_with": RIDES[group]})
    _gantries(R, parts, instances, solids)
    # the lift motor's shaft is cut by hand and its flat filed on (ADR-0016 Amendment 3 C8, T-0374); bought.dress() draws it so
    parts["lift_motor"]["shaft_cut_mm"] = (R.S.SHAFT_CUT, R.S.LM_RING_H + R.S.FLAT_TO_RING)
    return parts, instances, solids


def _gantries(R, parts, instances, solids):
    """The two gantry kits (S-024) as bought, in place of their boxes (T-0453): the plates with their holes, as retriever_envelope.py draws
    them for its own checks, and each side's pair of wheels on its axles. A plate fills its box exactly. A pair of wheels does not: it
    dips into the rail's groove, and its axles pass through the plate and end in a lock nut, so it says `replaces_envelope`, as the head does."""
    from bought import _model, drawn_model, v_wheel as V
    from build123d import Plane, Pos, Rot
    S, x, b, pair = R.S, R.X_WELL, R.b_travel(0), V.build(2 * R.S.KP_ROW)
    track = lambda side: Pos(x - S.KP_ROW, R.TRACK_Y + side * S.KP_COL, R.CART_Z[0]) * Rot(180, 0, 0) * pair   # noqa: E731
    lift = lambda side: Plane(origin=(x + side * S.KP_COL, R.PLATE_Y[1], b + S.LC_AXLE[1]), x_dir=(0, 0, 1), z_dir=(0, 1, 0)).location * pair   # noqa: E731
    placed = {"track_cart": Pos(x, 0, 0) * R.cart_plate(), "lift_carriage": Pos(x, 0, b) * R.lift_plate(),
              "track_wheels_front": track(-1), "track_wheels_rear": track(1), "lift_wheels_left": lift(-1), "lift_wheels_right": lift(1)}
    plate = drawn_model("V-slot gantry plate 20 mm, from VXB's gantry kit SUPPORT-PLATE-SET-BLACK", "cad/parts/retriever_envelope.py", "S-024",
                        f"{S.PLATE_READ_T:g} mm thick, {S.KP_SIDE:g} mm square [verified: {V.KIT}, 2026-12-29]; its holes off another seller's sheet of this pattern "
                        "[verified: https://handsontec.com/dataspecs/linear%20motion/V-Slot%20Gantry%20Plate-20mm.pdf, 2026-12-22]; that S-024's plate has them "
                        "is [assumed: read off the seller's pictures, finding T-0539], B-002 step 45", (S.KP_SIDE, S.KP_SIDE, S.PLATE_READ_T), (0.10, 0.10, 0.11, 1.0))
    wheels = _model("Two V-wheels on their axles, from VXB's gantry kit SUPPORT-PLATE-SET-BLACK", "v_wheel", "S-024", V.EVIDENCE, V.envelope(2 * S.KP_ROW), V.COLOUR)
    for name, solid in placed.items():
        part, lo = parts[name], _bbox(solid)[0]
        solids[name] = Pos(-lo[0], -lo[1], -lo[2]) * solid
        next(i for i in instances if i["id"] == name)["position_mm"] = lo
        note = part["note"].split("; drawn as its envelope")[0]
        part.update(bbox_mm=_bbox(solids[name]))
        if "wheels" in name:
            part.update(model=dict(wheels), source="cad/bought/v_wheel.py", replaces_envelope=part.pop("envelope"),
                        note=note + ", a pair on their axles: low head, plate, 6 mm spacer, wheel, lock nut")
        else:
            part.update(model=dict(plate), note=note)


def _reach(R, beam_bx, cup_y, parts, instances, solids):
    """The drawn reach guide and drive (T-0168) where the envelope "beam band" stands: mast at its centre, b at its base."""
    import beam_root as BR
    from bought import _model, dowel, drawn_model, f623zz, gt2_16t, mgn7, washer_m3
    from build123d import Pos
    x, b = (beam_bx[0] + beam_bx[1]) / 2, beam_bx[4]
    here, steel = "cad/parts/beam_root.py", (0.60, 0.61, 0.63, 1.0)
    drawn = {                                         # by the part's name: stock cut to our length, drawn by beam_root.py itself (T-0453)
        "beam": drawn_model("Ground flat stock, Starrett 53981, 3/32 x 1-1/4 in O-1 steel, cut and drilled", here, "S-046",
                            f"{BR.FLAT_T:.3f} x {BR.FLAT_W:g} mm [verified: https://mutualscrew.com/products/3-32-x-1-1-4-x-18-precision-ground-flat-stock-"
                            f"aisi-o-1-oil-hardened-steel_53981, 2026-12-05]; cut to {BR.FLAT_Y[1] - BR.FLAT_Y[0]:g} mm of its 18 in, holes drilled by the builder "
                            "(ADR-0016 Amendment 3)", (BR.FLAT_W, BR.FLAT_Y[1] - BR.FLAT_Y[0], BR.FLAT_T), steel),
        "reach_shim": drawn_model("Shim stock, Precision Brand 16590, 0.020 in steel, a strip cut from it", here, "S-071",
                                  "0.51 mm thick [verified: https://www.zoro.com/precision-brand-shim-stock-roll-cold-low-steel-00200-in-16590/i/G2764221/, "
                                  f"2026-12-11], drawn {BR.S.RAIL_SHIM:g}; cut to the rail, {mgn7.RAIL_L:g} x {mgn7.RAIL_W:g} mm",
                                  (mgn7.RAIL_W, mgn7.RAIL_L, BR.S.RAIL_SHIM), steel),
        "reach_belt": drawn_model("GT2 timing belt, 6 mm, Gates LL-2GT-6 RF, one open length clamped into a loop", here, "S-070",
                                  f"2 mm pitch, {BR.BELT_W:g} mm wide [verified: https://west3d.com/products/gates-gt2-open-belt-ll-2gt-6-6mm-wide-voron-v0-v1-v2-switchwire, "
                                  f"2026-12-25]; {BR.BELT_T:g} mm thick, teeth included [assumed]; drawn as a plain ribbon round its pulleys",
                                  (BR.BELT_T, BR.belt_length(), BR.BELT_W), (0.12, 0.12, 0.13, 1.0)),
    }
    models = {
        "mgn7": lambda piece: _model("MGN7H miniature rail and carriage, LDO MGN7H-1R-150 (Z1)", "mgn7", "S-045", mgn7.EVIDENCE,
                                     mgn7.RAIL_ENVELOPE if piece == "reach_rail" else mgn7.BLOCK_ENVELOPE, mgn7.COLOUR),
        "f623zz": lambda piece: _model("Idler: two F623ZZ flanged bearings", "f623zz", "S-053", f623zz.EVIDENCE, f623zz.ENVELOPE, f623zz.COLOUR),
        "gt2_16t": lambda piece: _model("GT2 pulley, 16 teeth, 5 mm bore", "gt2_16t", "S-052", gt2_16t.EVIDENCE, gt2_16t.ENVELOPE, gt2_16t.COLOUR),
        "washer_m3": lambda piece: _model("Flat washer M3, DIN 125-1A", "washer_m3", "F-022", washer_m3.EVIDENCE, washer_m3.ENVELOPE, washer_m3.COLOUR),
    }
    for which, length in (("tip", BR.TIP_PIN_L), ("corner", BR.CORNER_PIN_L)):
        bom, evidence = dowel.row(BR.PIN_D, length)
        drawn["reach_pin_" + which] = _model(f"Dowel pin 3 x {length:g} mm, DIN 6325 / ISO 8734A", "dowel", bom, evidence, (BR.PIN_D, BR.PIN_D, length), dowel.COLOUR)
    for piece, placed in BR.in_place(x, b, cup_y).items():
        name, kind, module, note = REACH[piece]
        lo = _bbox(placed)[0]
        if name not in parts:
            local = Pos(-lo[0], -lo[1], -lo[2]) * placed
            solids[name] = local
            parts[name] = {"kind": kind, "fidelity": "designed", "mesh": f"meshes/{name}.glb",
                           "print_file": "beam_root.stl" if kind == "printed" else None,
                           "source": "cad/parts/beam_root.py", "bbox_mm": _bbox(local),
                           "note": note + (". " + BR.PRINT_NOTE if kind == "printed" else "")}
            if name in drawn or module:
                parts[name]["model"] = drawn[name] if name in drawn else models[module](piece)
        instances.append({"id": piece, "part": name, "module": "retriever", "position_mm": lo, "rotation_deg": [0, 0, 0],
                          "moves_with": RIDES["head" if piece in BR.RIDES_HEAD else "lift"]})


def _track(mount_bx, parts, instances, solids):
    """The drawn track drive (T-0190) where the envelope "track motor mount" stands: the mast at its x less the arm's start."""
    import track_motor_mount as TM
    from bought import _model, d2f, khk_ss1_20a as KHK, rotation_distance
    from build123d import Pos
    x = mount_bx[0] - TM.ARM_X0
    for piece, placed in TM.in_place(x).items():
        name, kind, note = TRACK[piece]
        lo = _bbox(placed)[0]
        local = Pos(-lo[0], -lo[1], -lo[2]) * placed
        solids[name] = local
        parts[name] = {"kind": kind, "fidelity": "designed", "mesh": f"meshes/{name}.glb",
                       "print_file": "track_motor_mount.stl" if kind == "printed" else None,
                       "source": "cad/parts/track_motor_mount.py", "bbox_mm": _bbox(local), "note": note}
        inst = {"id": piece, "part": name, "module": "retriever", "position_mm": lo, "rotation_deg": [0, 0, 0], "moves_with": RIDES["cart"]}
        if piece == "track_pinion":
            parts[name]["model"] = _model("KHK SS1-20A spur gear, module 1, 20 teeth", "khk_ss1_20a", "S-044", KHK.EVIDENCE, KHK.ENVELOPE, KHK.COLOUR)
            inst["turns"] = {"with": "X", "mm_per_turn": rotation_distance()["stepper_x"], "about": [0, 0, 1], "coupled_to": "track_motor_shaft",
                             "sense": {"positive_travel": "clockwise", "seen_from": "the shaft's tip",
                                       "tag": "[assumed] the page's convention, the same as the track motor's shaft it is on"},
                             "through_mm": [_r(x + TM.AXIS_X), _r(TM.AXIS_Y), 0.0],
                             "source": "simulation/klipper/config/machine.cfg [stepper_x] rotation_distance"}
        elif piece == "wall_end_switch":
            parts[name]["model"] = _model("Omron D2F-01FL micro switch, hinge lever", "d2f", "S-015", d2f.EVIDENCE, d2f.ENVELOPE, d2f.COLOUR)
        elif piece == "wall_end_lever":
            parts[name]["model"] = _model("Omron D2F-01FL: its hinge lever", "d2f", "S-015", d2f.EVIDENCE,
                                          (d2f.LEVER_L, d2f.LEVER_W, d2f.LEVER_T), d2f.LEVER_COLOUR)
        instances.append(inst)


def _bridge(piece, x, b, parts, instances, solids):
    """The drawn cart bridge (mast at x) or reach motor mount (mast at x, lift at b), T-0248."""
    import cart_bridge as CB
    import reach_motor_mount as RM
    from build123d import Pos
    name, kind, group, note = BRIDGE[piece]
    mod = CB if piece == "cart_bridge" else RM
    placed = CB.in_place(x)[piece] if piece == "cart_bridge" else RM.in_place(x, b)[piece]
    lo = _bbox(placed)[0]
    local = Pos(-lo[0], -lo[1], -lo[2]) * placed
    solids[name] = local
    parts[name] = {"kind": kind, "fidelity": "designed", "mesh": f"meshes/{name}.glb", "print_file": f"{piece}.stl",
                   "source": f"cad/parts/{piece}.py", "bbox_mm": _bbox(local), "note": note + ". " + mod.PRINT_NOTE}
    instances.append({"id": piece, "part": name, "module": "retriever", "position_mm": lo, "rotation_deg": [0, 0, 0],
                      "moves_with": RIDES[group]})


def _head(bx, parts, instances, solids):
    """The drawn head (T-0060) where the envelope `bx` stands: the cup's axis at its centre, its top at b."""
    import pick_head as PH
    from build123d import Pos
    x, cup_y, b = (bx[0] + bx[1]) / 2, (bx[2] + bx[3]) / 2, bx[5]
    for piece, placed in PH.in_place(x, cup_y, b).items():
        name, stem, note = HEAD[piece]
        lo = _bbox(placed)[0]
        if name not in parts:
            local = Pos(-lo[0], -lo[1], -lo[2]) * placed
            solids[name] = local
            parts[name] = {"kind": "printed", "fidelity": "designed", "mesh": f"meshes/{name}.glb", "print_file": f"{stem}.stl",
                           "source": "cad/parts/pick_head.py", "bbox_mm": _bbox(local), "note": note}
            if piece == "pick_head":
                parts[name]["replaces_envelope"] = "head"   # not "envelope": the cage is drawn, not a see-through box
        instances.append({"id": piece, "part": name, "module": "retriever", "position_mm": lo, "rotation_deg": [0, 0, 0],
                          "moves_with": RIDES["head"]})
    for stem in ("peel_post_2", "peel_post_3"):          # B-002's other two variants: printed and listed, not fitted
        local = PH.PIECES[stem]()
        solids[stem] = local
        parts[stem] = {"kind": "printed", "fidelity": "designed", "mesh": f"meshes/{stem}.glb", "print_file": f"{stem}.stl",
                       "source": "cad/parts/pick_head.py", "bbox_mm": _bbox(local),
                       "note": f"P-004 peel post, the {stem[-1]} mm variant for bench B-002; not fitted (the wall carries the 2.5 mm one)"}


# What holds the lens's film (P-036, T-0472; parts/lens_film_cap.py).
LENS_HOLDER = {
    "lens_film_cap": "P-036 lens film cap: a square socket dropped over the camera's 10.8 mm lens holder, resting on its flat top, with a cup in "
                     "which lens_film_ring turns; nothing of it touches the barrel, which moves to focus",
    "lens_film_ring": "P-036 lens film ring: carries the lens's square of film in its underside and turns in lens_film_cap; two sprung arms "
                      "hold it at the angle it is left at, crossed with the strips' film. Drawn with its arms pressed in",
}


def _station(B):
    """(parts, instances, solids) of the photo station's bought parts where cad/parts/photo_station.py seats them in bay 1
    (T-0217): the camera with its lens on four bosses and its flat cable to the Pi (T-0274), the two 75 mm strips in their channels. Bought, in drawn seats, so
    designed. The camera's lens is part of S-002 and of its model (a body of its own, so the page can tell it apart)."""
    import photo_station as PH
    from bought import _model, camera_module3 as CM, cob_strip as CS, drawn_model, polarising_film as PF
    from build123d import Pos
    parts, instances, solids = {}, [], {}
    cx, cy = B.bay_1()
    cam = Pos(*PH.camera_at(cx, cy))
    placed = {"camera": cam * CM.board(), "camera_lens": cam * CM.lens()}
    for i, at in enumerate(PH.strips_at(cx, cy)):
        placed[f"light_strip{i}"] = Pos(*at) * CS.build()
    rows = {
        "camera": ("camera", _model("Raspberry Pi Camera Module 3, standard lens: board", "camera_module3", "S-002", CM.EVIDENCE,
                                    CM.ENVELOPE, CM.COLOUR),
                   "Camera Module 3 (S-002) on four M2 x 10 socket head screws (F-008) into bay 1's bosses, lens up, its flat cable leaving the "
                   "board's +x edge (drawn as its own part, camera_cable: ADR-0013 Amendment 3, T-0274)"),
        "camera_lens": ("camera_lens", _model("Raspberry Pi Camera Module 3, standard lens: lens and its holder", "camera_module3", "S-002",
                                              CM.EVIDENCE, CM.LENS_ENVELOPE, CM.LENS_COLOUR),
                        "the camera's lens and holder (part of S-002): lens face at Z 30.0, 112.8 mm under the held card; a linear "
                        "polariser sits over it (ICD-06 section 1), in lens_film_cap and lens_film_ring"),
    }
    for i in range(2):
        rows[f"light_strip{i}"] = ("light_strip", _model("5 V COB LED strip, 5 mm, 75 mm cut", "cob_strip", "S-004", CS.EVIDENCE,
                                                        CS.ENVELOPE, CS.COLOUR),
                                   "75 mm of S-004 face up in a seat channel in bay 1, centred 29.9 mm either side of the lens axis "
                                   "(the channel allows 29.7 to 29.95), face at Z 32.0; a diffuser and a polarising film lie over it")
    import _camera_cable as CC
    route = (cx, cy, B.CAM_SLOT)
    placed["camera_cable"] = CC.solid(*route)
    ribbon = drawn_model("Camera Module 3's own flat cable, 200 x 16 mm", "cad/parts/_camera_cable.py", "S-002",
                         f"{CC.LENGTH:g} mm long, {CC.W:g} mm wide, {CC.T:g} mm thick at its stiffened ends [verified: https://pip-assets.raspberrypi.com/categories/"
                         "786-raspberry-pi-camera-module-3/documents/RP-008146-DS-1-standard-camera-cable-200mm-reference-drawing.pdf, 2026-12-22]; drawn that "
                         "thick all along its route", (CC.LENGTH, CC.W, CC.T), (0.90, 0.90, 0.88, 1.0))
    for iid, (at, (fx, fy)) in PH.films_at(cx, cy).items():                   # the polarising film, three pieces of S-078 (T-0453)
        placed[iid] = Pos(*at) * PF.build(fx, fy)
        lens = iid == "lens_film"
        rows[iid] = ("lens_film" if lens else "strip_film",
                     _model(f"Polarising film, United Scientific PLF030: {'the lens' if lens else 'a light strip'}'s piece", "polarising_film", "S-078", PF.EVIDENCE,
                            (fx, fy, PF.T), PF.COLOUR),
                     f"{fx:g} x {fy:g} mm of S-078 " + (f"over the lens, turned 90 degrees to the strips' pieces (ICD-06 section 1), in the pocket under lens_film_ring, which turns "
                                                        f"in lens_film_cap (P-036, T-0472); {PH.LENS_FILM_GAP:g} mm over the lens tip, because the barrel moves when it focuses"
                                                        if lens else "in a light strip's channel in bay 1, on the 1 mm diffuser (P-002, not drawn), under the channel's rim"))
    rows["camera_cable"] = ("camera_cable", ribbon,
                            "the camera's own 200 mm flat cable (part of S-002), drawn along its route: out of the camera's socket, folded "
                            "forward over bay 1's floor, down through the bin's slot in front of y 128, forward under the bin over "
                            f"the Pi, folded toward +x, down into the Pi's camera socket; {CC.length(*route):.0f} mm used, every bend "
                            f"{CC.BEND_R:g} mm or more, two 45 degree folds pressed flat once at assembly (ADR-0013 Amendment 3, T-0274)")
    for iid, solid in placed.items():
        name, model, note = rows[iid]
        lo = _bbox(solid)[0]
        if name not in parts:
            local = Pos(-lo[0], -lo[1], -lo[2]) * solid
            solids[name] = local
            parts[name] = {"kind": "bought", "fidelity": "designed", "mesh": f"meshes/{name}.glb", "print_file": None,
                           "source": "cad/parts/_camera_cable.py" if name == "camera_cable" else "cad/parts/photo_station.py", "bbox_mm": _bbox(local),
                           "note": note, "model": model}
        solids["@" + iid] = solid
        instances.append({"id": iid, "part": name, "module": "bin-c0-l0", "position_mm": lo, "rotation_deg": [0, 0, 0],
                          "moves_with": None, "seated_in": "bin00"})
    import lens_film_cap as LF
    for name, solid in LF.in_place(cx, cy).items():
        lo = _bbox(solid)[0]
        local = Pos(-lo[0], -lo[1], -lo[2]) * solid
        solids[name], solids["@" + name] = local, solid
        parts[name] = {"kind": "printed", "fidelity": "designed", "mesh": f"meshes/{name}.glb", "print_file": f"{name}.stl",
                       "source": "cad/parts/lens_film_cap.py", "bbox_mm": _bbox(local), "note": LENS_HOLDER[name]}
        instances.append({"id": name, "part": name, "module": "bin-c0-l0", "position_mm": lo, "rotation_deg": [0, 0, 0],
                          "moves_with": None, "seated_in": "bin00"})
    return parts, instances, solids


def _follower(R):
    """(parts, instances, solids) of the mast cap, its pin and its two bearings, with the mast in the well (the reference
    pose). They ride the track. A bearing rolls on the rail's rear lip, once per 15.7 mm of travel; it is not given a
    `turns` block, because a plain ring turning about its own axis looks the same at every angle."""
    import mast_cap as MC
    from bought import _model, dowel, mr52zz
    from build123d import Pos
    parts, instances, solids = {}, [], {}
    for piece, placed in MC.in_place(R.X_WELL).items():
        name, kind, note = FOLLOWER[piece]
        lo = _bbox(placed)[0]
        if name not in parts:
            local = Pos(-lo[0], -lo[1], -lo[2]) * placed
            solids[name] = local
            parts[name] = {"kind": kind, "fidelity": "designed", "mesh": f"meshes/{name}.glb", "print_file": None,
                           "source": "cad/parts/mast_cap.py", "bbox_mm": _bbox(local), "note": note}
            if kind == "printed":
                parts[name]["print_file"] = "mast_cap.stl"
            elif name == "follower_pin":
                parts[name]["model"] = _model("Dowel pin 2 x 10 mm, DIN 6325 / ISO 8734A", "dowel", *dowel.row(dowel.D, dowel.L), dowel.ENVELOPE, dowel.COLOUR)
            else:
                parts[name]["model"] = _model("MR52ZZ miniature ball bearing", "mr52zz", "S-054", mr52zz.EVIDENCE, mr52zz.ENVELOPE, mr52zz.COLOUR)
        instances.append({"id": piece, "part": name, "module": "retriever", "position_mm": lo, "rotation_deg": [0, 0, 0],
                          "moves_with": ["X"]})
    return parts, instances, solids


def _covers_off(B, instances, hosts):
    """Give every cover instance its way off (`comes_off`, T-0152) and return what holds the covers, for the manifest.

    The poses are bin_shell.COVER_OFF, the ones its verify() checks with every other piece in place; the force is
    lanes/cad/magnet_pull.py's. Nothing here is a number of its own."""
    sys.path.insert(0, str(HERE.parent / "lanes" / "cad"))
    import magnet_pull as MP
    force = MP.take_off_n()
    by_piece = {"lid": "lid plate", "tower_lid": "tower lid", "cap_lid": "cap lid", "back": "back cover (pulled back at its head)",
                "lid_first": "lid plate", "back_first": "back cover (pulled back at its head)"}
    tag = f"[derived from assumed: lanes/cad/magnet_pull.py, {MP.GRADE} Br {MP.BR:.2f} T assumed, scaled to the seller's {MP.SELLER_PULL_N} N at contact]"
    n = 0
    for inst in instances:
        piece = hosts.get(inst["id"])
        if piece not in B.COVER_OFF:
            continue
        poses = B.COVER_OFF[piece]
        inst["comes_off"] = {
            "poses": [[_r(a), _r(up), _r(back)] for a, up, back in poses],
            "pose_is": "[tilt_deg, lift_mm, back_mm] from where it sits: turned tilt_deg about the hinge (head toward +y), "
                       "then moved up and toward the back",
            "hinge_yz_mm": [_r(v) for v in B.COVER_HINGE] if any(p[0] for p in poses) else None,
            "tilt_about": [-1, 0, 0],
            "piece": piece,
            "take_off_n": round(force[by_piece[piece]], 1),
            "take_off_evidence": tag,
            "checked": "[measured in CAD: cad/parts/bin_shell.py verify() section 3b, every pose clear of every other piece]",
        }
        n += 1
    magnets = len(B.cover_magnets())
    return {"covers": n, "magnets": magnets, "magnet_mm": [_r(B.MAG_D), _r(B.MAG_T)],
            "magnet_evidence": "[verified: https://www.apexmagnets.com/magnets/6mm-x-3mm-disc-neodymium-magnets, 2026-12-05]",
            "pairs_per_cover": magnets // 2 // n if n else 0, "max_take_off_n": MP.MAX_LIFT_N,
            "max_take_off_evidence": "[assumed] ADR-0018: a cover comes off by hand under this",
            "about": "ADR-0018 and Tyler's override O-1: lids and back covers lift off, held by magnet pairs; grooves, the lid's "
                     "rib and lip and the rail's back face locate them (cad finding T-0124)"}


def pockets(B, P):
    """Where each grid position's pile sits, from the drawn bins: numbered as ICD-01 section 2, by column
    (`12 x column + 6 x level + 3 x row + k + 1`, T-0177; row 0 is the rear row), in id order. Roles from the enclosed
    layout. A test holds this against `twin.default_pockets()`."""
    tray_ids = {pid: i for i, pid in enumerate(P.TRAY_POCKETS)}
    out = []
    for column in range(P.BLOCKS_WIDE):
        for level in range(P.BLOCKS_HIGH):
            for row in range(B.NY):
                for k in range(B.NX):
                    col = column * B.NX + k
                    pid = P.BLOCKS_HIGH * B.NX * B.NY * column + B.NX * B.NY * level + B.NX * row + k + 1
                    on_tray = pid in tray_ids
                    role = "station" if pid in P.STATION_POCKETS else P.ENCLOSED_ROLES.get(pid, "storage")
                    out.append({
                        "id": pid, "label": f"L{level}-R{row}-C{col}", "role": role, "col": col, "row": row, "level": level,
                        "centre_mm": [_r((col // B.NX) * B.W + B.POCKET_X[col % B.NX]), _r(B.POCKET_Y[B.NY - 1 - row])],
                        "floor_z_mm": _r(level * B.H + (B.TRAY_DATUM if on_tray else B.FLOOR)),
                        "bin": f"bin{col // B.NX}{level}", "tray": f"tray{tray_ids[pid]}" if on_tray else None,
                    })
    return out


def build():
    """Returns (manifest, solids): `solids` maps a designed part's name to its solid in the part's own frame, and
    "@id" to each designed instance's solid in place (for the interference check)."""
    sys.path.insert(0, str(HERE.parent))
    from build123d import Pos
    from simulation.twin import params as P
    B = _shell()
    nx, nz = P.BLOCKS_WIDE, P.BLOCKS_HIGH
    parts, instances, solids = {}, [], {}
    for tag, piece, placed in B.wall_assembly():
        name, stem = PRINTED[piece]
        x, y, z = (_r(v) for v in placed.location.position)
        if name not in parts:
            local = Pos(-x, -y, -z) * placed
            solids[name] = local
            parts[name] = {"kind": "printed", "fidelity": "designed", "mesh": f"meshes/{name}.glb",
                           "print_file": f"{stem}.stl", "source": "cad/parts/bin_shell.py", "bbox_mm": _bbox(local),
                           "note": "clear pane: print in clear PETG (S-093); glued to the ledge behind it with S-073" if piece == "pane" else
                           "print in PETG (RK-11): the control board's tray and standoffs, 7 mm over the PLA floor" if piece == "board_tray" else ""}
        solids["@" + tag] = placed
        instances.append({"id": tag, "part": name, "module": _module(tag, piece), "unit": _unit(tag, piece, P.COLUMNS_MIN),
                          "position_mm": [x, y, z], "rotation_deg": [0, 0, 0], "moves_with": ["TRAY"] if piece == "tray" else None})
    # The two bought 2020 rails, drawn as the seats assume them (one slot each): designed, because the fit is checked.
    # Both are in pieces (ADR-0027): the starter's 543 mm and one 216 mm piece per add-on column, each flush with its
    # column's right face; the track rail's since T-0187, the top guide rail's since T-0252.
    rails = []
    for k, (x0, x1) in enumerate(B.track_rail_pieces()):
        rails.append(("track_rail" if k == 0 else "track_rail_addon", "track_rail" if k == 0 else f"track_rail_{k + 1}",
                      x0, x1, B.TRACK_Y, -B.BASE_H + B.TRACK_Z0, 1, "base",
                      "2020 rail in the base saddles, against the stop in the tower base; the cart runs on it" if k == 0 else
                      "2020 rail of an add-on column, on its own saddles and the left-hand base's seam saddle; its end touches "
                      "the piece before it and a leaf at its right-hand seat pushes it toward the tower (ADR-0027)"))
    for k, (x0, x1) in enumerate(B.top_rail_pieces()):
        rails.append(("top_guide_rail" if k == 0 else "top_guide_rail_addon", "top_guide_rail" if k == 0 else f"top_guide_rail_{k + 1}",
                      x0, x1, B.GUIDE_Y, nz * B.H, -1, "lid",
                      "2020 rail of the starter: its tower end in the top tower segment's socket, against the stop, held across "
                      "and up by the joint frames' ribs at x 216 and 432, the mast's roller in its bottom slot" if k == 0 else
                      "2020 rail of an add-on column, snapped on the rib of the joint frame at each end, its left end touching "
                      "the piece before it, placed by hand with its frame (ADR-0027 section 3, step 4)"))
    for name, iid, x0, x1, yc, z_slot, up, module, note in rails:
        placed = B.rail_body(x0, x1, yc, z_slot, up=up, back_slot=name.startswith("top_guide_rail"))
        lo = _bbox(placed)[0]
        local = Pos(-lo[0], -lo[1], -lo[2]) * placed
        solids["@" + iid] = placed
        if name not in parts:
            solids[name] = local
            parts[name] = {"kind": "bought", "fidelity": "designed", "mesh": f"meshes/{name}.glb", "print_file": None,
                           "source": "cad/parts/bin_shell.py rail_body()", "bbox_mm": _bbox(local),
                           "note": note + f"; {x1 - x0:g} mm drawn, section simplified to the one slot that seats it"}
        k = int(iid.rsplit("_", 1)[1]) - 1 if iid[-1].isdigit() else 0          # piece 0 is the starter's, piece k add-on k's
        instances.append({"id": iid, "part": name, "module": module, "unit": f"addon-{k}" if k else "starter",
                          "position_mm": lo, "rotation_deg": [0, 0, 0], "moves_with": None})
    # The covers' magnets (ADR-0018, T-0124): bought, seated in drawn holes, so designed. One part per direction the
    # disc faces, because the page draws translations only.
    hosts = {tag: piece for tag, piece, _ in B.wall_assembly()}
    from bought import drawn_model
    magnet = drawn_model("Disc magnet 6 x 3 mm, N48, Apex M6X3MMDI", "cad/parts/bin_shell.py", "S-041",
                         f"{B.MAG_D:g} mm across, {B.MAG_T:g} mm thick, N48 [verified: https://www.apexmagnets.com/magnets/6mm-x-3mm-disc-neodymium-magnets, 2026-12-05]",
                         (B.MAG_D, B.MAG_D, B.MAG_T), (0.80, 0.81, 0.83, 1.0))
    for tag, axis, holder, placed in B.cover_magnets():
        name = f"cover_magnet_{axis}"
        lo = _bbox(placed)[0]
        if name not in parts:
            solids[name] = Pos(-lo[0], -lo[1], -lo[2]) * placed
            parts[name] = {"kind": "bought", "fidelity": "designed", "mesh": f"meshes/{name}.glb", "print_file": None,
                           "source": "cad/parts/bin_shell.py cover_magnets()", "bbox_mm": _bbox(solids[name]), "model": dict(magnet),
                           "note": f"disc magnet 6 x 3 mm N48, its faces square to {axis}; glued in a 6.1 x 3.1 mm seat. Pairs hold "
                                   "the lid plates, back covers, tower lid and cap lid (ADR-0018); they locate nothing and carry nothing"}
        solids["@" + tag] = placed
        instances.append({"id": tag, "part": name, "module": _module(holder, hosts[holder]),
                          "unit": _unit(holder, hosts[holder], P.COLUMNS_MIN), "position_mm": lo,
                          "rotation_deg": [0, 0, 0], "moves_with": None, "seated_in": holder})
    # The cover loop's sensors (ADR-0018, ICD-02 section 6; drawn by T-0270): a reed (S-042) on the fixed side of every
    # cover and its sensing magnet (S-041) in the cover. Bought, in drawn seats, so designed. The reed's model is
    # cad/bought/reed_59010.py; the magnets are the covers' magnet parts.
    from bought import _model, reed_59010
    for tag, kind, axis, holder, placed in B.cover_sensors():
        name = "cover_reed" if kind == "reed" else f"cover_magnet_{axis}"
        lo = _bbox(placed)[0]
        if name not in parts:                         # the magnets' parts exist already: cover_magnets() above
            solids[name] = Pos(-lo[0], -lo[1], -lo[2]) * placed
            parts[name] = {"kind": "bought", "fidelity": "designed", "mesh": f"meshes/{name}.glb", "print_file": None,
                           "source": "cad/parts/bin_shell.py cover_sensors()", "bbox_mm": _bbox(solids[name]),
                           "model": _model("Littelfuse 59010 reed sensor", "reed_59010", "S-042", reed_59010.EVIDENCE, reed_59010.ENVELOPE, reed_59010.COLOUR),
                           "note": "Littelfuse 59010 reed sensor, 3 x 9 mm, normally open: the cover loop's sensor, one per cover, "
                                   "glued in a 3.2 x 9.4 mm seat (a lid's in its top bin's lintel, an end lid's in its corner boss, "
                                   "a back cover's in its clip in the top rail's rear slot); its own cover's sensing magnet closes it "
                                   "(ICD-02 section 6)"}
        module, unit = _module(holder, hosts[holder]), _unit(holder, hosts[holder], P.COLUMNS_MIN)
        solids["@" + tag] = placed
        inst = {"id": tag, "part": name, "module": module, "unit": unit, "position_mm": lo,
                "rotation_deg": [0, 0, 0], "moves_with": None, "seated_in": holder}
        if kind != "reed":                           # this magnet closes a reed; it holds nothing, so the page does not count it as a pair
            inst["closes"] = tag.replace("magnet_sense_", "reed_", 1)
        instances.append(inst)
    # The trays' noses (ADR-0016 Amendment 4, T-0165; drawn by T-0182, M2 x 8 since T-0254): an M2 x 8 cup-point grub screw in each tray's lip and
    # boss, its point on the seated switch's lever. Bought, in a drawn hole, so designed; drawn at its tapping size.
    for tray in [i for i in instances if i["part"] == "bin_tray"]:
        tag, at = tray["id"], tray["position_mm"]
        k = tag[len("tray"):]
        screw = Pos(*at) * B.nose()
        lo = _bbox(screw)[0]
        if "tray_nose" not in parts:
            solids["tray_nose"] = Pos(-lo[0], -lo[1], -lo[2]) * screw
            parts["tray_nose"] = {"kind": "bought", "fidelity": "designed", "mesh": "meshes/tray_nose.glb", "print_file": None,
                                  "source": "cad/parts/bin_shell.py nose()", "bbox_mm": _bbox(solids["tray_nose"]),
                                  "model": drawn_model("Socket set screw M2 x 8, cup point, ISO 4029", "cad/parts/bin_shell.py", "F-010",
                                                       "M2 x 8 mm, cup point [verified: https://www.zoro.com/zoro-select-set-screw-m2-x-040mm-8mm-l-pk100-m512600200008/i/G9977091, "
                                                       f"2026-12-11]; drawn {B.TAP_M2:g} mm across, its tapping size, as the thread it cuts is the plastic's",
                                                       (B.TAP_M2, screw.bounding_box().size.Y, B.TAP_M2), (0.45, 0.46, 0.48, 1.0)),
                                  "note": "M2 x 8 cup-point grub screw (ISO 4029), threaded into the tray's lip and boss from the front with a "
                                          "1 mm hex key: its point presses the seated switch's lever; set with a 0.15 mm feeler under the lip (T-0228). "
                                          "Drawn at its 1.6 mm tapping size"}
        solids["@tray_nose" + k] = screw
        instances.append({"id": "tray_nose" + k, "part": "tray_nose", "module": "trays", "position_mm": lo, "rotation_deg": [0, 0, 0],
                          "moves_with": ["TRAY"], "seated_in": tag})
    # The joint contacts (ADR-0027, ICD-02 section 6) and the pump's feet (T-0453): bought, in drawn seats, so designed.
    from bought import bumper_foot, magcon_5467
    for tag, half, holder, placed in B.joint_contacts():
        name, lo = f"contact_{half}", _bbox(placed)[0]
        if name not in parts:
            row = B.CONTACT_HALF[half]
            solids[name] = Pos(-lo[0], -lo[1], -lo[2]) * placed
            parts[name] = {"kind": "bought", "fidelity": "designed", "mesh": f"meshes/{name}.glb", "print_file": None,
                           "source": "cad/parts/bin_shell.py joint_contacts()", "bbox_mm": _bbox(solids[name]),
                           "model": _model(f"Adafruit 5467 magnetic connector, 6 pins: the {half}", "magcon_5467", "S-051", magcon_5467.EVIDENCE,
                                           magcon_5467.envelope(row), magcon_5467.COLOUR),
                           "note": f"the {half} half of a joint contact, in the {'right' if half == 'plug' else 'left'} face of every base that meets "
                                   f"{'the next' if half == 'plug' else 'the one before'}: its flange on a step, its nose flush with the face, held by a drop of glue; the pair "
                                   "carries the cover loop across the joint (ICD-02 section 6)"}
        solids["@" + tag] = placed
        instances.append({"id": tag, "part": name, "module": _module(holder, hosts[holder]), "unit": _unit(holder, hosts[holder], P.COLUMNS_MIN),
                          "position_mm": lo, "rotation_deg": [0, 0, 0], "moves_with": None, "seated_in": holder})
    for tag, holder, placed in B.pump_feet():
        lo = _bbox(placed)[0]
        if "pump_foot" not in parts:
            solids["pump_foot"] = Pos(-lo[0], -lo[1], -lo[2]) * placed
            parts["pump_foot"] = {"kind": "bought", "fidelity": "designed", "mesh": "meshes/pump_foot.glb", "print_file": None,
                                  "source": "cad/parts/bin_shell.py pump_feet()", "bbox_mm": _bbox(solids["pump_foot"]),
                                  "model": _model("Rubber bumper foot, Adafruit 550", "bumper_foot", "S-072", bumper_foot.EVIDENCE, bumper_foot.ENVELOPE, bumper_foot.COLOUR),
                                  "note": "one of the pump's four rubber feet, in a printed collar on base 2's floor: two under the motor, two under the thicker head, each "
                                          "on a pad as tall as the round pump needs to lie level between them (T-0566, the maker's drawing); B-002 measures the pump (T-0413)"}
        solids["@" + tag] = placed
        instances.append({"id": tag, "part": "pump_foot", "module": "base", "position_mm": lo, "rotation_deg": [0, 0, 0], "moves_with": None, "seated_in": holder})
    # The valve's two screws, up through the board deck from below (T-0541).
    from bought import flat_6_32
    for tag, holder, placed in B.valve_fasteners():
        lo = _bbox(placed)[0]
        if "valve_screw" not in parts:
            solids["valve_screw"] = Pos(-lo[0], -lo[1], -lo[2]) * placed
            parts["valve_screw"] = {"kind": "bought", "fidelity": "designed", "mesh": "meshes/valve_screw.glb", "print_file": None,
                                    "source": "cad/parts/bin_shell.py valve_fasteners()", "bbox_mm": _bbox(solids["valve_screw"]),
                                    "model": _model("Flat head screw #6-32 x 1/4 in", "flat_6_32", "F-029", flat_6_32.EVIDENCE, flat_6_32.ENVELOPE, flat_6_32.COLOUR),
                                    "note": "one of the two screws that hold the vent valve to the board deck, driven up from below before the deck goes in: "
                                            "its head lies inside the deck's underside, because the cable chain passes 0.6 mm below"}
        solids["@" + tag] = placed
        instances.append({"id": tag, "part": "valve_screw", "module": "base", "position_mm": lo, "rotation_deg": [0, 0, 0], "moves_with": None, "seated_in": holder})
    # The assembly prop (P-011): a loose tool used while an upper bin is clipped, not part of the finished machine.
    prop = B.build_prop()
    lo = _bbox(prop)[0]
    solids["bin_prop"] = Pos(-lo[0], -lo[1], -lo[2]) * prop
    parts["bin_prop"] = {"kind": "printed", "fidelity": "designed", "mesh": "meshes/bin_prop.glb", "print_file": "bin_prop.stl",
                         "source": "cad/parts/bin_shell.py build_prop()", "bbox_mm": _bbox(solids["bin_prop"]),
                         "note": "P-011, assembly prop: stands on the rear pocket walls of a bin and holds the bin above level "
                                 "while its clips go in, then comes out through the corridor; a tool, not in the finished wall"}
    instances.append({"id": "prop", "part": "bin_prop", "module": "tools", "unit": None, "position_mm": None,
                      "rotation_deg": [0, 0, 0], "moves_with": None})
    s_parts, s_instances, s_solids = _screen()
    parts.update(s_parts)
    instances.extend(s_instances)
    solids.update(s_solids)
    st_parts, st_instances, st_solids = _station(B)
    parts.update(st_parts)
    instances.extend(st_instances)
    solids.update(st_solids)
    r_parts, r_instances, r_solids = _retriever(P)
    parts.update(r_parts)
    instances.extend(r_instances)
    solids.update(r_solids)
    l_parts, l_instances, l_solids = _loops(P)
    parts.update(l_parts)
    instances.extend(l_instances)
    solids.update(l_solids)
    ph_parts, ph_instances, pose = _placeholders(B, P)
    parts.update(ph_parts)
    instances.extend(ph_instances)
    import bought                                    # ADR-0026: a bought part with a model in cad/bought is drawn as it really is
    bought.dress(parts, instances, solids)
    cover_fixing = _covers_off(B, instances, hosts)  # each cover's way off and what holds it (ADR-0018, T-0152)
    for inst in instances:                           # everything that is not shell, rail or cover magnet is the starter's:
        inst.setdefault("unit", "starter")           # R15 (ADR-0027 section 5). unit_errors() checks where each one stands
    manifest = {
        "schema": SCHEMA,
        "units": "mm",
        "frame": "bin frame of ICD-01 as drawn: x along the wall from the left edge of the first storage bin, "
                 "y from the front of the pocket block toward the back (front face at y = -3), z up from the "
                 "underside of the bottom bins",
        "mesh_frame": "glTF 2.0 binary, metres, Y up: gltf (x, y, z) = wall (x, z, -y) / 1000, part's own frame. "
                      "Put a mesh at its instance's position_mm after converting back; rotation_deg is XYZ Euler in the wall frame",
        "wall": {"blocks_wide": nx, "blocks_high": nz, "outside_mm": [_r(v) for v in B.OUTSIDE],
                 "origin_to_outside_min_mm": [_r(-B.TOWER), _r(-B.SHELL), _r(-B.BASE_H)]},
        "axes": axes(),
        "reference_pose": pose,
        "parts": dict(sorted(parts.items())),
        "instances": instances,
        "pockets": pockets(B, P),
        "cover_fixing": cover_fixing,
    }
    manifest["wall"]["units"] = _units(B, P, manifest)
    manifest["wall"]["grows"] = {
        "column_mm": _r(B.W), "columns_min": P.COLUMNS_MIN, "columns_max": P.COLUMNS_MAX, "cap_moves_mm_per_column": _r(B.W),
        "outside_width_mm": {str(n): _r(B.TOWER + n * B.W + B.CAP) for n in range(P.COLUMNS_MIN, P.COLUMNS_MAX + 1)}}
    return manifest, solids


# --- checks -------------------------------------------------------------------------------------------------------
def _instance_box(manifest, inst):
    lo, hi = manifest["parts"][inst["part"]]["bbox_mm"]
    p = inst["position_mm"]
    return [p[i] + lo[i] for i in range(3)] + [p[i] + hi[i] for i in range(3)]


def static_instances(manifest):
    """Instances that are placed and never move. Trays move, but shut is where they are checked, so they count."""
    return [i for i in manifest["instances"]
            if i["position_mm"] is not None and (i["moves_with"] is None or i["moves_with"] == ["TRAY"])]


def interferences(manifest, solids):
    """Pairs of static instances that share volume: [(id, id, mm3)]. Designed parts are compared as solids,
    placeholders as their boxes. Moving parts are T-0081's (a sweep along every recorded move)."""
    B = _shell()
    items = []
    for inst in static_instances(manifest):
        bb = _instance_box(manifest, inst)
        solid = solids.get("@" + inst["id"])
        items.append((inst["id"], bb, solid if solid is not None else B.box(bb[0], bb[3], bb[1], bb[4], bb[2], bb[5])))
    # The leaf at each base's seam saddle is printed standing up and folds flat into its recess under a rail piece lying
    # over it (ADR-0027, T-0187): drawn standing, it shares volume with the rail by design, and only there.
    from simulation.twin import params as P
    leaves = [B.Pos(0, 0, -B.BASE_H) * B.leaf_zone((c + 1) * B.W) for c in range(P.BLOCKS_WIDE)]
    found = []
    for n, (a, ba, sa) in enumerate(items):
        for b, bb, sb in items[n + 1:]:
            if all(ba[i] < bb[i + 3] - 1e-6 and bb[i] < ba[i + 3] - 1e-6 for i in range(3)):
                ca, cb = sa, sb                                       # copies: the leaf zones come off for this pair only (T-0202)
                if {a[:4], b[:10]} == {"base", "track_rail"} or {b[:4], a[:10]} == {"base", "track_rail"}:
                    for z in leaves:
                        ca, cb = (ca - z, cb) if a.startswith("base") else (ca, cb - z)
                shared = B._common(ca, cb)
                if shared > EPS_MM3:
                    found.append((a, b, round(shared, 2)))
    return found


def pocket_errors(manifest, tol=1e-6):
    """Differences between the manifest's pockets (from the drawn bins) and the twin's enclosed layout."""
    sys.path.insert(0, str(HERE.parent))
    from simulation.twin import params as P
    from simulation.twin import twin as T
    theirs = {p.pocket_id: p for p in T.default_pockets(layout=P.ENCLOSED_LAYOUT, with_station=True)}
    mine = {p["id"]: p for p in manifest["pockets"]}
    errors = [f"pocket {i} is in only one of manifest and twin" for i in sorted(set(theirs) ^ set(mine))]
    for i in sorted(set(theirs) & set(mine)):
        t, m = theirs[i], mine[i]
        if (t.col, t.row, t.level, t.role, t.tray) != (m["col"], m["row"], m["level"], m["role"], m["tray"] is not None):
            errors.append(f"pocket {i}: twin says {(t.col, t.row, t.level, t.role, t.tray)}, manifest "
                          f"{(m['col'], m['row'], m['level'], m['role'], m['tray'] is not None)}")
        want = t.bin_xyz if t.role != "station" else t.bin_xyz[:2]      # a station position has no floor to compare
        got = (m["centre_mm"] + [m["floor_z_mm"]])[:len(want)]
        if any(abs(a - b) > tol for a, b in zip(want, got)):
            errors.append(f"pocket {i}: twin puts it at {tuple(round(v, 3) for v in want)}, the drawn bins at {tuple(got)}")
    return errors


def _static_items(manifest, solids, keep):
    """(id, box, solid) of every static instance `keep` accepts; a placeholder's solid is its box (as interferences())."""
    B = _shell()
    out = []
    for inst in static_instances(manifest):
        if keep(inst):
            bb = _instance_box(manifest, inst)
            solid = solids.get("@" + inst["id"])
            out.append((inst["id"], bb, solid if solid is not None else B.box(bb[0], bb[3], bb[1], bb[4], bb[2], bb[5])))
    return out


def _shared(B, group_a, group_b, dx, minus=None):
    """Pairs that share volume when every item of `group_b` is moved `dx` along the wall: [(id, id + " moved", mm3)].
    `minus(a, b)` may give a solid to take off both first (a leaf folded under a rail)."""
    found = []
    for a, ba, sa in group_a:
        for b, bb, sb in group_b:
            bb = [bb[0] + dx, bb[1], bb[2], bb[3] + dx, bb[4], bb[5]]
            if all(ba[i] < bb[i + 3] - 1e-6 and bb[i] < ba[i + 3] - 1e-6 for i in range(3)):
                ca, cb = sa, B.Pos(dx, 0, 0) * sb
                cut = minus(a, b) if minus else None
                if cut is not None:
                    ca, cb = ca - cut, cb - cut
                shared = B._common(ca, cb)
                if shared > EPS_MM3:
                    found.append((a, b + " moved", round(shared, 2)))
    return found


def unit_errors(manifest, solids):
    """Is the wall really a starter plus add-on columns (ADR-0027, T-0192)? A list of what is not:

      * every instance belongs to a unit the manifest lists, and stands inside its unit's span along the wall. A unit may
        reach right, into the next, by the seam tongue's 12 mm (the base's seam saddle, the joint frame's half width);
        never left, so a column goes on and comes off sideways without anything of the wall before it being touched;
      * an add-on column is exactly `ADDON_KIT`, and holds nothing but printed pieces, its two rail pieces and its
        cover magnets (R15: everything else is in the starter);
      * **the starter alone is a wall**: the cap, moved left by the add-on columns' width onto the starter's right face,
        shares no volume with anything of the starter (the MVP's check has it against an add-on only);
      * **a second add-on fits the first**: the add-on moved right by one column shares no volume with itself in place
        (the joint between two add-ons, which the three-column MVP never draws), nor does the cap moved with it.
    The retriever's moves at 2 and 4 columns are the sweep's and the twin's, not checked here."""
    from simulation.twin import params as P
    B = _shell()
    w, n0, nx = B.W, P.COLUMNS_MIN, P.BLOCKS_WIDE
    units = {u["id"]: u for u in manifest["wall"]["units"]}
    errors = []
    listed = [i for u in units.values() for i in u["instances"]]
    for inst in manifest["instances"]:
        unit = inst.get("unit", "missing")
        if unit is None:
            if inst["position_mm"] is not None:
                errors.append(f"{inst['id']} is placed but belongs to no unit")
            continue
        if unit not in units:
            errors.append(f"{inst['id']} names the unit {unit!r}, which the wall does not have")
            continue
        if inst["position_mm"] is None or inst["moves_with"] not in (None, ["TRAY"]):
            continue                                  # the retriever parks in the tower: it is the starter's wherever it is
        bb, (x0, x1) = _instance_box(manifest, inst), units[unit]["x_mm"]
        reach = 0.0 if unit == "cap" else B.SEAM_TONGUE
        if bb[0] < x0 - 1e-6 or bb[3] > x1 + reach + 1e-6:
            errors.append(f"{inst['id']} ({unit}) spans x {bb[0]:g} to {bb[3]:g}, outside its unit's {x0:g} to {x1:g} (+{reach:g})")
    if sorted(listed) != sorted(i["id"] for i in manifest["instances"] if i.get("unit")):
        errors.append("wall.units does not list every instance once")
    if nx - n0 != len([u for u in units if u.startswith("addon-")]):
        errors.append(f"{nx} columns but {len(units) - 2} add-on units")
    for uid, u in units.items():
        if uid.startswith("addon-"):
            if u["parts"] != ADDON_KIT:
                errors.append(f"{uid} is {u['parts']}, an add-on column is {ADDON_KIT}")
            rest = [p for p in u["parts"] if manifest["parts"][p]["kind"] != "printed"
                    and not p.startswith(("track_rail", "top_guide_rail", "cover_magnet", "cover_reed", "contact_"))]
            if rest:
                errors.append(f"{uid} holds {rest}: everything but shell, rail, cover magnets, the column's two cover reeds and its "
                              "base's two contact halves (ICD-02 section 6: each add-on carries its own harness) belongs in the starter (R15)")
    by = {uid: _static_items(manifest, solids, lambda i, uid=uid: i.get("unit") == uid) for uid in units}
    back = -(nx - n0) * w                             # the cap onto the starter's right face
    errors += [f"starter alone: {a} and {b} share {v} mm3" for a, b, v in _shared(B, by["starter"], by["cap"], back)]
    if "addon-1" in by:
        leaf = B.Pos(0, 0, -B.BASE_H) * B.leaf_zone((n0 + 1) * w)      # the first add-on's leaf, under a second's track rail
        errors += [f"a second add-on: {a} and {b} share {v} mm3" for a, b, v in
                   _shared(B, by["addon-1"], by["addon-1"], w,
                           minus=lambda a, b: leaf if a.startswith("base") and b.startswith("track_rail") else None)]
        errors += [f"a second add-on: {a} and {b} share {v} mm3" for a, b, v in _shared(B, by["addon-1"], by["cap"], w)]
    return errors


# --- completeness -------------------------------------------------------------------------------------------------
# Files in cad/parts that are not in the MVP wall, and why. Every other part file must give the manifest at least one
# part, through its print file or its source, so a new part cannot be left off the blueprint (T-0112).
NOT_IN_THE_WALL = {
    "pocket_study": "a study of the pocket's lead-in for bench prints (T-0057), not a piece of the machine",
    "sample_tray": "the toolchain's first sample part (T-0012), not a piece of the machine",
    "rig_pocket": "P-005, the test pocket of B-002's pick rig (T-0528): one pocket of the machine standing alone, not a piece of it",
    "rig_lip_0": "P-006, B-002's lip inserts (T-0579): the test pocket's wall without a lip, not a piece of the machine",
    "rig_lip_0_5": "P-006, the same with the machine's 0.5 mm lip: the bins have it printed on",
    "rig_lip_1": "P-006, the same with a 1.0 mm lip",
    "rig_handle": "P-007, the hand handle of B-002's pick rig (T-0568): it stands in the reach carriage's place, not a piece of the machine",
    "rig_bracket": "P-008, B-002's lift rig (T-0580): it stands for beam, rail and carriage on the machine's root block, not a piece of the machine",
    "rig_foot": "P-010, the lift rig's foot: it stands for the cart bridge",
    "rig_deck": "P-010, the lift rig's table for the pocket shuttle (P-009)",
    "rig_shuttle": "P-009, the lift rig's pocket shuttle (T-0619): not a piece of the machine",
    "rig_key": "P-009, the key that leads the shuttle in the deck's slot",
    "rig_spacer_1": "P-009, a spacer of the shuttle",
    "rig_spacer_1_5": "P-009, a spacer of the shuttle",
    "rig_spacer_2": "P-009, a spacer of the shuttle",
    "rig_spacer_2_5": "P-009, a spacer of the shuttle",
    "rig_spacer_3_5": "P-009, a spacer of the shuttle",
    "rig_bay": "P-009, one tray bay of the input/output bin, for the shuttle: the machine has the whole bin",
    "rig_bay_tail": "P-009, the runners' tunnels behind that bay",
    "rig_tray": "P-009, the tray with its runners ended at that bay's back",
    "rig_stop": "P-010, the lift rig's stop for the home switch: it stands for the ceiling over the top level",
    "photo_station": "the B-001 card stand (T-0061), drawn to the machine's station (ADR-0013 Amendment 1): in the "
                     "machine its seats and bosses are built into bay 1 (bin00) and position 7 of the input/output bin has "
                     "no floor (T-0217), from this file's functions; the stand itself is not placed",
    "photo_station_frame": "the stand's card rest, position 7's mouth as a sleeve (T-0061); not placed, as photo_station",
    "photo_station_frame_wide": "the stand's card rest for the fallback lighting (T-0061); not placed, as photo_station",
}


def missing_parts(manifest, parts_dir=HERE / "parts"):
    """Part files with no row in the manifest, and NOT_IN_THE_WALL names with no file. Empty when complete."""
    stems = sorted(p.stem for p in Path(parts_dir).glob("*.py") if not p.name.startswith("_"))
    listed = set()
    for part in manifest["parts"].values():
        if part.get("print_file"):
            listed.add(Path(part["print_file"]).stem)
        src = (part.get("source") or "").split()[0] if part.get("source") else ""
        if src.startswith("cad/parts/") and src.endswith(".py"):
            listed.add(Path(src).stem)
    errors = [f"cad/parts/{s}.py has no row in the manifest: register it in cad/assembly.py, or name it in NOT_IN_THE_WALL"
              for s in stems if s not in listed and s not in NOT_IN_THE_WALL]
    errors += [f"NOT_IN_THE_WALL names {s}, which is not a file in cad/parts" for s in sorted(set(NOT_IN_THE_WALL) - set(stems))]
    return errors


# --- export -------------------------------------------------------------------------------------------------------
COLOURS = {"printed": (0.82, 0.82, 0.80, 1.0), "bought": (0.55, 0.58, 0.62, 1.0), "clear": (0.75, 0.88, 0.95, 0.35),
           "envelope": (0.93, 0.72, 0.40, 0.30)}   # a retriever envelope: see-through, so what is drawn inside it shows (T-0112)


def glb_bytes(solid, name, colour, angular=ANGULAR_TOL):
    """One solid as a binary glTF 2.0 file: positions and triangle indices, one material. Same bytes every build."""
    verts, tris = solid.tessellate(LINEAR_TOL_MM, angular)
    pos = [(v.X / 1000.0, v.Z / 1000.0, -v.Y / 1000.0) for v in verts]
    vbuf = b"".join(struct.pack("<3f", *p) for p in pos)
    ibuf = b"".join(struct.pack("<3I", *t) for t in tris)
    packed = [struct.unpack("<3f", struct.pack("<3f", *p)) for p in (
        tuple(min(p[i] for p in pos) for i in range(3)), tuple(max(p[i] for p in pos) for i in range(3)))]
    material = {"name": name, "pbrMetallicRoughness": {"baseColorFactor": list(colour), "metallicFactor": 0.0,
                                                       "roughnessFactor": 0.8}, "doubleSided": True}
    if colour[3] < 1.0:
        material["alphaMode"] = "BLEND"
    doc = {
        "asset": {"version": "2.0", "generator": "magic-slot cad/assembly.py"},
        "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": name}],
        "meshes": [{"name": name, "primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}]}],
        "materials": [material],
        "buffers": [{"byteLength": len(vbuf) + len(ibuf)}],
        "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(vbuf), "target": 34962},
                        {"buffer": 0, "byteOffset": len(vbuf), "byteLength": len(ibuf), "target": 34963}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": len(pos), "type": "VEC3",
                       "min": list(packed[0]), "max": list(packed[1])},
                      {"bufferView": 1, "componentType": 5125, "count": len(tris) * 3, "type": "SCALAR"}],
    }
    js = json.dumps(doc, separators=(",", ":"), sort_keys=True).encode()
    js += b" " * (-len(js) % 4)
    binary = vbuf + ibuf                                   # both are multiples of 4 bytes
    total = 12 + 8 + len(js) + 8 + len(binary)
    return (struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<I4s", len(js), b"JSON") + js
            + struct.pack("<I4s", len(binary), b"BIN\0") + binary), len(tris)


def keep(path, manifest, solids):
    """Write what `build()` returned to one file, for a reader that would otherwise build the machine again (T-0598: cad/tests).
    Each solid is the kernel's own binary form of it, so nothing is rounded; two builds of one source keep the same."""
    from build123d import Compound, Part, Solid
    from build123d.persistence import serialize_shape
    kinds = (Part, Solid, Compound)
    held = {k: (next(c.__name__ for c in type(s).__mro__ if c in kinds), serialize_shape(s.wrapped)) for k, s in solids.items()}
    Path(path).write_bytes(pickle.dumps((manifest, held)))


def kept(data):
    """(manifest, solids) from the bytes `keep()` wrote: new objects at every call. A Box or a Cylinder comes back as a Part."""
    import build123d
    from build123d.persistence import deserialize_shape
    manifest, held = pickle.loads(data)
    return manifest, {k: getattr(build123d, kind)(deserialize_shape(shape)) for k, (kind, shape) in held.items()}


def export(out, check=False, keep_as=None):
    """Write the manifest and meshes into `out`. Returns (manifest, problems). The slow checks run only with `check`; `keep_as` names a
    file for `keep()`, written before the solids are meshed."""
    out = Path(out)
    (out / "meshes").mkdir(parents=True, exist_ok=True)
    manifest, solids = build()
    if keep_as:
        keep(keep_as, manifest, solids)
    total = triangles = 0
    for name, part in manifest["parts"].items():
        if part["mesh"] is None:
            continue
        colour = ((part.get("model") or {}).get("colour")
                  or COLOURS["clear" if name == "bin_window" else "envelope" if part.get("envelope") else part["kind"]])
        data, n = glb_bytes(solids[name], name, colour, COARSE_TOL.get(name, ANGULAR_TOL))
        (out / part["mesh"]).write_bytes(data)
        part["mesh_bytes"], part["triangles"] = len(data), n
        total += len(data)
        triangles += n
    import bought                                    # models of bought parts only demo/components.json places (ADR-0026 decision 4, T-0133)
    manifest["models"] = {}
    for name, (block, bodies, moves) in bought.loose().items():
        entry = dict(block, bodies={}, moves=moves)
        for body, (shape, colour) in bodies.items():
            data, n = glb_bytes(shape, f"{name}_{body}", colour, COARSE_TOL.get(name, ANGULAR_TOL))
            (out / f"meshes/model_{name}_{body}.glb").write_bytes(data)
            bb = shape.bounding_box()
            entry["bodies"][body] = {"mesh": f"meshes/model_{name}_{body}.glb", "mesh_bytes": len(data), "triangles": n,
                                     "bbox_mm": [[_r(bb.min.X), _r(bb.min.Y), _r(bb.min.Z)], [_r(bb.max.X), _r(bb.max.Y), _r(bb.max.Z)]]}
            total += len(data)
            triangles += n
        manifest["models"][name] = entry
    placed = [i for i in manifest["instances"] if i["position_mm"] is not None]
    fidelity = [manifest["parts"][i["part"]]["fidelity"] for i in manifest["instances"]]
    manifest["totals"] = {"parts": len(manifest["parts"]), "instances": len(manifest["instances"]),
                          "instances_designed": fidelity.count("designed"),
                          "instances_placeholder": fidelity.count("placeholder"),
                          "instances_not_placed": len(manifest["instances"]) - len(placed),
                          # every mesh written: the parts' and the loose models' bodies (T-0151)
                          "mesh_files": sum(1 for p in manifest["parts"].values() if p["mesh"])
                                        + sum(len(m["bodies"]) for m in manifest["models"].values()),
                          "mesh_bytes": total, "triangles": triangles}
    (out / "assembly.json").write_text(json.dumps(manifest, indent=1) + "\n")
    problems = missing_parts(manifest)
    if total > MAX_TOTAL_BYTES:
        problems.append(f"meshes total {total} bytes, over the {MAX_TOTAL_BYTES} limit")
    if check:
        problems += [f"{a} and {b} share {v} mm3" for a, b, v in interferences(manifest, solids)]
        problems += pocket_errors(manifest)
        problems += unit_errors(manifest, solids)
    return manifest, problems


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=HERE / "out" / "blueprint")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    manifest, problems = export(args.out, check=args.check)
    t = manifest["totals"]
    print(f"blueprint: {t['parts']} parts, {t['instances']} instances ({t['instances_designed']} designed, "
          f"{t['instances_placeholder']} placeholder, {t['instances_not_placed']} of those not placed), "
          f"{t['mesh_files']} meshes, {t['mesh_bytes'] / 1e6:.2f} MB, {t['triangles']} triangles -> {args.out}")
    print("wall: " + " + ".join(f"{u['id']} ({len(u['instances'])} instances, {u['printed_pieces']} printed, x {u['x_mm'][0]:g} to "
                                f"{u['x_mm'][1]:g})" for u in manifest["wall"]["units"]))
    for p in problems:
        print(f"FAIL {p}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
