# Requirements

Status: **Approved at G0, 2026-12-01; R14 added 2026-12-05, R10 and R12 amended and R15–R16 added 2026-12-05, all on Tyler's words (change log at the end).** Source: Tyler's decisions in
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
| R10 | Modular, growing in **1 wide × 2 high add-on columns** joined to the right-hand end, one column at a time, each adding capacity. The smallest machine is the **2 wide × 2 high starter**; the wall is always 2 high (O-5) |
| R11 | Buildable by a reasonably technical person with no prior knowledge of belts, gears, motors or displays, from a step-by-step guide |
| R12 | The MVP is the 2 × 2 starter plus one 1 × 2 add-on column (the 3 wide × 2 high wall of today), so the column joint, the rail extending through it and the machine detecting it are all proven by the first build; MVP before polish |
| R13 | No fixed budget; prefer reasonably cheap parts |
| R14 | A screen on the machine, like a 3D printer's, that shows the catalog and what the machine is doing (ADR-0025). The companion app (R4) stays |
| R15 | Every component of the machine (motors, boards, Pi, power, pump and valve, screen and the like) fits in the **base of the first two columns** of the 2 × 2 starter. An add-on column carries storage and the length of rail it needs, contained inside its own box; joining it to the end of the wall extends the rail by itself, with no rail, belt or cable to cut, replace or re-route by hand (O-5) |
| R16 | The machine detects how many add-on columns are connected and uses all of their storage: the catalog, filing and retrieval take in a new column's pockets without the user editing a configuration (O-5) |

## Want

- Faster retrieval: minutes per card is accepted for the MVP (G0); improve from bench data
- Pulled cards tracked as checked out to a deck, and checked back in on return

## Out of scope

Growing upward (more than 2 high) (O-5). Sleeved cards; foil, condition and language tracking; grading; pricing; selling the machine.

## Deliverables

The release bundle defined in `meta/PHASES.md`: BOM, print set, firmware, software, assembly guide,
setup guide, user manual.

## Change log

- 2026-12-05, T-0125: **R14 added.** Tyler, 2026-12-05, after looking at the demo: "Also potentially an lcd attached
  to the machine that lets you see the catalog, similar to a 3d printer screen"; asked which of his points to take
  up: "All 3." (`human/REVIEW.md` section 0, override O-2). Reverses "no screen on the machine" (ADR-0022 decision
  5). What the screen is, shows and costs: [ADR-0025](decisions/ADR-0025-screen-on-the-machine.md).
- 2026-12-05, human-assist R-20261205-1900: **R10 and R12 amended, R15 and R16 added** (override O-5). Tyler,
  2026-12-05: "add a new requirement to the machine to ensure the boxes are modular and new ones can be added to the
  end. i envision the 2x2 being the smallest configuration (meaning all the components must fit in the base of only
  the first 2), then the additional 1x2 boxes can be added (meaning the right most boxes today when looking at it
  could be added). These should connect together such that the rail is automatically extended and contained within
  the box. this would allow the machine to "grow" in 1x2 sets as needed (this increases capacity with each box). the
  system should be able to detect how many boxes are connected and utalize the additional storage". Readings, marked
  as such: growth is sideways only, so "upward" leaves R10 and goes to Out of scope; "base of only the first 2" means
  the base under the starter's two columns, with the lift tower at the left end still part of the starter if the
  design keeps it; "the rail" means every rail that runs along the wall (the track rail in the base and the top
  rail of ADR-0016 Amendment 2). The MVP is still 3 × 2 (G0 scope stands), now built as starter plus one add-on.
  How it is met: T-0155.
