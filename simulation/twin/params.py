"""Every number the twin uses, with its evidence tag (CLAUDE.md: "evidence tags on every number that matters").

Nothing here is measured. A value tagged [assumed] is a placeholder until the bench request named beside it
reports; change it here and nowhere else. Sources are files in this repository. The pocket table (what ICD-01 sections 2
and 3 give a machine) is not typed here: it is read from ICD-01's own data file, as the service reads it (T-0386).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

_table = json.loads((Path(__file__).resolve().parents[2] / "docs" / "interfaces" / "ICD-01-wall.json").read_text())

# --- card -----------------------------------------------------------------------------------------
CARD_THICKNESS_MM = 0.305      # [verified: https://mtg.wiki/page/Card, 2026-12-01] via docs/ARCHITECTURE.md

# --- wall geometry (MVP: 3 blocks wide x 2 high, 3 x 2 pockets per block) --------------------------
BLOCKS_WIDE = _table["columns"]["mvp"]  # [assumed] docs/ARCHITECTURE.md "the default 3 x 2 wall"
BLOCKS_HIGH = _table["levels"]  # [assumed] same
POCKET_COLS_PER_BLOCK = _table["pockets_per_bin"]["across"]  # [assumed] docs/ARCHITECTURE.md "3 x 2 pockets"
POCKET_ROWS_PER_BLOCK = _table["pockets_per_bin"]["deep"]  # [assumed] same
PITCH_X_MM = _table["pitch"]["x"]  # [assumed] ADR-0003: 216 / 3
PITCH_Y_MM = _table["pitch"]["y"]  # [assumed] ADR-0003: 194 / 2
PITCH_Z_MM = _table["pitch"]["z"]  # [assumed] ADR-0016: level pitch (was 90, ADR-0003). 40.8 wall + 59.2 headroom, see ENCLOSURE_* below
REAR_ROW_Y_BIN_MM = _table["first_pocket"]["bin_frame"]["y"]  # [derived] ICD-01 section 2, bin frame: rear-row centre (row 0, next to the corridor): 48.5 + 97
FRONT_ROW_Y_BIN_MM = REAR_ROW_Y_BIN_MM - PITCH_Y_MM     # [derived] ICD-01 section 2, bin frame: front-row pocket centre from the bins' front face (97 / 2)
FRONT_POCKET_Y_MM = FRONT_ROW_Y_BIN_MM   # deprecated name, kept for cad/ and lanes/mech (both mean the front row). The twin no
                                         # longer applies it to row 0, which is the REAR row (docs/interfaces/README.md, conflict 3)
POCKET_FLOOR_MM = _table["pocket"]["floor"]  # [assumed] ADR-0003 via ICD-01 section 2: pocket floor above the bin's underside
POCKET_WALL_TOP_MM = _table["pocket"]["wall_top"]  # [measured: finding T-0057, on the built solid] wall top above a bin's underside
POCKET_MOUTH_MM = round(POCKET_WALL_TOP_MM - POCKET_FLOOR_MM, 1)   # 37.8 [derived] finding T-0057: wall top above an empty storage-pocket
                                                         # floor; where the switch trips on a card lodged in the mouth (was 56.5, ADR-0003)
TRAY_FLOOR_RISE_MM = _table["pocket"]["tray_floor_rise"]  # [assumed] finding T-0065 (the drawn tray): a tray's pile sits this much above a storage pocket's
                               # floor. ICD-01 section 2 says the same since T-0094: 1.8, 4.8 above the bin's underside (3.0 + 0.2 + 1.6)
POCKET_CAPACITY = _table["pocket"]["capacity"]  # [assumed] ICD-05 section 3.2 planning value
# The lead-in at every pocket's mouth (finding T-0057; ICD-03 section 6 b). Used by as_built.py and CAL_TOUCH (T-0131)
POCKET_HALF_INSIDE_MM = {"x": 32.45, "y": 45.15}   # [derived] finding T-0057: the pocket's inside below the lead-in, 64.9 x 90.3, halved
LEAD_IN_WIDTH_MM = _table["pocket"]["lead_in_width"]  # [assumed] finding T-0057, ICD-03 section 6 b: the slope's width on each wall (also Params.lead_in_mm)
LEAD_IN_ANGLE_DEG = _table["pocket"]["lead_in_angle_deg"]  # [assumed] same: from the vertical, so the slope is 2.5 / tan 30 = 4.33 mm tall
CUP_LIP_RADIUS_MM = 5.2        # [verified: cad/parts/pick_head.py CUP_LIP_D 10.4, finding T-0022's Schmalz datasheet] the drawn cup's lip;
                               # as_built.ASSUMED sweeps calibration_sim's 5.5 to 6.5 and test_calibration.py 4.0 to 6.5 (T-0131)

# --- motion frame (ICD-01 section 1): X track from the well centre, Y reach from the corridor end, Z lift ----------
WELL_TO_FIRST_COLUMN_MM = _table["first_pocket"]["motion_frame"]["x"]  # [derived] ICD-01: X_motion of column 0 = 36 (half a pitch) + 37 (well centre left of the first bin)
REACH_HOME_TO_REAR_ROW_MM = _table["first_pocket"]["motion_frame"]["y"]  # [derived] ICD-01: Y_motion of row 0; the head homes 10 mm behind the rear-row centre

# --- enclosed bin modules (ADR-0015, Tyler 2026-12-04) ---------------------------------------------
# Each block is a closed "tissue box" bin; track and retriever run inside a service corridor at the back of the
# bins. Feed, retrieved and reject piles sit on front trays (addendum 2). This is ENCLOSED_LAYOUT below (T-0063).
ENCLOSURE_CORRIDOR_MM = 50.0   # [assumed] ADR-0015, kept by ADR-0016: corridor depth behind the pockets; 194 + 50 = 244 inside, 247 outside as drawn with the 3 mm front face (cad, T-0067) <= 250 (A1)
ENCLOSURE_SHELL_MM = 3.0       # [assumed] ADR-0015: shell wall
ENCLOSURE_BASE_MM = 70.0       # [assumed] ADR-0015: base module for pump, valve, controller, supply; ADR-0016 puts the track (X rail, cart) in it
ENCLOSED_ROLES = {i: role for role, ids in _table["roles"].items() for i in ids}        # [assumed] top level under the lid, but scratch 2. How many of
                               # each: ICD-05 section 3.2 (one input, one output, one reject, two scratch). Ids by column
                               # (ICD-01 section 2, T-0177): all in column 0, so the same at 2, 3 and 4 columns. The scratch pockets are 2 and 8,
                               # one on each level (decided by T-0094, moved here by T-0196; were 8 and 9)
STATION_POCKETS = (_table["station"]["photo"], _table["station"]["camera_bay"])  # [assumed] ADR-0013 in this layout: open floor behind the feed (7), camera bay below (1)
STATION_CARD_IN_VIEW_MM = (2.63, 3.38)  # [derived] ICD-06 section 1, "Card position" (lanes/vision/station_geometry.py): how far off the station's
                               # centre a held card may be, across (X) and along (Y), before position 7's wall hides an edge. test_icd.py holds it to that row
TRAY_POCKETS = tuple(_table["trays"])  # [assumed] ADR-0015 addendum 2: feed, retrieved and reject piles sit on pull-out front trays

# --- retriever inside the enclosure (ADR-0016, T-0064). Checked by lanes/mech/section_check.py ----------------------
# The reach axis is a fixed beam from the lift carriage to the front row; the head runs along it. Nothing retracts
# into the corridor: a rigid arm cannot (it would need about 190 mm behind the pockets) and a held card cannot pass
# (63.5 mm wide, 47 mm clear). Levels are changed in a floorless lift tower at the left end of the wall.
HEAD_DROP_MM = 40.0            # [assumed] relaxed cup lip below the underside of the beam: reaches an empty pocket's floor with the beam 1 mm over the walls
BEAM_BAND_MM = 15.0            # [assumed] height kept for the beam, its guide and the reach belt above the walls
CARD_CLEARANCE_MM = 2.0        # [assumed] held card above the wall tops when travelling (curl, sag); B-002 informs it
LID_CLEARANCE_MM = 1.9         # [derived] what is left of the headroom: PITCH_Z - 40.8 - 2.0 - 0.3 - 40.0 - 15.0
ENCLOSURE_TOWER_MM = 120.0     # [assumed] width of the lift tower at the left end: the well where levels are changed, park and home
ENCLOSURE_ENDCAP_MM = 50.0     # [assumed] width of the cap at the right end: room for the lift carriage's overhang past the last column
WELL_X_MM = -73.0              # [derived] well centre in twin X (column 0 is 0): half a pitch (36) plus 37 left of the first bin's edge
TRACK_SPEED_MM_S = 200.0       # [assumed] finding T-0015 placeholder (ICD-03 section 5 max_velocity). The twin no longer times with it
LIFT_SPEED_MM_S = 50.0         # [assumed] finding T-0015 via ICD-03 section 5 (max_z_velocity). (movetime.py reads machine.cfg); kept for
                               # lanes/mech/section_check.py, and test_movetime.py holds both equal to the config

# --- axis travel (ICD-01 section 4; ADR-0016). Motion frame --------------------------------------------------------
TRAVEL_X_MM = 649.0            # [derived] well centre to last column centre: 576 + 73 (was 576, pocket to pocket, ADR-0003)
TRAVEL_Y_MM = 117.0            # [derived] head travel along the fixed beam: one row pitch (97) plus 10 at each end (was "about 200")
LIFT_REACH_ABOVE_LEVEL_MM = round(CARD_CLEARANCE_MM + 0.3 + HEAD_DROP_MM - 1.0, 1)   # 41.3 [derived] lanes/mech/section_check.py
                               # part 6: lift travel from "cup on a level's empty floor" to that level's travel height
TRAVEL_Z_MM = round((BLOCKS_HIGH - 1) * PITCH_Z_MM + LIFT_REACH_ABOVE_LEVEL_MM, 1)   # 141.3 for two levels [derived] (was "about 160")
# Z sign convention (ICD-03 sections 2 and 5, ADR-0020; T-0104): Z_motion is 0 where the lift's upward home switch
# trips at the top of the tower and every working height is negative. `travel_z(level)` is where the lift waits to
# travel on a level; a touch on the empty storage floor of that level is LIFT_REACH_ABOVE_LEVEL_MM lower.
Z_TRIP_MM = 1.0                # [assumed] ICD-03 section 5 (machine.cfg `_CC.trip`): the top level's travel height under the switch's trip
Z_OVERTRAVEL_MM = 2.0          # [assumed] ICD-03 section 5: lift travel kept below the lowest touch
Z_MIN_MM = -round(Z_TRIP_MM + TRAVEL_Z_MM + Z_OVERTRAVEL_MM, 1)   # -144.3 [derived] ICD-03 section 5, machine.cfg position_min


def travel_z(level: int) -> float:
    """Z_motion of a level's travel height: -1.0 - 100 x (N - 1 - L) (ICD-03 section 5). Top level -1.0, bottom -101.0."""
    return round(-Z_TRIP_MM - PITCH_Z_MM * (BLOCKS_HIGH - 1 - level), 3)


