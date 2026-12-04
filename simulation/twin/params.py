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
PITCH_Z_MM = 90.0              # [assumed] ADR-0003: block height
FRONT_POCKET_Y_MM = 48.5       # [assumed] ADR-0003: rear pocket centre 145.5 minus one Y pitch
POCKET_MOUTH_MM = 56.5         # [assumed] ADR-0003: plunge from the mouth to an empty pocket floor
POCKET_CAPACITY = 100          # [assumed] ICD-05 section 3.2 planning value

# --- axis travel ----------------------------------------------------------------------------------
TRAVEL_X_MM = 576.0            # [assumed] ADR-0003 (the digest lists 648 vs 576 as open in T-0050)
TRAVEL_Y_MM = 200.0            # [assumed] ADR-0003 "about 200"
TRAVEL_Z_MM = 160.0            # [assumed] ADR-0003 "about 160"

# --- reserved pockets (ICD-05 section 3.2: one input, one output, one reject, two scratch) ---------
DEFAULT_ROLES = {1: "input", 2: "output", 3: "reject", 4: "scratch", 5: "scratch"}  # [assumed] which ids; counts from ICD-05


# --- enclosed bin modules (ADR-0015, Tyler 2026-12-04) ---------------------------------------------
# Each block is a closed "tissue box" bin; track and retriever run inside a service corridor at the back of the
# bins. Feed and retrieved piles sit under openings in the top lid. Used by demo/; the twin's own defaults above
# move to this layout in T-0063.
ENCLOSURE_CORRIDOR_MM = 50.0   # [assumed] ADR-0015: corridor depth behind the pockets; 194 + 50 = 244 <= 250 (A1)
ENCLOSURE_SHELL_MM = 3.0       # [assumed] ADR-0015: shell wall
ENCLOSURE_BASE_MM = 70.0       # [assumed] ADR-0015: base module for pump, valve, controller, supply
ENCLOSED_ROLES = {28: "input", 29: "output", 30: "reject", 20: "scratch", 21: "scratch"}  # [assumed] top level, under the lid
STATION_POCKETS = (19, 1)      # [assumed] ADR-0013 in this layout: open floor behind the feed (19), camera bay below (1)
TRAY_POCKETS = (28, 29, 30)    # [assumed] ADR-0015 addendum 2: feed, retrieved and reject piles sit on pull-out front trays
TRAY_EJECT_MM = PITCH_Y_MM     # [assumed] a tray slides out one pocket depth, so the whole pile is outside the front face


@dataclass
class FaultRates:
    """Probability of each fault per opportunity. All [assumed] until B-002 measures them."""

    missed: float = 0.0        # [assumed] per pick attempt: the cup comes up empty
    double: float = 0.0        # [assumed] per pick attempt from a stack of two or more: two cards come up
    jam: float = 0.0           # [assumed] per place: the card lodges in the pocket mouth


# A non-zero set to exercise the fault paths. Invented round numbers, not estimates. [assumed] until B-002.
ASSUMED_RATES = FaultRates(missed=0.02, double=0.01, jam=0.005)


@dataclass
class Params:
    faults: FaultRates
    seed: int = 0
    seconds_per_move: float = 12.0     # [assumed] docs/ARCHITECTURE.md; plan across 12-30 s until B-002
    place_error_mm: float = 0.75       # [assumed] ADR-0003: +/- placement error budget, drawn uniformly per travel
    lead_in_mm: float = 2.5            # [assumed] finding T-0012: mouth lead-in per side; beyond it a place jams
    touch_noise_mm: float = 0.05       # [assumed] ADR-0002 D3 needs "well under 0.3 mm"; B-002 measures it
    vacuum_sealed_kpa: float = -20.0   # [assumed] ADR-0002 uses -20 kPa as its working level; pump data unpublished
    vacuum_ok_below_kpa: float = -10.0 # [assumed] threshold for "a card is on the cup"; set in B-002
