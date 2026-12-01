# Risk register

Task T-0002 · Run R-20261201-2111-worker · Owner of this file: `sys` · State of `main` at 027980d, 2026-12-01.

This replaces the eight-row "Top risks" table in `docs/ARCHITECTURE.md` as the working list. Each risk has **one
owner lane** (the lane that must make it go away) and **one retiring activity** (the single bench test or task
whose result lets the risk be closed). Where no such activity exists, the row says **NONE** and the risk is
listed again in section 2.

Nothing has been built, so no risk is retired yet. Simulation retires software risks only; it is not evidence for
suction, friction, card curl or print tolerances (`CLAUDE.md`).

## How to read it

| Column | Meaning |
| --- | --- |
| ID | `RK-nn`. Not `R-nn`: that prefix is taken by requirements (`R1`…) and run ids. |
| Size | Judgement of this run, `[assumed]`: **High** = could send the concept back to ADR-0001 or corrupt the catalog silently; **Med** = costs a redesign of one subsystem; **Low** = costs a part swap or a setting. |
| Retired by | Exactly one bench request (`B-nnn`) or task (`T-nnnn`). "First look" is an earlier, weaker source of evidence, not the retirement. |
| State | `open` (activity exists, not run) · `open, pending #n` (the activity is in a pull request not yet merged) · `gap` (no activity, or the activity does not cover the whole risk). |

To close a risk: the owning lane's finding cites the result, and the synthesizer changes State to `retired` with the
tag (`[measured: B-nnn]` or the task id). A failed test does not close a risk; it produces a redesign task.

## 1. Register

### Picking and placing (contact physics: bench only)