# --- the named commands' own numbers (ICD-03 sections 1 and 4; machine.cfg). The twin refuses or acts on these ----------
TOUCH_BACKOFF_MM = 3.0         # [assumed] ICD-03 section 1: TOUCH with the head already down first rises this much (never above travel height)
TOUCH_SAMPLES_MAX = 5          # [assumed] ICD-03 section 1: TOUCH SAMPLES=<1..5>
SAMPLES_TOLERANCE_MM = 0.15    # [assumed] ICD-03 section 1, machine.cfg [probe] samples_tolerance: touches of one TOUCH may span this much;
                               # TH-H1, half a card (T-0137; was 0.05, which refused SAMPLES=3 58 % of the time at 0.050 mm noise)
SAMPLES_RETRIES = 1            # [assumed] machine.cfg [probe] samples_tolerance_retries
SAMPLE_RETRACT_MM = 2.0        # [assumed] machine.cfg [probe] sample_retract_dist: rise between the touches of one TOUCH SAMPLES=n
MAX_POCKET_OFFSET_MM = 3.0     # [assumed] ICD-03 section 1, machine.cfg `_CC.max_offset`: SET_POCKET_OFFSET refuses more
LEVEL_DZ_MIN_MM = -2.0         # [assumed] ICD-03 sections 1 and 5, machine.cfg `_CC.dz_min`: SET_LEVEL_OFFSET's lowest DZ
LEVEL_DZ_MAX_MM = 0.9          # [derived] same, `_CC.dz_max`: keeps the top level 0.1 mm under the ceiling switch's 1.0 mm trip
AXIS_OVERTRAVEL_MM = 3.0       # [assumed] ICD-03 section 5: X and Y position_max are the travel plus this (652, 120); CAL_TOUCH refuses
                               # a point past them ("outside the reach")
