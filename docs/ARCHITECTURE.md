# Architecture v0

Status: **Approved as baseline at G0, 2026-12-01.**
This restates spec v0.3 ([source doc](https://claude.ai/artifact/EV9T9fZHuvgc2iLuEvPFSn)) as lanes and
interfaces. Dimensions, speeds and costs below come from that spec and are **[assumed]** until a
task verifies or a bench test measures them; nothing here has been built.

## Concept

A wall of identical printed storage blocks, served from the front by one picker carrying a suction
cup and a camera. The same mechanism does intake, storage and retrieval.

- **Storage block**: one printed tray, about 216 × 194 × 90 mm, with 3 × 2 pockets of up to 100 cards each. Blocks bolt together sideways and upward with one joint design.
- **Pockets are ordered stacks.** Cards are not physically sorted; the catalog knows each card's pocket and depth.
- **Intake**: face-down stack in the input pocket → picker lifts the top card → camera on the carriage photographs the face → card is filed.
- **Retrieval**: picker moves the cards above the target to another pocket ("digging"), then delivers the target to the output pocket.
- **Reserved pockets**: input, output, reject, two scratch.

Known trade-off: dense and cheap, but retrieval is sequential. Spec planning figure is 12 s per card
move, i.e. several minutes for an average dig. Pocket depth and placement policy are the tuning knobs.

## System diagram

```mermaid
flowchart LR
  subgraph Phone/Laptop
    UI[React web app]
  end
  subgraph Pi[Raspberry Pi 4]
    API[FastAPI service]
    DB[(SQLite catalog + move log)]
    PLAN[Retrieval / placement planner]
    REC[Recognition: outline → hash → OCR]
    MR[Klipper + Moonraker]
    SCRY[(Scryfall bulk data)]
  end
  subgraph Machine
    CAM[Camera + LED lighting]
    MCU[Printer control board, TMC2209]
    AX[3 steppers: track X, lift Z, reach Y]
    VAC[Pump + vent valve + cup]
    SW[Endstops + cup contact switch]
    WALL[Printed blocks, track, column]
  end
  UI <-->|ICD-04 HTTP| API
  API --- DB
  API --- PLAN
  API --- REC
  REC --- SCRY
  CAM -->|CSI| REC
  API -->|ICD-03 motion commands| MR
  MR -->|USB| MCU
  MCU -->|ICD-02 wiring| AX
  MCU --> VAC
  SW --> MCU
  AX ---|ICD-01 mechanical| WALL
```

## Subsystems and owning lanes

| Subsystem | Proposed design (from spec) | Lane |
| --- | --- | --- |
| Storage blocks, joints, housing | Printed trays with locating pins and bolts; plinth for electronics | `cad` (geometry from `mech`) |
| Track (X) | Rack segment on each bottom block, pinion on picker base; fallback: bought aluminium extrusion | `mech` |
| Lift (Z) | Geared stepper climbing a stackable rack column; also does the pick plunge | `mech` |
| Reach (Y) | Belt-driven slide, about 200 mm travel | `mech` |
| Pick head | Silicone bellows cup, spring plunger, contact switch; separator lip at pocket mouth against double picks | `mech` |
| Vacuum | Micro diaphragm pump, 3-way valve to vent | `mech` + `elec` |
| Control electronics | 32-bit 3D-printer board with TMC2209 drivers; 24 V supply; 5 V buck for the Pi | `elec` |
| Motion firmware | Klipper on the board, Moonraker API on the Pi; pick and place as macros | `fw` |
| Camera and lighting | Pi camera on the lift carriage looking up; diffused LED strips | `vision` |
| Recognition | Card outline → deskew → perceptual hash against Scryfall images → OCR of collector line; low confidence → reject pocket + review queue | `vision` |
| Catalog and planner | Ordered list per pocket, append-only move log; planner minimises moves for single cards and decklists | `app` |
| Companion app | Web app served by the Pi; search, retrieve, review queue, calibration screen, Moxfield CSV export | `app` |
| Parts sourcing | Verified BOM with part IDs and substitutes | `bom` |
| Guides | Assembly, setup, user manual | `docs` |
| Verification | Thresholds, bench protocols, cold-read reviews | `qa` |
| Integration | ICDs, ADRs, risk register, release manifest | `sys` |
| Simulation | Digital twin and end-to-end tests across all subsystems (ADR-0007) | `sim` |

## Interfaces (ICDs, frozen at G2)

| ICD | Boundary | Owner |
| --- | --- | --- |
| ICD-01 | Mechanical: coordinate system, pocket pitch, block joint, mounting patterns, envelope each part must stay inside | `mech` |
| ICD-02 | Electrical: connectors, pin map, voltages, currents, cable lengths | `elec` |
| ICD-03 | Motion: named commands (home, pick, place, photo position), units, error codes | `fw` |
| ICD-04 | Service API: endpoints and schemas between app UI and service | `app` |
| ICD-05 | Catalog schema: card instance, pocket, move log, Scryfall IDs | `app` |
| ICD-06 | Vision: image in, identification + confidence out; capture geometry and lighting | `vision` |

## Build stages (map to phases)

1. **Recognition bench** (F3, B-001): Pi, camera, lights, software, hand-fed cards. No mechanics.
2. **Pick rig** (F3, B-002): lift axis, cup, pump, one pocket; 500 pick-and-place cycles, count failures.
3. **MVP** (F4): the default 3 × 2 wall — six blocks, three track segments, a two-level column — doing
   intake, storage and retrieval. Spec capacity: 31 storage pockets, about 2,600 cards in normal use **[assumed]**.
   Built block by block, so the first block and picker can be exercised before the rest is printed.
4. **Expansion** (after release): a third level (3 × 3) reaches the 4,000-card target.

## Top risks

| Risk | Mitigation | Proven by |
| --- | --- | --- |
| Double picks or missed picks corrupt the catalog | Separator lip, stack-height check, identify every card in transit | B-002 |
| Curled cards break the cup seal | Bellows cup, optional vacuum sensor, retry then reject | B-002 |
| Retrieval too slow | Shallower pockets, placement policy, batch planning; roller feeder per pocket as fallback | planner simulation, then MVP |
| Printed racks too imprecise | Contact-switch confirmation at each pocket; extrusion fallback | B-002, MVP |
| Misidentified printings | OCR cross-check, confidence threshold, review queue | B-001 |
| Lift drops when unpowered | Geared motor, park low before shutdown, soft stop | MVP |
| Camera cannot focus at carriage distance | Check datasheet before choosing camera | F1 vision task |

## G0 decisions

Recorded in `human/GATES.md`.