| ID | Risk | Size | Owner | Retired by | First look | State |
| --- | --- | --- | --- | --- | --- | --- |
| RK-01 | **An undetected double pick corrupts the catalog.** Two cards lift as one and neither the vacuum sensor nor the stack-height check notices. | High | `mech` | **B-002** (stage 2: "double picks not flagged", pass = 0 in 500 `[assumed]` threshold) | B-002 stage 1 (hand rig, 100 picks) | open |
| RK-02 | **Picks fail too often**: missed, dropped in transit, not released, or the seal breaks on curled cards. A first deck pull is about 1,930 moves `[assumed: simulated, lanes/app/findings/T-0019.md]`, so 1 failure in 500 means about 4 stops per deck `[derived: 1,930 ÷ 500 = 3.9]`. | High | `mech` | **B-002** (500-cycle run plus the curled-card run) | — | open |
| RK-03 | **Foil cards behave differently**: seal, release, thickness and glare. B-002 asks for non-foil cards only, and foil thickness was not found `[assumed]` (`docs/evidence-audit.md` C-03). Foils are not catalogued (R5) but will pass through the machine. | Med | `mech` | **NONE**. B-004 (pending #26) measures foil thickness; B-001 photographs 10 foils; no test picks one. | B-004, B-001 | **gap** |
| RK-04 | **The stack-height check cannot tell one card from two.** It needs touch repeatability well under one card, 0.305 mm `[verified: https://mtg.wiki/page/Card, 2026-12-01]`; the provisional pass is a spread of at most 0.20 mm over 50 touches `[assumed]`. A loose or curled stack may not give that. | High | `mech` | **B-002** (step 11, touch test) | — | open |
| RK-05 | **A placed card misses the pocket.** Only a mouth lead-in buys tolerance; the budget is ±0.75 mm per visit for a 2.5 mm lead-in `[assumed: derived in ADR-0003]`. Printed pocket positions are off by about 0.4 %, about 2.7 mm across a 648 mm wall `[verified: https://forum.bambulab.com/t/dimensional-accuracy/52969, 2026-12-01 — user reports]`, so positions must be calibrated on the machine. | High | `mech` | **B-002** (steps 21–22: release spread and what the lead-in swallows; added by T-0054, pending #28) | T-0057 (does the lead-in fit the pitch) | open, pending #28. **Part gap**: B-002 is one pocket. Drive error and calibration across block joints cannot be measured before the MVP wall exists (F4). |
| RK-06 | **The lift sinks or drops when unpowered.** Klipper cuts motor power on any fault and after 600 s idle `[verified: https://www.klipper3d.org/Config_Reference.html, 2026-12-01]`; an 8 mm-lead screw can back-drive `[verified: https://pbclinear.com/blogs/blog/proper-lead-screw-selection-prevents-load-drift, 2026-12-01]`. | Med | `mech` | **B-002** (steps 19–20: sink with motors off, pass ≤ 0.5 mm at 0.8 kg `[assumed]`; added by T-0054, pending #28) | — | open, pending #28. Fallback is a parts swap (2 mm-lead screw). |
| RK-07 | **Handling marks or bends cards.** Peel posts bow every card on every move, and a card near the top of a pocket is moved many times over the machine's life. | Med | `mech` | **B-002** (card condition after test: none visible) | — | open. **Part gap**: B-002 handles each card a few dozen times; lifetime wear is not tested. |
| RK-08 | **The vacuum pump is not up to it, or sticks.** The chosen pump's vacuum, flow and current are unpublished `[assumed]` (ADR-0002); the one comparable machine reports its pump seal sticking after standing idle `[verified: https://www.magic-sorter.com/documentation/setup-the-machine, 2026-12-01]`. | Low | `mech` | **B-002** (steps 3–4 and pull-down time ≤ 1.0 s `[assumed]`) | — | open. **Part gap**: nothing tests a restart after days idle. |
| RK-09 | **Cards are not the size the pockets assume.** Sources give 63 × 88 mm and 63.5 × 88.9 mm `[verified: https://mtg.wiki/page/Card and https://draftsim.com/mtg-card-size/, 2026-12-01]`; the loose height of 100 real cards is unmeasured `[assumed]` 30.5 mm. | Med | `mech` | **B-004** (measure real cards; written by T-0051, pending #26) | — | open, pending #26. No purchase needed; can run the day it merges. |
| RK-10 | **Printed parts do not fit each other or the cards** (pocket clearance, joints, rail clip) at the tolerances this printer holds. | Med | `cad` | **T-0013** (tolerance coupon and its bench request, called B-003 in T-0044) | — | open |
| RK-11 | **PLA parts near motors or holding the camera deform.** The one comparable machine prints motor-adjacent parts in PETG or ASA and camera parts in PETG for this reason `[verified: https://github.com/MagicSorter/magic-sorter-files, 2026-12-01]`. | Low | `cad` | **NONE**. No task chooses material per part. | — | **gap** |

### Speed

| ID | Risk | Size | Owner | Retired by | First look | State |
| --- | --- | --- | --- | --- | --- | --- |
| RK-12 | **A move takes longer than the 12 s planning figure**, so filing and single-card retrieval are too slow. 12 s is a vendor's best case `[verified: https://www.magic-sorter.com/the-machine, 2026-12-01]`; plan across 12–30 s `[assumed]`. Filing 100 cards is then 20–50 min `[derived: 100 × 12 s to 100 × 30 s]`, and Tyler has said intake speed is the priority. | High | `mech` | **B-002** (full cycle time, typical and worst) | T-0019 (done: simulated) | open. **Part gap**: there is no pass number. B-002 lists cycle time as "record only", and "fairly quickly" is undefined until Tyler answers Q-008. T-0020 should set it. |
| RK-13 | **The first pull of a whole deck takes hours.** About 6.4 h for 100 cards at 12 s per move, 3.2 h at 6 s `[assumed: simulated, T-0019]`; no pocket depth or placement policy studied gets under 2 h. R3 (retrieve a pasted decklist) is met only overnight, and Tyler has not accepted that (Q-008). This is a property of the concept (ADR-0001 option C), not of tuning. | High | `app` | **NONE**. Q-008 is a decision, not a test. Neither software lever (choosing the easiest copy of each card) nor the mechanical fallback (option D, a feeder per pocket) has a task. | T-0019 (done) | **gap**. See section 3. |

### Recognition

| ID | Risk | Size | Owner | Retired by | First look | State |
| --- | --- | --- | --- | --- | --- | --- |
| RK-14 | **The wrong printing is named with confidence.** Hash plus OCR of the collector line is unproven for exact printings `[assumed]` (audit C-38). | High | `vision` | **B-001** (part B: ≥ 95 of 100 right, 0 confident-and-wrong `[assumed]` thresholds) | T-0017 (offline prototype) | open |
| RK-15 | **Recognition is too slow or too big for the Pi 4.** No outside example of on-Pi recognition was verified (audit C-16); the Scryfall Default Cards file is 420 MB `[verified: https://www.scryfall.com/docs/api/bulk-data, 2026-12-01]`; the Pi's RAM is unknown (Q-001). | Med | `vision` | **B-001** (B5: ≤ 3 s per card on the Pi `[assumed]`) | T-0017 | open. **Part gap**: B-001 has no memory measurement; T-0017 should report it. |
| RK-16 | **Pictures are not good enough**: soft focus at 110 mm, glare on glossy or curled cards, uneven light. | Med | `vision` | **B-001** (part A: A1–A7) | — | open |
| RK-17 | **Reference images cannot be obtained or used as planned.** Scryfall image volume, rate limits and usage rules are unchecked `[assumed]` (audit C-37). | Low | `vision` | **T-0017** | — | open |

### Electronics and layout

| ID | Risk | Size | Owner | Retired by | First look | State |
| --- | --- | --- | --- | --- | --- | --- |
| RK-18 | **The camera has nowhere to sit.** It needs about 125 mm under the held card against 56.5 mm of pocket headroom, and its cable is 150–200 mm against about 0.6 m of carriage travel (ADR-0006, all `[assumed]` geometry). | Med | `elec` | **T-0053** (proposes a fixed photo station in the plinth, ADR-0013; pending #27) | — | open, pending #27. It is a headline decision, so it also needs Tyler's approval in the lane record. |
| RK-19 | **The board cannot switch the pump, valve and lights, or the supply is short.** Output and driver current limits are unread `[assumed]`; the budget is 55 W on a 90 W adapter `[assumed: ADR-0005 allowances]`. | Med | `elec` | **T-0052** (limits from the maker's documents; re-run budget) | B-002 step 3 measures pump and valve current | open (T-0052 waits on T-0050, pending #25) |
| RK-20 | **Two supplies misbehave together.** The Pi and the board power up separately; whether the Pi back-powers the board's logic over USB is `[assumed]` harmless (ADR-0005). | Low | `elec` | **NONE**. ADR-0005 says "check on the bench"; no bench request has the step. | — | **gap** |

### Software and data

| ID | Risk | Size | Owner | Retired by | First look | State |
| --- | --- | --- | --- | --- | --- | --- |
| RK-21 | **A detected double pick, or a fault in mid-move, leaves the catalog wrong.** Stack height finds a double one visit late; a Klipper fault loses position and drops the held card (finding T-0015, gaps 4–5). The catalog needs a "suspect pocket" state and a recovery routine. | High | `app` | **T-0045** (end-to-end suite: "recover from an injected double pick"; catalog equals the twin or the mismatch is reported) | T-0050 adds the suspect state to ICD-05 (pending #25); T-0041 builds the fault injection | open. **Part gap**: T-0045 tests recovery, but no task designs the service's pick-and-place state machine and crash recovery (proposed in findings T-0015 and T-0018, not created). T-0045 covers an injected double pick, not a mid-move fault. |
| RK-22 | **The picker hits the wall.** Klipper checks a box of travel limits, not the wall; an extended reach moved sideways crashes (finding T-0015, gap 3). | Med | `fw` | **T-0044** (clearance sweep of the whole wall in CAD, F3) | T-0040 (Klipper in simulation, running, #18) | open. T-0044 proves the geometry; that every move retracts first is a rule for ICD-03 (T-0023). |
| RK-23 | **The export does not import into Moxfield.** No official column list exists and third parties disagree `[assumed]` (audit C-39). | Low | `app` | **NONE**. Waits on Q-006 (a real export file from Tyler); the exporter task is proposed, not created. | — | **gap** (cheap to close once Q-006 is answered) |

### Scope, proof and supply

| ID | Risk | Size | Owner | Retired by | First look | State |
| --- | --- | --- | --- | --- | --- | --- |
| RK-24 | **The bench tests are too small to prove what they claim.** Zero failures in 500 cycles only shows a rate below about 0.6 % `[derived: 3 ÷ 500, the "rule of three"]`, while one deck pull is about 1,930 moves and an intake of 4,000 cards is 4,000 picks. Provisional thresholds in B-001 and B-002 are all `[assumed]`. | High | `qa` | **T-0020** (thresholds tied to catalog integrity and user time) | — | open |
| RK-25 | **Capacity falls short of the 4,000-card target (R6).** The MVP holds about 2,600 `[assumed]`; the 3 × 3 wall reaches 4,165 only at 85 % fill of every pocket `[derived: 49 × 100 × 0.85]`. Three open changes each take pockets away: the photo station (two positions, ADR-0013, pending #27), return pockets for decks (two, T-0019), and a wider pitch if the lead-in does not fit (T-0057). | Med | `sys` | **NONE**. No document keeps a pocket and capacity budget. | — | **gap** |
| RK-26 | **Bench parts cannot be bought as listed.** Suppliers are split between US and UK and Tyler's country is unknown (Q-002); the 24 V adapter is discontinued-but-stocked; the pump set has about 2 weeks' lead time `[verified: https://www.opulo.io/products/vacuum-pump-and-valve-set, 2026-12-01]`; one splitter is unsourced; several axis parts have no verified price. | Med | `bom` | **T-0022** (bench BOM and order proposal) | — | open |
| RK-27 | **A first-time builder cannot build it from the guide (R11).** | Med | `docs` | **G4 build** (Tyler builds the MVP from the draft guide and logs every stumble; `meta/PHASES.md`, F4) | T-0021 (guide format) | open. Late by design; the F5 cold-read review is the second check. |

### Risks from the architecture table, and where they went

| Architecture row | Now |
| --- | --- |
| Double picks or missed picks corrupt the catalog | RK-01, RK-02, RK-04, RK-21 |
| Curled cards break the cup seal | RK-02; foil split out as RK-03 |
| Retrieval too slow | RK-12 (per move), RK-13 (deck pulls) |
| Printed racks too imprecise | RK-05. ADR-0003 proposes a belt on a bought rail, so the rack itself is a fallback; the risk that remains is placing accuracy. |
| Misidentified printings | RK-14 |
| Lift drops when unpowered | RK-06 |
| Camera cannot focus at carriage distance | RK-16 (picture quality), RK-18 (where it sits) |
| Recognition too slow or inaccurate on the Pi alone | RK-15 |

## 2. Flagged: risks with no retiring activity

Six risks have none (**gap**); six more have an activity that covers only part of the risk. Proposals are in
the finding (`lanes/sys/findings/T-0002.md`); none is a task until the synthesizer makes it one.

| ID | What is missing | Smallest thing that would retire it |
| --- | --- | --- |
| **RK-13** | Any activity at all for deck-pull time | See section 3 |
| RK-03 | A pick test with foil cards | Add 20 foils to B-002's card list and a 100-cycle foil run (same shape as the curled-card run) |
| RK-11 | A material choice per printed part | A line in the `cad` record and the print plan: which parts are PETG. No bench work |
| RK-20 | The two-supply power-up check | One step in B-002 stage 2: power the Pi first, then the board, and the reverse; record what Klipper reports |
| RK-23 | The Moxfield format | Tyler's answer to Q-006, then the exporter task |
| RK-25 | A capacity budget | A table in ICD-01 (T-0023) or the mech record (T-0031): pockets per block, reserved pockets, cards at 85 % fill, for 3 × 2 and 3 × 3 |
| RK-21 (part) | Design of fault recovery in the service | The `app` task already proposed twice (state machine and crash recovery), after ICD-03 is drafted; and a mid-move-fault scenario in T-0045 |
| RK-05 (part) | Accuracy across the whole wall | Cannot be benched before F4. Keep it visible at G3: passing B-002 does not retire it |
| RK-07 (part) | Lifetime wear on a card | Extend B-002's last step: move the same 10 cards 200 times each and compare with untouched ones |
| RK-08 (part) | Pump restart after standing idle | One line in B-002: leave the rig off for a week, then record the first pull-down time |
| RK-12 (part) | A pass number for seconds per move | T-0020, once Q-008 says what "fairly quickly" means |
| RK-15 (part) | Memory use on the Pi | T-0017 reports it; add a row to B-001 |

## 3. RK-13: does option D need a paper study before G1?

**Yes, a small one, and before Tyler answers Q-008 rather than after.** Reasoning:

- G1 approves two things that assume suction picking from the top of a stack: the lane records and the bench
  parts order. B-002 can pass every threshold and the machine still take about 6 h for a new deck
  `[assumed: simulated]`, because the time comes from the number of moves (about 1,930), not from pick quality.
- Tyler's answer to Q-008 part 2 is yes or no to "overnight is acceptable". If no, the project needs to already
  know what the alternative costs, or G1 slips by a round trip.
- The study is paper only, one session, and has two halves that should be kept apart:
  1. **Software first** (`app`): how far does choosing the easiest copy of each card cut a first pull, using a
     realistic collection and real decklists? T-0019 assumed every card unique, which it calls pessimistic. If
     this alone brings a typical deck to about an hour, the mechanism stays.
  2. **Mechanism** (`mech`): what would option D, or a hybrid, cost in parts, motors and driver channels, and
     what first-pull time would it give? ADR-0005 notes the control board has one spare driver: enough for one
     feeder, not one per pocket. Prior art exists for bottom-feeding rollers
     `[verified: https://hackaday.com/2025/03/26/3d-printed-scanner-automates-deck-management-for-trading-card-gamers, 2026-12-01]`.
- It should not hold up B-002: the pick rig answers RK-01 and RK-02, which matter under option C and under any
  hybrid that still uses the picker for intake.

The ready queue is already over the protocol's guideline, so these two are proposed as replacements for lower
priority work, not additions; the synthesizer decides.

## 4. Evidence closed in this run

The audit (`docs/evidence-audit.md`, O-16) asked this task to retry two sources that could not be opened. Both
opened on 2026-12-01. `docs/evidence-audit.md` is not edited here (outside this task's outputs); the finding
proposes the edits.

| Claim | Was | Now | What it changes |
| --- | --- | --- | --- |
| C-09: Magic Sorter holds about 250 cards per position | `[assumed]`, not found | `[verified: https://www.magic-sorter.com/documentation/faq-troubleshooter, 2026-12-01]`: each position holds up to 250 cards, 190 for thicker cards; total up to 3,000 | A shipping vacuum sorter picks from stacks deeper than our 100. Supports RK-02 and RK-04 being winnable; it is a vendor claim, not a measured failure rate. |
| C-12: Magic Sorter bends each card to shed a second card | `[assumed]`, not found | Partly `[verified: same page, 2026-12-01]`: the FAQ says bending the card is required so that any other card detaches from beneath it, and that it does not damage cards. The STL repository lists a part named "SEPARATOR DYNAMIC" `[verified: https://github.com/MagicSorter/magic-sorter-files, 2026-12-01]`. How the bend is made (against what, by how much) is still `[assumed]`. | Bending to separate has a shipping precedent, which supports ADR-0002's peel posts (D1) and lowers RK-01 a little; it also speaks to RK-07 (the vendor claims no damage). Our geometry is still unproven until B-002. |
| C-20: Magic Sorter prints some parts in PETG because PLA deforms | `[assumed]`, not opened | `[verified: https://github.com/MagicSorter/magic-sorter-files, 2026-12-01]`: all parts PLA except motor-adjacent parts (PETG or ASA, heat) and camera parts (PETG, sag over time) | RK-11 is real and has no owner activity. |
| Foil | — | The same FAQ mentions foil only as something its software detects imperfectly; it says nothing about picking foils | RK-03 stays open with no outside evidence either way. |

Method limit: pages were read by a fetch agent and quoted back; I did not see the raw pages. A sub-page of the
FAQ ("can't pick up cards") returned a client error and the user-guide PDF did not load; neither was retried.

## 5. Keeping this current

- A finding that raises, changes or retires a risk says so under "Impacts on other lanes → `sys`"; the
  synthesizer edits this file when it merges.
- `docs/ARCHITECTURE.md` still carries its own "Top risks" table. It should shrink to a pointer to this file;
  that is a change to the architecture document and is proposed in the finding, not made here.
- Four rows depend on pull requests open at the time of writing (#25 T-0050, #26 T-0051, #27 T-0053, #28 T-0054).
  If one is sent back for rework, its row here becomes a gap until the rework merges.