IDLE_TIMEOUT_S = 600.0         # [assumed] ICD-03 section 4, machine.cfg [idle_timeout]: park and switch the motors off, never with the pump on
TRAY_BAY_DROP_MM = TRAY_FLOOR_RISE_MM   # [assumed] T-0104: with a tray pulled out the cup lands on the bin floor under it, at a storage
                               # pocket's floor height; the touch reads this far below the tray's own empty floor. Not drawn (cad, T-0069)

TRAVEL_X_ENCLOSED_MM = TRAVEL_X_MM   # deprecated names from before T-0063, kept for lanes/mech/section_check.py
TRAVEL_Y_BEAM_MM = TRAVEL_Y_MM

# --- front trays (ADR-0015 addendum 2, mechanics in ADR-0016) --------------------------------------------------------
TRAY_EJECT_MM = PITCH_Y_MM     # [assumed] full travel on two-stage runners, by hand: the whole pile is outside the front face
TRAY_POP_MM = 18.0             # [derived from assumed friction 0.3] how far the eject springs push a full tray when the latch is released
TRAY_SEAT_TOLERANCE_MM = 0.7   # [assumed] ADR-0015: a shut tray must sit within this of its nominal place (finding T-0057)
TRAY_SEAT_TARGET_MM = 0.3      # [assumed] design target for the hook-and-spring seat along the slide; proposed bench step 23 measures it
TRAY_RUNNER_OVERLAP_MM = 45.0  # [assumed] engagement left in each of the two runner stages at full travel
TRAY_RUNNER_PLAY_MM = 0.25     # [assumed] vertical play in each runner joint until B-003 reports
TRAY_DROOP_MM = 1.0            # [derived] front edge of a fully extended tray with 100 cards, from the two values above (section_check.py)
TRAY_LOADED_KG = 0.24          # [derived] 100 cards at 1.814 g [verified, ADR-0003] plus a 60 g tray [assumed]
TRAY_UNSEATED_MM = 2.0         # [assumed] where a tray pushed "nearly shut" stops when its latch does not catch (the `unseated` fault).
                               # Above TRAY_SEAT_TOLERANCE_MM, so the seated switch reads open; proposed bench step 23 measures the real figure

