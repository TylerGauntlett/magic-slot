# Requirements

Status: **Approved at G0, 2026-12-01; R14 added 2026-12-05 on Tyler's words (change log at the end).** Source: Tyler's decisions in
[Card Catalog — Machine Design Spec](https://claude.ai/artifact/EV9T9fZHuvgc2iLuEvPFSn) and the project brief of 1 Dec 2026.

## Purpose

Take a stack of Magic cards in, store them, keep a digital catalog of what is inside, and hand
back specific cards on request from a companion app. It replaces phone-scanning new cards and
hand-syncing decks with a digital collection.

## Must

| ID | Requirement |
| --- | --- |
| R1 | Intake: accept a stack of unsleeved standard cards (63 × 88 mm) and identify each to the exact printing |
| R2 | Store cards and always know where each one is |
| R3 | Retrieve a named card, or a pasted decklist, to an output position without the user digging by hand |
| R4 | Companion app: search the catalog, request retrieval, fix misidentified cards, export for Moxfield |
| R5 | Catalog tracks printing and count only (no foil, condition or language) |
| R6 | Target capacity about 4,000 cards; collection grows about 200 cards a month |
| R7 | Every printed part fits a Bambu Lab A1 (256 mm cube); print in pieces where needed |
| R8 | Everything not printed is an off-the-shelf part; bought aluminium rail is acceptable |
| R9 | Runs on a Raspberry Pi 4 |
| R10 | Modular: identical add-on storage extends capacity sideways and upward; default 3 wide × 2 high |
| R11 | Buildable by a reasonably technical person with no prior knowledge of belts, gears, motors or displays, from a step-by-step guide |
| R12 | The MVP is the default 3 wide × 2 high wall, so modular joints, track and column are proven by the first build; MVP before polish |
| R13 | No fixed budget; prefer reasonably cheap parts |
| R14 | A screen on the machine, like a 3D printer's, that shows the catalog and what the machine is doing (ADR-0025). The companion app (R4) stays |

## Want

- Faster retrieval: minutes per card is accepted for the MVP (G0); improve from bench data
- Pulled cards tracked as checked out to a deck, and checked back in on return

## Out of scope

Sleeved cards; foil, condition and language tracking; grading; pricing; selling the machine.

## Deliverables

The release bundle defined in `meta/PHASES.md`: BOM, print set, firmware, software, assembly guide,
setup guide, user manual.

## Change log

- 2026-12-05, T-0125: **R14 added.** Tyler, 2026-12-05, after looking at the demo: "Also potentially an lcd attached
  to the machine that lets you see the catalog, similar to a 3d printer screen"; asked which of his points to take
  up: "All 3." (`human/REVIEW.md` section 0, override O-2). Reverses "no screen on the machine" (ADR-0022 decision
  5). What the screen is, shows and costs: [ADR-0025](decisions/ADR-0025-screen-on-the-machine.md).
