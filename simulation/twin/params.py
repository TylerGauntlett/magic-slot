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