# --- dwell times (T-0082). Travel times are not here: simulation/twin/movetime.py works them out from distance and
# the firmware limits in simulation/klipper/config/machine.cfg. These are the waits no limit explains ---------------------
GRIP_DWELL_S = 0.3             # [assumed] pump on to "vacuum has built, lift now", taken equal to RELEASE's 300 ms. TH-P7 passes anything up to
                               # 1.0 s. B-001 measures the pump; the service will wait on the sensor
PHOTO_SETTLE_S = 0.5           # [assumed] card stops swinging on the cup after arriving over the station. B-002 informs it
PHOTO_CAPTURE_S = 1.5          # [assumed] lights on, exposure settles, one frame, lights off. With the settle: 2 s, the mean lanes/qa/thresholds.md
                               # TH-R4 allows a picture. B-001 measures it
PICTURE_AGAIN_S = 0.6          # [assumed] another picture of the same card, as a focus sweep takes them (T-0547, T-0608): the lights' 0.3 s
                               # (`pi_camera.LIGHTS_S`), then a frame and working out how sharp it is. B-001 measures it
LENS_MOVE_S = 0.5              # [assumed] for the lens to arrive where it was sent (`pi_camera.LENS_S`); T-0597 and B-007 ask the real one
FIRMWARE_RESTART_S = 5.0       # [assumed] T-0100: Moonraker's firmware_restart until the state reads ready again (the board resets, Klipper
                               # reconnects and reloads its config). Not measured; B-001's bring-up can time it
