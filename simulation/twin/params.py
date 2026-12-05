"""Every number the twin uses, with its evidence tag (CLAUDE.md: "evidence tags on every number that matters").

Nothing here is measured. A value tagged [assumed] is a placeholder until the bench request named beside it
reports; change it here and nowhere else. Sources are files in this repository.
"""
from __future__ import annotations

from dataclasses import dataclass

# --- card -----------------------------------------------------------------------------------------
CARD_THICKNESS_MM = 0.305      # [verified: https://mtg.wiki/page/Card, 2026-12-01] via docs/ARCHITECTURE.md

# --- wall geometry (MVP: 3 blocks wide x 2 high, 3 x 2 pockets per block) --------------------------
BLOCKS_WIDE = 3                # [assumed] docs/ARCHITECTURE.md "the default 3 x 2 wall"
BLOCKS_HIGH = 2                # [assumed] same
POCKET_COLS_PER_BLOCK = 3      # [assumed] docs/ARCHITECTURE.md "3 x 2 pockets"
POCKET_ROWS_PER_BLOCK = 2      # [assumed] same
PITCH_X_MM = 72.0              # [assumed] ADR-0003: 216 / 3
PITCH_Y_MM = 97.0              # [assumed] ADR-0003: 194 / 2
PITCH_Z_MM = 100.0             # [assumed] ADR-0016: level pitch (was 90, ADR-0003). 40.8 wall + 59.2 headroom, see ENCLOSURE_* below
FRONT_ROW_Y_BIN_MM = 48.5      # [derived] ICD-01 section 2, bin frame: front-row pocket centre from the bins' front face (97 / 2)
REAR_ROW_Y_BIN_MM = 145.5      # [derived] ICD-01 section 2, bin frame: rear-row centre (row 0, next to the corridor): 48.5 + 97
FRONT_POCKET_Y_MM = FRONT_ROW_Y_BIN_MM   # deprecated name, kept for cad/ and lanes/mech (both mean the front row). The twin no
                                         # longer applies it to row 0, which is the REAR row (docs/interfaces/README.md, conflict 3)
POCKET_FLOOR_MM = 3.0          # [assumed] ADR-0003 via ICD-01 section 2: pocket floor above the bin's underside
POCKET_WALL_TOP_MM = 40.8      # [measured: finding T-0057, on the built solid] wall top above a bin's underside
POCKET_MOUTH_MM = round(POCKET_WALL_TOP_MM - POCKET_FLOOR_MM, 1)   # 37.8 [derived] finding T-0057: wall top above an empty storage-pocket
                                                         # floor; where the switch trips on a card lodged in the mouth (was 56.5, ADR-0003)
TRAY_FLOOR_RISE_MM = 1.8       # [assumed] finding T-0065 (the drawn tray): a tray's pile sits this much above a storage pocket's
                               # floor. ICD-01 section 2 says 6.0 (3 + 4 runner + 2 tray = 9.0 above the underside): open, see finding T-0063
POCKET_CAPACITY = 100          # [assumed] ICD-05 section 3.2 planning value

# --- motion frame (ICD-01 section 1): X track from the well centre, Y reach from the corridor end, Z lift ----------
WELL_TO_FIRST_COLUMN_MM = 73.0 # [derived] ICD-01: X_motion of column 0 = 36 (half a pitch) + 37 (well centre left of the first bin)
REACH_HOME_TO_REAR_ROW_MM = 10.0   # [derived] ICD-01: Y_motion of row 0; the head homes 10 mm behind the rear-row centre

# --- reserved pockets (ICD-05 section 3.2: one input, one output, one reject, two scratch) ---------
# The open wall of ADR-0003, before ADR-0015. No longer the default (T-0092): see DEFAULT_LAYOUT further down.
DEFAULT_ROLES = {1: "input", 2: "output", 3: "reject", 4: "scratch", 5: "scratch"}  # [assumed] which ids; counts from ICD-05


# --- enclosed bin modules (ADR-0015, Tyler 2026-12-04) ---------------------------------------------
# Each block is a closed "tissue box" bin; track and retriever run inside a service corridor at the back of the
# bins. Feed, retrieved and reject piles sit on front trays (addendum 2). This is ENCLOSED_LAYOUT below (T-0063).
ENCLOSURE_CORRIDOR_MM = 50.0   # [assumed] ADR-0015, kept by ADR-0016: corridor depth behind the pockets; 194 + 50 = 244 inside, 247 outside as drawn with the 3 mm front face (cad, T-0067) <= 250 (A1)
ENCLOSURE_SHELL_MM = 3.0       # [assumed] ADR-0015: shell wall
ENCLOSURE_BASE_MM = 70.0       # [assumed] ADR-0015: base module for pump, valve, controller, supply; ADR-0016 puts the track (X rail, cart) in it
ENCLOSED_ROLES = {28: "input", 29: "output", 30: "reject", 20: "scratch", 21: "scratch"}  # [assumed] top level, under the lid
STATION_POCKETS = (19, 1)      # [assumed] ADR-0013 in this layout: open floor behind the feed (19), camera bay below (1)
TRAY_POCKETS = (28, 29, 30)    # [assumed] ADR-0015 addendum 2: feed, retrieved and reject piles sit on pull-out front trays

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
IDENTIFY_S = 3.0               # [assumed] ICD-06: identification on the Pi 4, "3 s mean or less" (149 ms measured on x86, finding T-0017)


# --- layouts -----------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Layout:
    """Which grid positions are what. Positions are numbered as ICD-01 section 2 numbers pockets."""

    name: str
    roles: dict                 # pocket_id -> role, for the pockets that are not storage
    station: tuple = ()         # (position with no floor where the card is held for its picture, camera bay below it). Not pockets
    trays: tuple = ()           # pockets whose pile sits on a pull-out front tray


OPEN_WALL_LAYOUT = Layout("open-wall", DEFAULT_ROLES)                                    # ADR-0003: 31 storage pockets, no station, no trays
ENCLOSED_LAYOUT = Layout("enclosed", ENCLOSED_ROLES, STATION_POCKETS, TRAY_POCKETS)      # ADR-0015/0016, ICD-01 section 3: 29 storage pockets

# What `Twin()` and `default_pockets()` build when told nothing: the enclosed machine, the one the project builds (T-0092).
# Nothing in this folder, demo/ or cad/ depends on it: each names its layout, and conftest.py runs this folder's tests
# under both values (T-0091). The open wall stays only until a sim clean-up deletes it (finding T-0091).
DEFAULT_LAYOUT = ENCLOSED_LAYOUT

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
