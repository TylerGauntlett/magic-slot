# Architecture v1

Status: **Rewritten 2026-12-04 by T-0066** to describe the machine as the lanes have decided it since G0.
The G0 baseline (v0, approved by Tyler on 2026-12-01) is the previous version of this file in git history
(last commit 8b7995f); section 8 lists every difference. Since ADR-0014 the repo is agent-owned and changes to this
file are listed for Tyler in `human/REVIEW.md` rather than approved first.
**Changed 2026-12-05 by T-0125:** a touch screen on the machine (requirement R14, ADR-0025), on Tyler's words of
2026-12-05: "an lcd attached to the machine that lets you see the catalog, similar to a 3d printer screen".
**Changed 2026-12-05 by T-0155:** the wall grows one 1 × 2 column at a time from a 2 × 2 starter (requirements R10,
R12, R15, R16, ADR-0027), on Tyler's words of 2026-12-05: "new ones can be added to the end ... connect together
such that the rail is automatically extended and contained within the box ... detect how many boxes are connected".
The track belt, the one-piece rails and growing upward leave the design.
**Changed 2026-12-06 by T-0097:** the outside size as drawn (widths with the 82 mm end cap, four depth figures,
275 mm tall), the covers that lift off on magnets (ADR-0018, Tyler's O-1) in place of an unbroken lid, trays held by
magnets with no pop (ADR-0016 Amendment 4), a cost floor with what is unpriced (section 1, "Cost"), and section 8's
capacity row compared like with like. Nothing was re-decided: each change carries a decision already merged.
**Changed 2026-12-25 by T-0200:** the cost restated from the parts register ($1,310.84, was "about $710"), the depth with
the screen's frame (271 mm, was 254), the load a lid carries (0.45 kg, was 2 kg), where the photo station is, and the count of
firmware commands dropped (ICD-03 lists them). Nothing was re-decided here either.

How settled each part is: the **form** (closed, stackable bins with trays) is Tyler's direction (ADR-0015). The
concept (stacked pockets, one suction picker) was approved at G0 (ADR-0001). Everything else here comes from ADRs
at *Proposed*, decided by the owning lane and open to Tyler's override in its lane report. **Nothing has been built**:
dimensions, speeds and capacities are `[assumed]` or `[derived from assumed]` unless they carry a `[verified: …]`
or `[measured: …]` tag. `docs/evidence-audit.md` lists the outside claims and which are checked.

This file is an overview. When it disagrees with an interface document in `docs/interfaces/`, the interface
document is right and this file is out of date.

## 1. Concept

A closed box of identical printed **bins**, each holding six **pockets** of up to 100 cards, with one **retriever**
inside that carries a suction cup. The same mechanism files cards, stores them and brings them back. The 3D demo at
the top of `README.md` shows the whole process and is the project's blueprint (ADR-0017).

- **Card**: nominally 63 × 88 mm [verified: https://mtg.wiki/page/Card, 2026-12-01], but defined as 2.5 × 3.5 in = 63.5 × 88.9 mm [verified: https://draftsim.com/mtg-card-size/, 2026-12-01]. Anything a card goes into is designed for the larger size until bench request B-004 measures real cards (ADR-0012). 0.305 mm thick, 1.81 g [verified: https://mtg.wiki/page/Card, 2026-12-01].
- **Bin**: a closed box like a large tissue box, 216 × 247 × 100 mm as a module with its back cover (printed body 216 × 197 × 100) [derived from assumed, ADR-0016 Amendment 1, finding `lanes/cad/findings/T-0067.md`], with 3 × 2 pockets in front and a 50 mm **corridor** along the back. It fits the A1's 256 × 256 × 256 mm build volume [verified: https://cdn.shopify.com/s/files/1/0635/8247/0318/files/A1_Spec_EN_1.pdf, 2026-12-01]. Bins stack and sit side by side; the corridors of a wall join into one enclosed shaft. The rear wall is a back cover, one per column, held on magnets (ADR-0018).
- **Starter and add-on columns** (ADR-0027): the smallest machine is the **starter**, the lift tower plus two columns of two bins (2 × 2). Capacity grows by **add-on columns**, one bin wide and two high, pushed onto the right-hand end one at a time, up to four columns on one starter [derived, ADR-0027 section 4]. An add-on holds storage, its own 216 mm of both rails and its own length of the track's rack, and nothing wired except the sensors of its own covers. The first build is the starter plus one add-on.
- **Base module** under each column, 70 mm high [assumed]: the track rail, the rack and the cable trough. The two bases of the starter also hold the pump and valve, the control board, the Pi and the power entry: about 270 cm² of parts on 349 cm² of floor [derived from assumed, ADR-0027 section 5].
- **Lift tower and end cap**: a floorless module 120 mm wide at the left end, where the retriever changes level, parks and homes, and an 82 mm cap at the right end [derived from assumed, ADR-0027 Amendment 1; was 50 mm]. The cap is passive, carries a 22-tooth stub of the rack because the pinion runs 56 mm past the last column, and moves to the new end when a column is added.
- **Joint frame**: a fixed printed rib, about 20 mm wide, across the top and down the back at each column's right edge. It holds the ends of the top rail; lids and back covers sit between the ribs (ADR-0027 section 2).
- **Screen**: a 5-inch touch panel on the front of the lift tower, upright, 91.5 × 143.4 mm [verified: https://pip-assets.raspberrypi.com/categories/1083-raspberry-pi-touch-display-2/documents/RP-010430-MM-1-touch-display-2-5-inch-product-brief.pdf, 2026-12-05] (ADR-0025), showing the same app the phone shows. Its printed frame stands 21 mm in front of the bins [measured in CAD: `demo/cad_positions.json`, `screen_frame`].
- **Covers**: the top and the back come off by hand, held by magnets: five top plates and three back covers on the first build, the machine still powered (ADR-0018, Tyler's O-1). One loop of magnet-operated switches stops every move while a cover is off. A cover is opened only to clear a jammed or dropped card; in normal use nobody reaches inside (requirement 5). Put no more than **0.45 kg** on top, a deck box or a phone: the lift homes against the underside of the lid, and a heavier load bends it too far [derived from assumed, ADR-0018 Amendment 2; B-002 step 42 checks it].
- **Trays**: the feed, retrieved and reject piles sit on three trays that slide out of the front of one bin (the input/output bin), so a pile is loaded and taken outside the machine.
- **Pockets are ordered stacks.** Cards are not physically sorted; the catalog knows each card's pocket and its depth in the stack.

### The retriever

Three ordinary motor-driven axes and one small suction cup (ADR-0002, ADR-0003, ADR-0016):

| Axis | What moves | Drive | Travel, first build | Tag |
| --- | --- | --- | --- | --- |
| Track (X) | A cart carrying the mast, on a bought aluminium rail in the base, one length per column | A pinion on a motor riding the cart, on a rack printed into every base | 649 mm; 216 mm more or less per column | [derived from assumed] ADR-0016, ADR-0027 |
| Lift (Z) | A carriage on the mast, which stands in the corridor | Leadscrew, 8 mm per turn; 2 mm per turn is the drop-in fallback | 141.3 mm | [derived] ADR-0016 |
| Reach (Y) | The pick head, along a **fixed beam** that runs from the lift carriage over the pockets | Toothed belt | 117 mm | [derived] ADR-0016 |

The beam does not retract: a rigid arm long enough to reach the front row needs about 185 mm behind the pockets and
the corridor has 47 mm [derived, ADR-0016]. So the retriever can change level only in the lift tower, which costs
about 2.5 s of extra travel on an average move between levels [derived; track speed 200 mm/s assumed].

The pick head is a small silicone bellows cup (13 mm nominal) on a sprung plunger with a contact switch. A 24 V pump and a vent
valve sit still in the base; one tube runs to the cup. Picking two cards at once is the main risk; the defences are
peel posts on the head, a lip at the pocket mouth, and a check of the stack's height at every touch (one card is
0.305 mm). None of this is proven until bench request B-002.

### What it does

- **Filing (intake)**: put a face-down stack on the feed tray and push it in. For each card: pick it, hold it over
  the **photo station** (a fixed camera looking up, ADR-0013), identify it, put it in a pocket. A card that cannot
  be named goes to the reject tray; a card whose name is certain but whose printing is not is filed and listed in
  the app for review (C-45). Each card is identified once, at intake (C-07).
- **Retrieval**: the retriever moves the cards above the wanted one to another pocket ("digging") and leaves them
  there, then puts the wanted card on the retrieved tray. When the job is done a hand pulls the tray out:
  it is held shut by a magnet pair and a 4 mm lip, with no latch, spring or pop, and a switch in the bin's lintel tells
  the service it is seated (ADR-0016 Amendment 4, finding `lanes/mech/findings/T-0165.md`).
- **When something goes wrong**: the service on the Pi runs every pick and place as a small state machine
  (`software/service/STATE_MACHINE.md`, 12 states). It retries a missed pick, repairs a double pick on the spot from
  two height readings, marks a pocket *suspect* when it cannot be sure, and stops and asks for a person when a card
  is jammed or dropped.

### Size, capacity and speed

| | Starter (2 × 2) | First build (starter + 1 column) | Largest (starter + 2) | Tag |
| --- | --- | --- | --- | --- |
| Outside width | 634 mm | 850 mm | 1,066 mm | [derived from assumed] ADR-0027 Amendment 1 (tower 120 + 216 per column + cap 82) |
| Outside depth | 247 mm at the bins; 250 at a column post; 251 over the tray lips; 254 from a lip to a post; **271 from the screen's frame to a post** | same | same | [measured in CAD] `demo/cad_positions.json` (`screen_frame` front at y −24, `frame0` back at y 247); finding `lanes/mech/findings/T-0165.md` |
| Outside height | 275 mm | 275 mm | 275 mm | [measured in CAD] `bin_shell.OUTSIDE`, finding T-0124; ADR-0018 Amendment 1 |
| Pocket positions | 24 | 36 | 48 | [derived] 12 per column |
| Kept back: 3 trays, 2 scratch, 2 for the photo station | 7 | 7 | 7 | [assumed] ICD-01 section 3; all in the first column |
| Storage pockets | 17 | 29 | 41 | [derived] |
| Cards, every pocket full / at 85 % fill | 1,700 / about 1,445 | 2,900 / about 2,465 | 4,100 / about 3,485 | [derived] at 100 cards per pocket [assumed] |

Each add-on column adds 12 storage pockets: 1,200 cards full, about 1,020 at 85 % fill. The machine finds how many
columns it has by driving the cart to the end cap and measuring the travel, and adds or sets aside their pockets in
the catalog without anyone editing a setting (R16, ADR-0027 section 6).

The footprint to plan a shelf for is the deepest figure, **271 mm**. Only the lift tower, at the left end, is that deep:
the screen's frame stands in front of it. Along the rest of the wall the deepest is 254 mm, and the bins alone are 247 mm.

Known trade-off: dense and cheap, but retrieval is sequential. Targets, all `[assumed]` until B-002 measures a
cycle (`lanes/qa/thresholds.md`): 18 s per filed card, so 100 cards in about 30 minutes; 15 s per pocket-to-pocket
move; one card back in minutes; the first pull of a new 100-card deck is about 1,930 moves [simulated,
`lanes/app/findings/T-0019.md`] and runs overnight. Tyler accepted those speeds for the MVP (Q-008). The G0 planning
figure of 12 s per move was one vendor's best case ("up to 300 cards/hour" [verified:
https://www.magic-sorter.com/the-machine, 2026-12-01]); plan across 12–30 s until B-002.

### Cost

**Buying the first build's parts comes to about $1,311 at the prices read so far.** The one record of prices is the
parts register, `release/bom/bom.csv`, where every row carries the seller's page and the day its price was read
(2026-12-04 to 2026-12-24 for the rows below). `python3 lanes/bom/build_bom.py` adds it up; the figures here are its
output on 2026-12-25, and when they differ from what it prints today, the script is right.

| Block | Amount | Tag |
| --- | --- | --- |
| Parts the first build needs, 88 rows | $1,304.98 | [derived from the read prices: `release/bom/bom.csv`, `use` = machine, `required` = yes] |
| A mains cord, needed only if you have none (S-032) | $5.86 | [verified: https://www.mouser.com/c/wire-cable/cable-assemblies/ac-power-cords/?plug=NEMA+5-15P&receptacle=IEC-320-C13&wire+gauge+-+awg=18+AWG, 2026-12-04] |
| **Parts for the first build, 89 rows** | **$1,310.84** | [derived] sum of the two |

- **In it:** whole packs and spares, because that is how the parts are sold (50 magnets where 46 are used, ten cover
  sensors where eight are). Some of these parts serve the bench tests first and go into the machine after.
- **Left out, with a price:** the Pi 4, its memory card and its USB-C supply, which Tyler owns ($103.45 to buy new), and
  $213.29 of parts and tools only the bench tests use, $141.70 of it optional
  [derived from the read prices: `release/bom/bom.csv`, `use` = owned and bench only].
- **Left out, with no price settled:** the printing filament other than the photo station's grey spool, about 3 kg
  [assumed: a 0.35 fill, no slicer has run], which is about $69 at the $22.99 a kilogram read on 2026-12-09
  (`lanes/bom/build_bom.py`, "NOT IN THE TOTAL"); one 1 kg spool of PETG; one cord grommet.
- **Left out of every figure:** shipping from about 30 sellers, and sales tax.

So this is neither a floor nor a final total: spares and the cord make it a little more than the machine strictly holds,
and the parts left out make the real bill higher. It has risen with almost every parts list since the first count of
about $710 on 2026-12-06. The bom report names $600 as the cost at which it would say so to Tyler
(`lanes/bom/RECORD.md`); it has said so, and nothing waits on it. For scale: the G0 spec guessed $110–160 from memory
(`docs/evidence-audit.md`, C-41).

**One more column** adds $62.96 in parts at the one order's prices, or $95.94 bought alone in whole packs, its
filament included [derived from the read prices and an assumed fill: `lanes/bom/build_bom.py`, "ADD-ON COLUMN KIT"].

## 2. System diagram

```mermaid
flowchart LR
  subgraph Phone["Phone or laptop"]
    UI[Web app]
  end
  subgraph Tower["Front of the lift tower"]
    SCR[Touch screen:<br/>the same web app, full screen]
  end
  subgraph Pi["Raspberry Pi 4, in the base"]
    SVC[Service: catalog, planner,<br/>pick-and-place sequencing]
    REC[Recognition]
    KL[Klipper + Moonraker]
  end
  subgraph Base["Base module"]
    BRD[Control board]
    VAC[Pump + vent valve]
    SEN[Vacuum sensor]
  end
  subgraph Bins["Bins, tower and cap"]
    RET[Retriever: track, lift, reach,<br/>cup and contact switch]
    CAM[Photo station: camera + lights]
    TRAY[Three trays + seated switches]
    POCK[Printed pockets]
  end
  UI <-->|ICD-04| SVC
  SCR <-->|display cable; a browser on the Pi, ICD-04| SVC
  SVC --- REC
  CAM -->|ICD-06| REC
  SVC -->|ICD-03, named commands| KL
  KL -->|USB| BRD
  BRD -->|ICD-02| RET
  BRD --> VAC
  VAC -.->|one tube| RET
  SEN -->|ICD-02, to the Pi| SVC
  TRAY -->|ICD-02, to the Pi| SVC
  RET ---|ICD-01| POCK
  SVC ---|ICD-05| DB[(Catalog and move log)]
```

## 3. Subsystems and owning lanes

| Subsystem | Design | Lane | Decided in |
| --- | --- | --- | --- |
| Bins, back covers, lids, bases, tower, cap, joint frames, trays | Printed in pieces of at most 250 mm; bins snap together; bases join sideways on pins and a latch, so a column is added from the right (ADR-0027) | `cad` (geometry from `mech`) | ADR-0015, ADR-0016, finding `lanes/cad/findings/T-0065.md` |
| Track (X) | Rack and pinion: a rack of 69 teeth printed into each 216 mm base, a bought 20-tooth pinion on a motor riding the cart [assumed; bench request B-006 proposed]. Cart on wheels on a bought 2020 rail in the base; a second rail under the lid guides the mast top. Both rails are in column lengths (543 mm in the starter, 216 mm per add-on) that meet on a printed wedge rib | `mech` | ADR-0003, ADR-0016, ADR-0027 |
| Lift (Z) | Leadscrew on a one-piece mast in the corridor; the lift must hold with power off (B-002 steps 19–20) | `mech` | ADR-0003, ADR-0016 |
| Reach (Y) | Belt moving the head along a fixed beam inside a 15 mm band above the pocket walls | `mech` | ADR-0016 |
| Pick head | Bellows cup, sprung plunger, contact switch, peel posts; lip at the pocket mouth; stack-height check | `mech` | ADR-0002 |
| Vacuum | 24 V pump and vent valve in the base, one tube to the cup; vacuum sensor read by the Pi | `mech` + `elec` | ADR-0002, ADR-0012 |
| Control electronics | 3D-printer control board (BIGTREETECH SKR Mini E3 V3.0) with three motors; a 24 V desktop adapter for the machine and the Pi's own USB-C supply: two wall plugs, no mains wiring (C-05) | `elec` | ADR-0005 |
| Motion firmware | Klipper on the board, Moonraker on the Pi. The service sends only the named commands of ICD-03 section 1; the firmware decides nothing from a measurement, because a macro cannot act on what it has just measured [verified, finding `lanes/fw/findings/T-0015.md`] | `fw` | ICD-03 |
| Camera and lighting | Camera Module 3, standard lens, two diffused LED strips. The station is pocket 7, in the first column's top bin (the input/output bin), which has walls and no floor. The camera sits in pocket 1, directly below, and photographs the card while the cup holds it at travel height, 112.8 mm above the lens [derived from assumed, ADR-0013 Amendment 1]. The standard lens focuses from 10 cm, the Wide from 5 cm [verified: https://cdn.sparkfun.com/assets/c/b/3/a/1/Camera_Module_3_Product_Brief.pdf, 2026-12-01]. | `vision` (position with `elec`) | ADR-0006, ADR-0013 |
| Recognition | Card outline → deskew → perceptual hash against Scryfall images → reading the collector line. On 1,200 degraded real card images the name was right 99.8 % of the time and never confidently wrong, but the printing was confidently wrong for 9.2 % [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47286504729, 2026-12-04, finding `lanes/vision/findings/T-0058.md`]; T-0073 replaces the printing rule | `vision` | ICD-06 |
| Service, catalog and planner | Sequences every pick and place; ordered list per pocket, append-only move log; plans digs and deck pulls | `app` | ICD-05, `lanes/app/RECORD.md` |
| Companion app | Web app served by the Pi on the home network: add cards, search, retrieve, decks, review, export for Moxfield | `app` | `lanes/app/RECORD.md`, ICD-04 |
| Screen on the machine | Raspberry Pi Touch Display 2, 5-inch, on the Pi's display socket, powered from the Pi; a full-screen browser on the Pi shows the companion app: status, search, start and stop a job, answer a prompt. The phone stays the way in for decklists, review and export | `app` (what it shows), `elec` (connection), `cad` (frame) | ADR-0025 |
| Machine twin and the demo | A software copy of the machine with faults injected; the 3D demo is built from it and from the CAD parts | `sim` | ADR-0007, ADR-0017 |
| Parts sourcing | Verified BOM with part IDs and substitutes | `bom` | `release/bom/bom.csv` |
| Guides | Assembly, setup, user manual | `docs` | — |
| Verification | Pass thresholds, bench protocols, cold-read reviews | `qa` | `lanes/qa/thresholds.md` |
| Integration | ICDs, cross-lane ADRs, risk register, release manifest | `sys` | this file |

## 4. Interfaces (ICDs, frozen at G2)

All six exist at Draft in [`docs/interfaces/`](interfaces/README.md), which also lists the open disagreements
between lanes and who settles each.

| ICD | Boundary | Owner |
| --- | --- | --- |
| [ICD-01](interfaces/ICD-01-mechanical.md) | Mechanical: frames, pocket grid and numbering, axis travel, the space each part must stay inside | `mech` |
| [ICD-02](interfaces/ICD-02-electrical.md) | Electrical: supplies, board channels, Pi signals, moving cables | `elec` |
| [ICD-03](interfaces/ICD-03-motion.md) | Motion: named commands, what the service reads, error strings | `fw` |
| [ICD-04](interfaces/ICD-04-service-api.md) | Service API: between the web app and the service | `app` |
| [ICD-05](interfaces/ICD-05-catalog-schema.md) | Catalog schema: cards, pockets, move log, suspect pockets | `app` |
| [ICD-06](interfaces/ICD-06-vision.md) | Vision: capture geometry and lighting; picture in, identification out | `vision` |

## 5. Build stages (map to phases)

*Rewritten 2026-12-06 by T-0139 to match `meta/PHASES.md` and ADR-0023: one order for every bought part, placed by
Tyler at the order point (G3); bench tests with bought parts come after it, in F4.*

0. **Nothing to buy** (any time): measure real cards (B-004); print a tolerance coupon (B-003); test the shelf
   joint (B-005).
1. **Integrated without hardware** (F3, ends at G3, the order point): every part designed and drawn at its real
   size, the hardware gate green at one commit, one parts list for the machine and both bench tests with prices
   under 30 days old, the guides at draft (ADR-0023, OP-1 to OP-14). Nothing is bought before it.
2. **Order, then bench first** (F4): Tyler places the one order. On delivery, the **recognition bench** (B-001: Pi,
   camera, lights, software, hand-held cards, no mechanics) and the **pick rig** (B-002 stage 1: the cup on a
   hand-held handle, 100 picks; stage 2: the head on the real lift over one pocket, 500 cycles). If a cup cannot
   lift exactly one card, the fallback is a roller feeder per pocket (ADR-0001, option D), which changes the
   pockets; a redesign that changes bought parts gets a supplementary parts list (ADR-0023 decision 7).
3. **MVP** (F4, Tyler's G4): the first build above, as the starter plus one add-on column (R12), so the first build
   proves the joint, the rails meeting and the column count. Six bins, three bases, the tower and cap, three joint
   frames, one two-level mast. 29 storage pockets, about 2,900 cards when full **[assumed]**.
4. **Expansion** (after release): a second add-on column brings 41 storage pockets, 4,100 cards full and about
   3,485 at 85 % fill **[derived from assumed]**. The 4,000-card target (R6) is met only with every pocket full;
   a fifth column would need a different cable stowage (ADR-0027 section 4). Growing upward is out of scope (O-5).

Virtual work does not wait for any stage: the twin, the demo, the CAD and the software run on `[assumed]` values
until a bench result replaces them.

## 6. Risks

The working list is [`docs/risks.md`](risks.md): 33 risks, each with one owning lane and the bench test or task
that would retire it. The ones that could send the concept back to ADR-0001: an undetected double pick (RK-01),
picks failing too often (RK-02), the stack-height check being too coarse (RK-04), a placed card missing its pocket
(RK-05). All four wait on B-002.

## 7. G0 decisions

Recorded in `human/GATES.md`. Still in force: the 3 × 2 wall as the MVP (now built as starter plus one add-on), minutes per card accepted, stacked pockets
with one suction picker, no budget ceiling.

## 8. What changed since the G0 baseline

| G0 baseline (v0) | Now | Source |
| --- | --- | --- |
| A wall of open blocks, served from the front by a picker | Closed, stackable bins with the retriever inside, behind and above the pockets; unbroken lid | ADR-0015 (Tyler, 2026-12-04) |
| Input, output and reject pockets | Three trays that slide out of the front of one bin | ADR-0015 addendum 2 |
| Block 216 × 194 × 90 mm | Bin 216 × 247 × 100 mm with its back cover | ADR-0016 Amendment 1, finding T-0067 |
| — | Lift tower (120 mm) and end cap (82 mm); first build 850 mm wide, 247 mm deep at the bins and 271 at the screen's frame, 275 mm tall | ADR-0016 Amendments 1 and 4, ADR-0027 Amendment 1, findings T-0124, T-0144 and T-0165 |
| An open wall: every part in reach | Top plates and back covers lift off on magnets, powered, with a cover loop that stops every move | ADR-0018 (Tyler, O-1, 2026-12-05) |
| Track: a printed rack on each bottom block | Belt on one bought rail in the base | ADR-0003, ADR-0016 |
| Lift: a geared motor climbing a printed rack column | Leadscrew on a one-piece mast | ADR-0003, ADR-0016 |
| Reach: a belt-driven slide, about 200 mm | A head on a fixed beam, 117 mm; levels change only in the tower | ADR-0016 |
| Separator lip against double picks | Lip, peel posts on the head and a stack-height check; a *suspect pocket* state in the catalog | ADR-0002, ICD-05 |
| Pump on or near the picker; sensor optional | Pump and valve in the base; vacuum sensor read by the Pi | ADR-0002, ADR-0012 |
| 5 V buck for the Pi | The Pi's own USB-C supply; two wall plugs | ADR-0005 |
| Pick and place as firmware macros | Sequenced step by step by the service on the Pi | finding T-0015, ICD-03 |
| Camera on the lift carriage, photographing every card moved | Fixed photo station; each card identified once, at intake | ADR-0006, ADR-0013 |
| Low confidence → reject pocket | Three outcomes: exact, name only (filed and listed for review), none (reject tray) | ICD-06, finding T-0058 |
| 31 storage pockets, about 2,600 cards at 85 % fill; 49 and 4,165 at 85 % with a third level | 29 storage pockets, **about 2,465 at 85 % fill** (2,900 full); growth by columns, not levels: 41 and about 3,485 at 85 % (4,100 full) at four columns | ICD-01 section 3, ADR-0027 Amendment 1 |
| 12 s per move as the planning figure | Targets of 18 s per filed card and 15 s per move | `lanes/qa/thresholds.md`, Q-008 |
| Top risks: eight rows here | `docs/risks.md` | finding `lanes/sys/findings/T-0002.md` |
| No screen: the app on a phone or laptop only | A touch screen on the tower front showing the same app; the phone app stays (R14) | ADR-0025 (Tyler, 2026-12-05) |
| Track: belt on one bought rail in the base (v1) | Rack printed into every base, pinion on a motor riding the cart; rails in column lengths | ADR-0027 (Tyler, O-5, 2026-12-05) |
| Growth: longer rails and belt per added bin; a third level for 4,000 cards | A 2 × 2 starter plus 1 × 2 add-on columns, up to four columns; the machine counts them; growing upward out of scope | ADR-0027 (Tyler, O-5, 2026-12-05) |