KLIPPER_LOOKS_S = 91.0         # [measured: CI job 158660945731, 91.0 to 91.4 s] T-0349: how long Klipper looks for its board before it says
                               # there is none (state `startup`, then `error`)
READ_LIMIT_S = 10.0            # [assumed] ICD-03 section 3 (c): how long the service waits for a status read or an endpoint that gets no answer,
COMMAND_LIMIT_S = 30.0         # [assumed] and for a command (T-0381)
IDENTIFY_S = 3.0               # [assumed] ICD-06: identification on the Pi 4, "3 s mean or less" (149 ms measured on x86, finding T-0017)


# --- layouts -----------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Layout:
    """Which grid positions are what. Positions are numbered as ICD-01 section 2 numbers pockets: by column, so a
    layout whose ids lie in the starter's two columns (every layout in this file) reads the same at every width."""

    name: str
    roles: dict                 # pocket_id -> role, for the pockets that are not storage
    station: tuple = ()         # (position with no floor where the card is held for its picture, camera bay below it). Not pockets
    trays: tuple = ()           # pockets whose pile sits on a pull-out front tray


ENCLOSED_LAYOUT = Layout("enclosed", ENCLOSED_ROLES, STATION_POCKETS, TRAY_POCKETS)      # ADR-0015/0016, ICD-01 section 3: 29 storage pockets.
# The one machine there is (T-0130): what `Twin()` and `default_pockets()` build when told nothing. A `Twin` refuses a
# layout with no station; the only others in the repo move the scratch pockets about (times.py, software/planner_sim).


# --- wall width and numbering (ADR-0027, T-0163) -------------------------------------------------------------------------
# The wall grows one 1 x 2 column at a time from a 2 x 2 starter. A "column" here is ADR-0027's: one bin wide (216 mm),
# two levels high, 3 pocket columns x 2 rows x 2 levels = 12 grid positions. `Pocket.col` stays the pocket column (72 mm).
COLUMN_WIDTH_MM = POCKET_COLS_PER_BLOCK * PITCH_X_MM   # 216 [derived] ADR-0027 section 7: each add-on is + 216 mm of wall and of travel
POSITIONS_PER_COLUMN = POCKET_COLS_PER_BLOCK * POCKET_ROWS_PER_BLOCK * BLOCKS_HIGH   # 12 [derived] ADR-0027 section 6
COLUMNS_MIN = _table["columns"]["starter"]  # [assumed] ADR-0027, Tyler (O-5): the 2 x 2 starter is the smallest wall
COLUMNS_MAX = _table["columns"]["most"]  # [derived from assumed] ADR-0027 section 4: one starter's cable loop serves at most four columns
STRIKER_GAP_MM = 5.0           # [assumed] ADR-0027 section 6: with the mast at the last column's centre the cart's lever is 5 mm short of the striker
WALL_REMAINDER_FAULT_MM = 10.0 # [derived] ADR-0027 section 6: a measured travel more than this from a whole number of columns is a fault
WALL_SEARCH_MARGIN_MM = 20.0   # [derived] ADR-0027 section 6: no trip within four columns' travel plus this is a fault (cap missing, switch dead)
SEAM_TOLERANCE_MM = 0.45       # [derived from assumed] what one joint adds to the travel to the striker, counted in rack teeth: rail ends
                               # touch with a gap of 0 to 0.3 mm (ADR-0027 section 2) and the tooth spacing across a joint is within
                               # +/-0.15 mm (section 1). Print scale does not enter: the rack is printed with its base, so a short base has
                               # short teeth and the step count to its far end is unchanged. B-006 measures both
