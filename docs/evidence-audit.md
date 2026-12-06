# Evidence audit of the architecture's external claims

Task T-0001 · Run R-20261201-2014-worker · All lookups made 2026-12-01.

**Corrected 2026-12-06 by T-0097** (run R-20261206-1003-worker): C-09, C-12 and C-20 now carry what T-0002 read on
2026-12-01 when the two Magic Sorter sources opened (`docs/risks.md` section 4). T-0097 tried to re-read both pages
and could not (the fetch was not approved in an unattended run), so the readings are T-0002's, made through a fetch
agent that quoted the pages back. The headline count becomes 23 verified at least in part, 17 assumed. Section 7
lists how vendor-page tags in other files must be written.

This audit checks every figure in `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md` and the source spec
([Card Catalog — Machine Design Spec](https://claude.ai/artifact/EV9T9fZHuvgc2iLuEvPFSn)) that comes from the
outside world, and tags it. It does not judge the design; it says which numbers a lane may rely on.

**Result: of 40 external claims, 20 are verified at least in part and 20 remain assumed *[2026-12-06: 23 and 17 after C-09, C-12 and C-20]*, each with an owning lane; 7 were corrected.** No correction overturns
the baseline concept. Three matter to design work now: the card may be up to 0.5 mm wider and 0.9 mm
taller than the spec says (C-02), the 12 s per move planning figure is a vendor's best case, not a
conservative one (C-10), and nothing read shows a Pi doing recognition on its own (C-16).

## How to read the tags

| Tag | Meaning here |
| --- | --- |
| `[verified: <url>, 2026-12-01]` | The page was opened in this run and states the figure. For vendor pages this verifies that the vendor *claims* it, not that it is true. |
| `[assumed]` | Not confirmed. Either no source was found, the source could not be opened, or it is a design choice of this project that only a bench test can confirm. |
| `[measured: B-xxx]` | None yet. Nothing has been built. |

Derived numbers (arithmetic on other numbers) carry the tag of their weakest input. The arithmetic itself
was re-run for this audit and is shown in section 3.

## 1. External claims

"Where" is `A` for ARCHITECTURE.md, `R` for REQUIREMENTS.md, `S` for the source spec.

### Cards and printer

| ID | Claim | Where | Tag | Source | Note |
| --- | --- | --- | --- | --- | --- |
| C-01 | Bambu Lab A1 build volume is 256 × 256 × 256 mm | R7, S | `[verified: https://cdn.shopify.com/s/files/1/0635/8247/0318/files/A1_Spec_EN_1.pdf, 2026-12-01]` | [Bambu spec sheet](https://cdn.shopify.com/s/files/1/0635/8247/0318/files/A1_Spec_EN_1.pdf), [Tom's Hardware](https://www.tomshardware.com/3d-printing/bambu-lab-a1-review) | "Build Volume: 256*256*256 mm³". Usable area with purge and clip exclusions not checked; the ≤ 250 mm design rule covers it `[assumed]`. |
| C-02 | A standard card is 63 × 88 mm | R1, S | **Corrected.** Nominal 63 × 88 mm `[verified: https://mtg.wiki/page/Card, 2026-12-01]`; the imperial definition is 2.5 × 3.5 in = 63.5 × 88.9 mm `[verified: https://draftsim.com/mtg-card-size/, 2026-12-01]` | [MTG Wiki](https://mtg.wiki/page/Card), [Draftsim](https://draftsim.com/mtg-card-size/) | Two sources disagree by 0.5 mm and 0.9 mm. Design to the larger size until cards are measured. See C-07. |
| C-03 | A card is about 0.3 mm thick | S | `[verified: https://mtg.wiki/page/Card, 2026-12-01]` | [MTG Wiki](https://mtg.wiki/page/Card) | 12 pt stock = 0.3048 mm, non-foil. Foil thickness not found `[assumed]`. |
| C-04 | 100 cards make a 30 mm stack | S | `[assumed]` | derived from C-03 | 100 × 0.3048 = 30.5 mm for flat, compressed, non-foil cards. A loose stack of real, slightly curled cards will be taller; nobody has measured it. |
| C-05 | A card weighs about 2 g | S | **Corrected** to 1.81 g `[verified: https://mtg.wiki/page/Card, 2026-12-01]` | [MTG Wiki](https://mtg.wiki/page/Card) | 0.064 oz. The spec's "2 g" was a round-up; harmless. |
| C-06 | Card corner radius | not in docs | 2.5 mm `[verified: https://mtg.wiki/page/Card, 2026-12-01]`; Draftsim says about 3 mm | as C-02 | Added because pocket corners must clear it. |

### Comparable machines (prior art)

| ID | Claim | Where | Tag | Source | Note |
| --- | --- | --- | --- | --- | --- |
| C-08 | Magic Sorter claims up to 300 cards per hour | S | `[verified: https://www.magic-sorter.com/the-machine, 2026-12-01]` | [The machine](https://www.magic-sorter.com/the-machine) | "Speed: up to 300 cards/hour (depending on sorting rules)". Vendor claim, upper bound. |
| C-09 | Magic Sorter holds about 250 cards per position | S | *[2026-12-06:]* **Verified as a vendor claim** `[verified: https://www.magic-sorter.com/documentation/faq-troubleshooter, 2026-12-01]` (read by T-0002) | [FAQ](https://www.magic-sorter.com/documentation/faq-troubleshooter), [The machine](https://www.magic-sorter.com/the-machine) | The FAQ says each position holds up to 250 cards, 190 for thicker cards, up to 3,000 in total. The product page gives "Capacity: 1000-3000 cards" and "Positions: 30". A vendor's capacity, not a measured pick rate: it shows a shipping vacuum sorter picks from stacks deeper than our 100, not that ours will (RK-02, RK-04). *Was (2026-12-01): "Corrected: not found", the FAQ returned a server error.* |
| C-10 | 12 s per move is "the rate a comparable commercial machine claims" | A, S | **Corrected.** 3,600 s ÷ 300 = 12 s is that machine's *best* case, for one-way sorting on an open gantry `[assumed]` as a figure for this machine | derived from C-08 | Our move adds a reach into a roofed pocket and a photo stop. 12 s is an optimistic planning figure, not a conservative one. T-0019 should simulate 12 s, 20 s and 30 s. |
| C-11 | Magic Sorter is a vacuum pick-and-place machine that drops cards from a few millimetres, with drop height as a setting | S | `[verified: https://www.magic-sorter.com/documentation/hardware-settings, 2026-12-01]` | [Hardware settings](https://www.magic-sorter.com/documentation/hardware-settings), [The machine](https://www.magic-sorter.com/the-machine) | "gently released inside the buckets from just a few millimeters". |
| C-12 | Magic Sorter bends each card against a separator to shed double picks | A (pick head row), S | *[2026-12-06:]* **Partly verified** `[verified: https://www.magic-sorter.com/documentation/faq-troubleshooter, 2026-12-01]` (read by T-0002); the mechanism `[assumed]` | [FAQ](https://www.magic-sorter.com/documentation/faq-troubleshooter), [STL repository](https://github.com/MagicSorter/magic-sorter-files) | The FAQ says bending the card is required so that any card beneath detaches, and that it does not damage cards; the STL repository lists a part named "SEPARATOR DYNAMIC" `[verified: https://github.com/MagicSorter/magic-sorter-files, 2026-12-01]`. How the bend is made (against what, by how much) is not stated. So bending to separate has a shipping precedent (it supports ADR-0002's peel posts), but our geometry is unproven until B-002. *Was (2026-12-01): "Corrected: not found".* |
| C-13 | Magic Sorter uses a rack and pinion, with a known fault of the pinion losing contact | S | `[verified: https://www.magic-sorter.com/documentation/setup-the-machine, 2026-12-01]` | [Setup](https://www.magic-sorter.com/documentation/setup-the-machine) | The page does not say which axis. The rack sits on four oversized (not slotted) holes; the fix is to loosen, push the rack onto the pinion, retighten. Lesson for `mech` stands: racks need adjustment. |
| C-14 | Magic Sorter's pump seal can stick after idle | S | `[verified: https://www.magic-sorter.com/documentation/setup-the-machine, 2026-12-01]` | as C-13 | "the seal around the vacuum cylinder gets stuck". |
| C-15 | Magic Sorter uses a Pi 4 (2 GB), Pi Camera v2, TMC2209 drivers, GT2 belts, endstops | S | `[verified: https://www.magic-sorter.com/resources/material-list-and-spare-parts, 2026-12-01]` | [Material list](https://www.magic-sorter.com/resources/material-list-and-spare-parts) | Motors, control board, pump and cup are not listed there. Supports "a Pi 4 can run a vacuum sorter with recognition"; their recognition software is not public. |
| C-16 | Portera's scanner shows "a Pi is enough for capture and OCR", at 20–25 cards a minute | S | Speed `[verified: https://www.raspberrypi.com/news/mtg-trading-card-scanner/, 2026-12-01]`. **Conclusion corrected**: `[assumed]` | [Raspberry Pi news](https://www.raspberrypi.com/news/mtg-trading-card-scanner/) | The builder dropped on-device OpenCV and Tesseract for AWS Rekognition in the cloud. The article is evidence for capture on a Pi, not for recognition on one. |
| C-17 | Sorting Robotics: cameras and silicone suction cups, 1,000 cards in 1–2 hours | S | `[verified: https://techcrunch.com/2019/02/28/this-robot-automatically-sorts-and-prices-cards-from-magic-the-gathering/, 2026-12-01]` | [TechCrunch, 2019](https://techcrunch.com/2019/02/28/this-robot-automatically-sorts-and-prices-cards-from-magic-the-gathering/) | 3.6 to 7.2 s per card. A 2019 article; whether the product still ships was not checked. |
| C-18 | Fraens scanner: printed rollers with O-rings pull one card off the bottom of a stack | S | `[verified: https://hackaday.com/2025/03/26/3d-printed-scanner-automates-deck-management-for-trading-card-gamers, 2026-12-01]` | [Hackaday](https://hackaday.com/2025/03/26/3d-printed-scanner-automates-deck-management-for-trading-card-gamers) | Relevant to fallback option D. |
| C-19 | Moss Machine: open-source recognition, "with OCR as a second check" | S | Open source and perceptual hash `[verified: https://kairicollections.github.io/Moss-Machines-Magic-the-Gathering-sorting/, 2026-12-01]`. **OCR corrected: not found** `[assumed]` | [Moss Machine](https://kairicollections.github.io/Moss-Machines-Magic-the-Gathering-sorting/) | 256-bit pHash, about 2 s per card self-reported, two vacuum pumps. Licence is CC BY-NC-SA 4.0: read it for ideas, do not copy code into this repo without a licence decision. |
| C-20 | Magic Sorter prints camera and motor-adjacent parts in PETG because PLA sags | S | *[2026-12-06:]* `[verified: https://github.com/MagicSorter/magic-sorter-files, 2026-12-01]` (read by T-0002) | [STL repository](https://github.com/MagicSorter/magic-sorter-files) | All parts PLA except motor-adjacent parts (PETG or ASA, for heat) and camera parts (PETG, because PLA sags over time). Owner: `cad`; risk RK-11. *Was (2026-12-01): `[assumed]`, repository not opened.* |

### Components

| ID | Claim | Where | Tag | Source | Note |
| --- | --- | --- | --- | --- | --- |
| C-21 | Camera Module 3 Wide focuses close enough | A (risk row), S | Minimum focus 5 cm (Wide), 10 cm (standard) `[verified: https://cdn.sparkfun.com/assets/c/b/3/a/1/Camera_Module_3_Product_Brief.pdf, 2026-12-01]` | [Product brief](https://cdn.sparkfun.com/assets/c/b/3/a/1/Camera_Module_3_Product_Brief.pdf), [product page](https://raspberrypi.com/products/camera-module-3) | The brief is a reseller-hosted copy of the Raspberry Pi document. Closes the datasheet half of the risk; see section 3 for what it implies for the carriage. |
| C-22 | Camera Module 3 field of view and resolution | not in docs | Wide 102° × 67°, standard 66° × 41°; 4608 × 2592 px, Sony IMX708 `[verified: same brief, 2026-12-01]` | as C-21 | Added because capture geometry (ICD-06) depends on it. |
| C-23 | Camera Module 3 works on a Pi 4 | A, S | `[verified: same brief, 2026-12-01]` | as C-21 | "compatible with all Raspberry Pi computers"; 15-pin 1 mm FPC, 200 mm cable supplied. A carriage-mounted camera needs a longer cable `[assumed]`; Magic Sorter uses a camera-over-Ethernet extender board (C-15 source). |
| C-24 | TMC2209 drivers suit NEMA 17 motors | A, S | 4.75–29 V, 2 A RMS (2.8 A peak), UART, StallGuard4 `[verified: https://www.analog.com/en/products/tmc2209.html, 2026-12-01]` | [Analog Devices](https://www.analog.com/en/products/tmc2209.html) | The same page's headline says "up to 1.4A"; the features list is used here. Current available on a given board is lower and set by that board `[assumed]`. |
| C-25 | BigTreeTech SKR Mini E3 is a 32-bit board with built-in TMC2209 drivers | S | `[verified: https://global.bttwiki.com/SKR%20MINI%20E3.html, 2026-12-01]` (V3.0) | [BTT wiki](https://global.bttwiki.com/SKR%20MINI%20E3.html) | STM32G0B1 (Cortex-M0+), TMC2209 in UART mode, motor ports X, Y, Z (two sockets), E; 12/24 V input; three PWM fan outputs; bed and hotend heater outputs. Driver count (4) and endstop count not stated on the page `[assumed]`. |
| C-26 | Pump and valve can switch from the board's fan or heater outputs | S | `[assumed]` | — | Outputs exist (C-25). Their current rating and whether Klipper can drive them as plain pins were not confirmed. Owner: `elec`, `fw`. |
| C-27 | Klipper runs on that board, with the Pi as host over USB | A, S | `[assumed]` | [Klipper overview](https://www.klipper3d.org/Overview.html) | The pages opened do not state it in a quotable sentence, and the BTT wiki page does not mention Klipper. Widely done, but not verified here. Owner: `fw` (T-0015). |
| C-28 | Klipper can run a non-printer machine: three axes, no heaters, pump and valve as outputs, contact switch as a probe | A, S | `[assumed]` | — | This is the question T-0015 exists to answer; T-0040 will show it in simulation. |
| C-29 | Moonraker gives an HTTP API for sending moves | A, S | `[assumed]` | [Moonraker docs](https://moonraker.readthedocs.io/en/stable/configuration/) | The configuration page opened does not describe the API. Owner: `fw` (T-0015). |
| C-30 | "A Pi cannot generate precise stepper timing on its own" | S | `[assumed]` | — | Reasoning, not a sourced fact. It does not change the design. |
| C-31 | Raspberry Pi 4 runs recognition, catalog, app and Klipper together | A, R9, S | `[assumed]` | — | The Pi 4 specification page did not load. Magic Sorter runs a comparable workload on 2 GB (C-15). The spec asks for 4 GB or more; RAM of Tyler's Pi is not recorded. Owner: `vision` (T-0017 measures it), `elec`. |
| C-32 | Pi needs a 5 V 3 A supply; machine needs 24 V 4–5 A | S | `[assumed]` | — | No power budget exists yet. Owner: `elec` (T-0014). |
| C-33 | NEMA 17 has far more torque than needed; a geared (about 5:1) stepper holds the lift and slows a drop | A, S | `[assumed]` | — | The load is the carriage, arm and camera, not the 1.8 g card, and its mass is unknown. A planetary gearbox can be back-driven; "slows a drop" is unproven. Owner: `mech` (T-0011). |
| C-34 | A 10–15 mm silicone bellows cup lifts one card | A, S | `[assumed]` | — | Force is not the issue (section 3). Seal on curled or foil cards and pulling air through card stock to the card beneath are contact physics: B-002 only. Owner: `mech` (T-0010). |
| C-35 | Printed rack and pinion is accurate enough to place a cup on a 63 mm card, across block joints | A, S | `[assumed]` | — | C-13 shows a shipping rack needing adjustment. Owner: `mech` (T-0011), then B-002. |

### Data and software

| ID | Claim | Where | Tag | Source | Note |
| --- | --- | --- | --- | --- | --- |
| C-36 | Scryfall offers bulk data downloads | A, S | `[verified: https://www.scryfall.com/docs/api/bulk-data, 2026-12-01]` | [Scryfall bulk data](https://www.scryfall.com/docs/api/bulk-data) | Default Cards 420 MB, All Cards 2.01 GB, Unique Artwork 193 MB, Oracle Cards 138 MB (uncompressed JSON). Collected every 12 hours; Scryfall suggests weekly refresh is enough for card data. |
| C-37 | Bulk data includes set codes, collector numbers and reference images | S | `[assumed]` | as C-36 | The page does not list fields. Bulk files are JSON, so images are separate downloads; how many, how large, and under what rate and usage rules is unchecked. Owner: `vision`, `app` (T-0018). |
| C-38 | Perceptual hash of the art then OCR of the collector line identifies the exact printing | A, S | `[assumed]` | — | pHash matching is used by a working project (C-19). Exact-printing accuracy is the subject of T-0017 and B-001. |
| C-39 | Moxfield imports a CSV of count, name, set code and collector number | A, R4, S | `[assumed]` | [third-party description of Moxfield's export](https://scrytics.com/blog/mtg-collection-import-export) | Only a third party's list of Moxfield *export* columns was found (Count, Name, Set Code, Collector Number, Condition, Language, Foil, Tags, Last Modified). Moxfield's own import help was not found. Owner: `app`. |
| C-40 | Moxfield has no openly supported API | S | `[assumed]` | — | Not confirmed either way. The CSV route does not depend on it. |

### Cost

| ID | Claim | Where | Tag | Source | Note |
| --- | --- | --- | --- | --- | --- |
| C-41 | Parts cost about US$110–160 excluding Pi and filament | S | `[assumed]` | — | The spec itself says "estimates from memory, not checked prices", and it was for a one-block proof of concept. The MVP is now the 3 × 2 wall. No price in this project is verified. Owner: `bom`. |

## 2. Project-internal figures (design choices, all `[assumed]`)

These are not external claims; they are this project's own proposals. Listed so no one mistakes them for facts.

| ID | Figure | Where | Owner | Note |
| --- | --- | --- | --- | --- |
| C-07 | Pocket 64.5 × 89.5 mm inside, 35 mm deep | S | `mech`, `cad` | Clearance is 1.5 mm each way on a 63 × 88 card but only 1.0 × 0.6 mm on a 63.5 × 88.9 card (C-02), before print tolerance. Needs a card measurement and a printed test pocket. |
| C-42 | Block 216 × 194 × about 90 mm, 3 × 2 pockets, 600 cards | A, S | `mech`, `cad` | Fits the A1 (C-01) and the ≤ 250 mm rule. Leaves 5.6 mm and 5.0 mm per wall (section 3). |
| C-43 | 45 mm headroom above pockets | S | `mech` | Must hold the arm, cup, plunger travel and a lifted, flexing card. |
| C-44 | Reach travel about 200 mm | A, S | `mech` | Rear pocket centre is roughly 145 mm behind the block front; aisle clearance unknown. |
| C-45 | Wall 650 × 350 × 250 mm | S | `mech`, `cad` | Width checks (3 × 216 = 648). Depth and height include an undesigned aisle and plinth. |
| C-46 | Up to 100 cards per pocket, 85 % working fill | A, S | `mech`, `app` | 100 flat cards = 30.5 mm in a 35 mm pocket (C-04). |
| C-47 | 31 storage pockets, about 2,600 cards (3 × 2); 49 and about 4,150 (3 × 3) | A, S | `app` | Arithmetic checks (section 3). Rests on C-46. |
| C-48 | Height check tells one card from two by 0.3 mm | A, S | `mech`, `fw` | Needs lift repeatability well under 0.3 mm on a printed rack with a compressible stack. B-002. |
| C-49 | A column above 3–4 levels sways | S | `mech` | No analysis behind it. |
| C-50 | 500 pick-and-place cycles is the pick-rig test size | A, S | `qa` | Zero failures in 500 only shows a failure rate below about 0.6 % at 95 % confidence; a 4,000-card intake needs better. T-0020 sets the threshold. |

## 3. Arithmetic re-run

| Check | Working | Result |
| --- | --- | --- |
| Moves per hour at 12 s | 3,600 ÷ 12 | 300 ✓ |
| Monthly intake | 200 × 12 s | 40 min ✓ |
| Average dig, pocket of 85 | mean 42 cards above the target, plus the target: 43 × 12 s | 8.6 min ✓ ("8–9") |
| Worst dig, pocket of 85 | 85 × 12 s | 17 min ✓ |
| Same at 30 s per move | 43 × 30 s; 85 × 30 s | 21.5 min; 42.5 min |
| Storage pockets, 3 × 2 | 6 blocks × 6 − 5 reserved | 31 ✓ |
| Capacity, 3 × 2 | 31 × 100; × 0.85 | 3,100; 2,635 ✓ ("about 2,600") |
| Capacity, 3 × 3 | (54 − 5) × 100; × 0.85 | 4,900; 4,165 ✓ — meets the 4,000 target only at 85 % fill of every pocket |
| Block width | 3 × 64.5 = 193.5; (216 − 193.5) ÷ 4 walls | 5.6 mm per wall |
| Block depth | 2 × 89.5 = 179; (194 − 179) ÷ 3 walls | 5.0 mm per wall |
| Block height | 90 − 35 pocket − 45 headroom | 10 mm for floor and roof seat |
| Camera field, Wide at its 50 mm minimum | 2 × 50 × tan 51° by 2 × 50 × tan 33.5° | 123 × 66 mm: an 88.9 × 63.5 card fits with 1.3 mm to spare on the short side |
| Camera field, Wide at 60 mm | same at 60 mm | 148 × 79 mm; about 31 px per mm on the card |
| Camera field, standard at its 100 mm minimum | 2 × 100 × tan 33° by 2 × 100 × tan 20.5° | 130 × 75 mm; about 35 px per mm |
| Cup holding force | 10 mm cup = 78.5 mm²; at 30 kPa below ambient `[assumed]` | 2.4 N against a card weight of 0.018 N: about 130 × margin |

What the camera rows mean: the lens must sit at least 60 mm below the carried card (Wide) or 100 mm (standard).
That distance is part of the carriage envelope in ICD-01, and it is the real content of the risk "camera cannot
focus at carriage distance". The lens data are verified; the distances are computed from them.

## 4. Inconsistencies between the documents

| Item | Detail | Action |
| --- | --- | --- |
| Motor count | Spec option table says "4 motors, 1 pump"; its electronics table and ARCHITECTURE.md say 3 steppers | 3 is the baseline. `mech` confirms in T-0011. |
| Spec version | The spec's title says v0.1; its body and ARCHITECTURE.md say v0.3 | Cosmetic. The spec is Tyler's document; not edited by this run. |
| Build stage 3 | Spec: one-block proof of concept. ARCHITECTURE.md and G0: the 3 × 2 wall | Already resolved at G0 in favour of the wall. The spec's cost figure (C-41) predates that. |
| Double-pick mitigations | Spec risk table lists "fanning nubs, peel motion"; its mechanical section and ARCHITECTURE.md list a separator lip | `mech` picks one in T-0010. |
| Pi RAM | Spec: 4 GB or more. REQUIREMENTS R9: "a Raspberry Pi 4" | See open item O-11. |

## 5. Open items by owning lane

Each is a claim this audit could not verify. The lane closes it in the task named, or it becomes a bench request.

| ID | Lane | Open item | Claims | Where it closes |
| --- | --- | --- | --- | --- |
| O-01 | `mech` | True card size and loose stack height of 100 real cards, including foils | C-02, C-04, C-07 | Bench measurement (proposed below); until then design pockets for 63.5 × 88.9 mm |
| O-02 | `mech` | Separator lip has no outside evidence; fanning nubs are the alternative | C-12 | T-0010, then B-002 |
| O-03 | `mech` | Lift load, gearbox back-driving, rack accuracy across joints, 0.3 mm height discrimination | C-33, C-35, C-48 | T-0011, then B-002 |
| O-04 | `mech` | Cup size and seal on curled and foil cards; pulling a second card through the first | C-34 | T-0010, then B-002 |
| O-05 | `mech` + `vision` | Lens-to-card distance of at least 60 mm (Wide) must be reserved on the carriage | C-21, C-22 | T-0016 and ICD-01 |
| O-06 | `cad` | PETG near motors and for the camera mount: source not read | C-20 | T-0012 or the first `cad` design task |
| O-07 | `elec` | Board choice: driver count, endstop inputs, output current for pump and valve; power budget | C-25, C-26, C-32 | T-0014 |
| O-08 | `elec` | Camera cable from a moving carriage (longer than the 200 mm supplied) | C-23 | T-0014 with T-0016 |
| O-09 | `fw` | Klipper on the chosen board; Klipper driving a non-printer; Moonraker API | C-27, C-28, C-29 | T-0015, T-0040 |
| O-10 | `vision` | Recognition speed and accuracy on a Pi 4 with no cloud service; Scryfall image volume and usage rules | C-16, C-37, C-38 | T-0017, then B-001 |
| O-11 | `vision` + `elec` | RAM needed on the Pi; Default Cards is 420 MB of JSON, so it cannot be loaded naively | C-31, C-36 | T-0017 measures; question for Tyler in the finding |
| O-12 | `app` | Moxfield's real import columns; Scryfall field names for ICD-05 | C-37, C-39, C-40 | T-0018 |
| O-13 | `app` | Retrieval times at a realistic range of seconds per move, not 12 s alone | C-10 | T-0019 |
| O-14 | `bom` | Every price. None is verified | C-41 | T-0022 (bench parts BOM) |
| O-15 | `qa` | 500 cycles is too few to prove a catalog-safe double-pick rate | C-50 | T-0020 |
| O-16 | `sys` | Magic Sorter FAQ was unreachable; retry it once to settle C-09 and C-12 | C-09, C-12 | **Closed 2026-12-06**: T-0002 read both sources on 2026-12-01; T-0097 applied the corrections |

## 6. Sources that could not be opened

| Page | Result |
| --- | --- |
| https://www.magic-sorter.com/documentation/faq-troubleshooter | Server error. The spec cites it for 300 cards per hour (found elsewhere), 250 cards per position, the separator and foil detection. *[2026-12-06: opened for T-0002 on 2026-12-01; C-09 and C-12 corrected. Its "can't pick up cards" sub-page and the user-guide PDF did not load.]* |
| https://raspberrypi.com/products/raspberry-pi-4-model-b/specifications/ | Loaded empty. |
| https://asia.store.bambulab.com/collections/3d-printer/products/a1 | Client error; the Bambu spec sheet was used instead. |
| https://github.com/MagicSorter/magic-sorter-files | Not attempted in this run. *[2026-12-06: opened for T-0002 on 2026-12-01; C-20 corrected.]* |

## 7. Tag forms that do not meet the rule (added 2026-12-06 by T-0097)

`CLAUDE.md` asks for `[verified: <url>, <date>]`. A `[verified …]` that cites a file in this repo, an ADR, a finding
or "the brief above" instead of a page and a date is not that form, even when the figure was read on a page by
whoever wrote the cited file. `demo/build.py`'s `tag_problems` (T-0111) rejects these forms in
`demo/components.json`, where about 15 cited `bom.csv` or an ADR. The same forms occur elsewhere and are not yet
checked by CI:

| Where | Form | What to write |
| --- | --- | --- |
| `docs/ARCHITECTURE.md` (screen outline) | `[verified, ADR-0025]` | **Corrected by T-0097**: the brief's URL and date |
| ADR-0025, candidate table | `[verified: brief above, 2026-12-05]`, `[verified: product page above, …]` | **Corrected by T-0097**: the page's URL in each cell |
| ADR-0016 (`[verified, ADR-0003]`, `[verified, ADR-0005]`, `[verified, ADR-0016 B4]`), ICD-02 (`[verified, ADR-0005]`), ADR-0027 | an ADR in place of a page | the page the cited ADR read, with its date; owners `mech` and `elec` |
| `lanes/bom/RECORD.md` | `[verified: bom.csv, 2026-12-04]` | the row's URL and `date_verified` from `release/bom/bom.csv` |

A repo-wide check (run `tag_problems`' two patterns over `docs/`, `release/` and `lanes/*/RECORD.md`) is proposed in
finding `lanes/sys/findings/T-0097.md`, not made: today it would fail on the rows above.