RACK_BACKLASH_MM = 0.45        # [derived from assumed] ADR-0027 Amendment 1 (section 1, "Pinion to rack distance"): drawn in, so that a seam
                               # 0.15 mm out cannot bind; was 0.25 before T-0177. The switch is met driving right, the same side as every
                               # arrival, so it adds once to the travel MEASURE_WALL reads
RACK_BACKLASH_RANGE_MM = (0.20, 0.70)   # [derived from assumed] same row: centre distance +/-0.2 and the riding motor's mount +/-0.14 move it
                               # +/-0.25 about the drawn value. B-006 (proposed) measures it; test_wall_width.py counts at both ends
PINION_AHEAD_MM = 85.85        # [derived] ICD-01 section 6, lanes/mech/section_check.py `TM_XC`: the track motor's axis, and the pinion on
                               # it, is this far to the right of the mast centre (the cup's X). So a bin column's third pocket is
                               # reached with the pinion already on the next base's rack (ADR-0027 Amendment 1)
NUMBERINGS = ("column", "row") # "column": ICD-01 section 2 (ADR-0027 section 6), `12 x column + 6 x level + 3 x row + k + 1`: a new column
                               # adds 12 ids at the end and every pocket keeps its own. The machine's only numbering since T-0177.
                               # "row": row by row along the whole wall, what ICD-01 carried before T-0166. Nothing outside
                               # test_wall_width.py builds it; it stays as the comparison that shows why the ADR numbers by column
                               # (a new column renumbers every pocket and strands the saved offsets)


@dataclass(frozen=True)
class Wall:
    """How wide the wall is and how its grid positions are numbered (ADR-0027). `Wall()` is the MVP: three columns,
    numbered by column as ICD-01 section 2, `machine.cfg` and the service number them (T-0177). `Wall(n)` is the same
    machine at 2 or 4 columns; every id it shares with a narrower wall names the same pocket."""

    columns: int = BLOCKS_WIDE
    numbering: str = "column"

    def __post_init__(self):
        if not COLUMNS_MIN <= self.columns <= COLUMNS_MAX:
            raise ValueError(f"a wall has {COLUMNS_MIN} to {COLUMNS_MAX} columns (ADR-0027), not {self.columns}")
        if self.numbering not in NUMBERINGS:
            raise ValueError(f"numbering is one of {NUMBERINGS}, not {self.numbering!r}")

    @property
    def pocket_cols(self) -> int:
        """Pocket columns along the wall (72 mm each): 6, 9, 12."""
        return self.columns * POCKET_COLS_PER_BLOCK

    @property
    def positions(self) -> int:
        """Grid positions, pockets and the station together: 24, 36, 48."""
        return self.columns * POSITIONS_PER_COLUMN

    @property
    def travel_x_mm(self) -> float:
        """Well centre to the last pocket column's centre (ICD-01 section 4): 433, 649, 865 [derived]."""
        return WELL_TO_FIRST_COLUMN_MM + (self.pocket_cols - 1) * PITCH_X_MM

    @property
    def striker_travel_mm(self) -> float:
        """Where the cart's wall-end switch meets the cap's striker, nominal: 438, 654, 870 [derived from assumed]."""
        return self.travel_x_mm + STRIKER_GAP_MM

    def pocket_id(self, col: int, row: int, level: int) -> int:
        """The id of the grid position at pocket column `col`, `row` (0 rear), `level` (0 bottom)."""
        if not (0 <= col < self.pocket_cols and 0 <= row < POCKET_ROWS_PER_BLOCK and 0 <= level < BLOCKS_HIGH):
            raise ValueError(f"no position col {col}, row {row}, level {level} in a {self.columns}-column wall")
        if self.numbering == "row":            # before T-0166: level x (2 x C) + row x C + col + 1
            return level * (POCKET_ROWS_PER_BLOCK * self.pocket_cols) + row * self.pocket_cols + col + 1
        column, k = divmod(col, POCKET_COLS_PER_BLOCK)    # ICD-01 section 2: 12 x column + 6 x level + 3 x row + k + 1
        return (POSITIONS_PER_COLUMN * column + POCKET_COLS_PER_BLOCK * POCKET_ROWS_PER_BLOCK * level
                + POCKET_COLS_PER_BLOCK * row + k + 1)

    def position(self, pocket_id: int) -> tuple[int, int, int]:
        """(col, row, level) of a grid position: the inverse of `pocket_id`."""
        if not 1 <= pocket_id <= self.positions:
            raise ValueError(f"no position {pocket_id} in a {self.columns}-column wall")
        n = pocket_id - 1
        if self.numbering == "row":
            return n % self.pocket_cols, n // self.pocket_cols % POCKET_ROWS_PER_BLOCK, n // (self.pocket_cols * POCKET_ROWS_PER_BLOCK)
        column, n = divmod(n, POSITIONS_PER_COLUMN)
        level, n = divmod(n, POCKET_COLS_PER_BLOCK * POCKET_ROWS_PER_BLOCK)
        row, k = divmod(n, POCKET_COLS_PER_BLOCK)
        return column * POCKET_COLS_PER_BLOCK + k, row, level

    def from_icd01(self, pocket_id: int) -> int:
        """This wall's id for the position ICD-01 section 2 numbers `pocket_id`. On a wall numbered by column that is
        `pocket_id` itself, at every width; only the old row numbering moves it."""
        return self.pocket_id(*Wall(self.columns).position(pocket_id))

    def layout(self, layout: Layout) -> Layout:
        """`layout`, whose ids are ICD-01's (every layout in this file), as this wall numbers it: unchanged unless the
        wall is numbered by row."""
        if self.numbering == "column":
            return layout
        move = self.from_icd01
        return Layout(f"{layout.name}, {self.columns} columns by {self.numbering}", {move(k): v for k, v in layout.roles.items()},
                      tuple(move(k) for k in layout.station), tuple(move(k) for k in layout.trays))


MVP_WALL = Wall()                      # 3 columns, numbered by column: what `Twin()` builds when told nothing


def rack_under_pinion(x_mm: float) -> int:
    """Which rack the pinion is on with the cup at track position `x_mm` (motion frame): 0 is the first column's base,
    j the base of column j, and the wall's column count the stub in the end cap. The well, and the first two pockets
    of column j, are on rack j; its third pocket is on rack j + 1 (ADR-0027 Amendment 1: "which rack a pocket is
    placed from") [derived from PINION_AHEAD_MM]."""
    x_bin = x_mm - (WELL_TO_FIRST_COLUMN_MM - PITCH_X_MM / 2)        # ICD-01 section 1: the well centre is at X_bin -37
    return max(0, int((x_bin + PINION_AHEAD_MM) // COLUMN_WIDTH_MM))


def columns_from_travel(travel_mm: float | None) -> int:
    """ADR-0027 section 6: the column count from the travel to the striker, `N = round((T - T2) / 216) + 2`, where T2
    is the starter's travel (433 mm plus the 5 mm gap). Raises ValueError for what the ADR calls a fault: no trip
    (`None`), a remainder beyond +/-10 mm, or a count outside 2 to 4. Proposed for the firmware's MEASURE_WALL (T-0169)
    or the service (T-0170); the twin only measures."""
    if travel_mm is None:
        raise ValueError("no trip within four columns plus 20 mm: the cap is missing or the wall-end switch failed")
    t2 = Wall(COLUMNS_MIN).striker_travel_mm
    n = round((travel_mm - t2) / COLUMN_WIDTH_MM) + COLUMNS_MIN
    remainder = travel_mm - t2 - (n - COLUMNS_MIN) * COLUMN_WIDTH_MM
    if abs(remainder) > WALL_REMAINDER_FAULT_MM:
        raise ValueError(f"travel {travel_mm:.2f} mm is {remainder:+.2f} mm from a whole number of columns")
    if not COLUMNS_MIN <= n <= COLUMNS_MAX:
        raise ValueError(f"travel {travel_mm:.2f} mm reads as {n} columns; a wall has {COLUMNS_MIN} to {COLUMNS_MAX}")
    return n

# A stalled track motor (T-0369, T-0390; ICD-03 section 4)
TRACK_POLE_PAIR_MM = 1.25      # [derived] 4 full steps = 64 microsteps: a stalled motor loses whole pole pairs
TRACK_SLIP_MM = 0.625          # [derived] machine.cfg `_TRACK.slip_steps`, 32 microsteps: HOME counts a stall from here on
TRACK_LOOK_EVERY = 5           # [assumed: finding T-0494; settled by B-002] machine.cfg `_TRACK.look_every`: every fifth level change with the pump off
                               # homes the track alone before the lift moves (T-0520)
TRACK_LOOK_EXTRA_S = 0.865     # [derived from measured: live_track.py, a simulated board, T-0494] what such a look takes beside its moves: 1.24 s in
                               # all, less 5 mm back at 40 mm/s and on again at 20
BRIDGE_TURN_MM = 0.8           # [derived from assumed: finding T-0336] how far a jam may shift the cup sideways at the front row
BRIDGE_LEVER_REAR_MM = 19.5    # [derived] section_check.py `cup_lever`: 116.5 mm from the track to the cup at the front row, less the
                               # pitch: at the rear row the same turn shifts the cup by a sixth of that


@dataclass
class FaultRates:
    """Probability of each fault per opportunity. All [assumed] until B-002 measures them."""

    missed: float = 0.0        # [assumed] per pick attempt: the cup comes up empty
    double: float = 0.0        # [assumed] per pick attempt from a stack of two or more: two cards come up
    jam: float = 0.0           # [assumed] per place: the card lodges in the pocket mouth
    blocked: float = 0.0       # [assumed] per place: the card stops on the mouth but stays on the cup (software/service/STATE_MACHINE.md, TO_DST)
    unseated: float = 0.0      # [assumed] per tray pushed shut by hand: the latch does not catch and the tray stops TRAY_UNSEATED_MM out
    no_trigger: float = 0.0    # [assumed] per TOUCH: the cup switch never trips and the probe runs to its bound, 2.0 mm under the level's floor (T-0109; Klipper's
                               # "No trigger on probe after full movement", ICD-03 section 3 b). A failed or unplugged switch


# A non-zero set to exercise the fault paths. Invented round numbers, not estimates. [assumed] until B-002.
ASSUMED_RATES = FaultRates(missed=0.02, double=0.01, jam=0.005)


@dataclass
class Params:
    faults: FaultRates
    seed: int = 0
    place_error_mm: float = 0.75       # [assumed] ADR-0003: +/- placement error budget, drawn uniformly per travel
    lead_in_mm: float = 2.5            # [assumed] finding T-0012: mouth lead-in per side; beyond it a place jams
    touch_noise_mm: float = 0.05       # [assumed] ADR-0002 D3 needs "well under 0.3 mm"; B-002 measures it
    vacuum_sealed_kpa: float = -20.0   # [assumed] ADR-0002 uses -20 kPa as its working level; pump data unpublished
    vacuum_ok_below_kpa: float = -10.0 # [assumed] threshold for "a card is on the cup"; set in B-002
