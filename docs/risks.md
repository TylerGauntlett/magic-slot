# Risk register

Task T-0002 · Run R-20261201-2111-worker · Owner of this file: `sys` · State of `main` at 027980d, 2026-12-01.

**Updated 2026-12-04 by T-0066** (run R-20261204-1519-worker-sys, `main` at 7d24aac) from the findings merged since:
RK-14 confirmed by measurement, RK-17 retired, RK-01 and RK-21 carry the repair-on-the-spot rule, RK-12 and RK-24
carry the pass marks of `lanes/qa/thresholds.md`, RK-13 carries Tyler's answer, RK-25 and RK-26 are re-stated, and
**RK-28 is new**. Rows that waited on pull requests #25 to #28 no longer do: all four merged. Text added in this
update is marked "*[2026-12-04: …]*"; the rest is as written on 2026-12-01 and still names the machine as it was
then (open blocks, 56.5 mm headroom, a plinth), which `docs/ARCHITECTURE.md` section 8 translates.

**Updated 2026-12-06 by T-0097** (run R-20261206-1003-worker, `main` at b22f0f6): **five new rows, RK-29 to RK-33**
(the lift waking with the cup down in a closed bin; the bases' contents not fitting in 70 mm; the no-soldering
promise; the Pi's memory with a browser open; the Pi's place set by two short cables). RK-14 carries the CI results
of T-0073 and T-0074, RK-13 the deck-pull figure of T-0062, RK-15 the full index's memory, RK-22 the collision sweep
that replaced the dropped T-0044, RK-25 the column table of ADR-0027 and RK-28 the covers of ADR-0018. Text added
in this update is marked "*[2026-12-06: …]*". The register now has 33 rows.

This replaces the eight-row "Top risks" table in `docs/ARCHITECTURE.md` as the working list. Each risk has **one
owner lane** (the lane that must make it go away) and **one retiring activity** (the single bench test or task
whose result lets the risk be closed). Where no such activity exists, the row says **NONE** and the risk is
listed again in section 2.

Nothing has been built, so no risk is retired by a bench test yet; one (RK-17) is retired by a task. Simulation retires software risks only; it is not evidence for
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
| RK-01 | **An undetected double pick corrupts the catalog.** Two cards lift as one and neither the vacuum sensor nor the stack-height check notices. *[2026-12-04: the pass mark is TH-P1, 0 unflagged in the 500-cycle run and in the 300 condition cycles; 0 in 800 only shows a rate below 0.37 % `[derived in lanes/qa/thresholds.md]`, so the budget of 1 silent error in 10,000 moves `[assumed, C-44]` is checked on the MVP (TH-S3). A double that **is** noticed is RK-21.]* | High | `mech` | **B-002** (stage 2: "double picks not flagged", pass = 0 in 500 `[assumed]` threshold) | B-002 stage 1 (hand rig, 100 picks) | open |
| RK-02 | **Picks fail too often**: missed, dropped in transit, not released, or the seal breaks on curled cards. A first deck pull is about 1,930 moves `[assumed: simulated, lanes/app/findings/T-0019.md]`, so 1 failure in 500 means about 4 stops per deck `[derived: 1,930 ÷ 500 = 3.9]`. | High | `mech` | **B-002** (500-cycle run plus the curled-card run) | — | open |
| RK-03 | **Foil cards behave differently**: seal, release, thickness and glare. B-002 asks for non-foil cards only, and foil thickness was not found `[assumed]` (`docs/evidence-audit.md` C-03). Foils are not catalogued (R5) but will pass through the machine. | Med | `mech` | **NONE**. B-004 measures foil thickness; B-001 photographs 10 foils; no test picks one. | B-004, B-001 | **gap** |
| RK-04 | **The stack-height check cannot tell one card from two.** It needs touch repeatability well under one card, 0.305 mm `[verified: https://mtg.wiki/page/Card, 2026-12-01]`; the provisional pass is a spread of at most 0.20 mm over 50 touches `[assumed]`. A loose or curled stack may not give that. *[2026-12-04: the pass mark is now a standard deviation of 0.030 mm or better over 50 touches (TH-H2) `[assumed]`, tighter than the 0.20 mm range.]* | High | `mech` | **B-002** (step 11, touch test) | — | open |
| RK-05 | **A placed card misses the pocket.** Only a mouth lead-in buys tolerance; the budget is ±0.75 mm per visit for a 2.5 mm lead-in `[assumed: derived in ADR-0003]`. Printed pocket positions are off by about 0.4 %, about 2.7 mm across a 648 mm wall `[verified: https://forum.bambulab.com/t/dimensional-accuracy/52969, 2026-12-01 — user reports]`, so positions must be calibrated on the machine. | High | `mech` | **B-002** (steps 21–22: release spread and what the lead-in swallows; added by T-0054) | T-0057 (done: a 2.5 mm lead-in fits the pitch at 0.7 mm clearance) | open. **Part gap**: B-002 is one pocket. Drive error and calibration across block joints cannot be measured before the MVP wall exists (F4). |
| RK-06 | **The lift sinks or drops when unpowered.** Klipper cuts motor power on any fault and after 600 s idle `[verified: https://www.klipper3d.org/Config_Reference.html, 2026-12-01]`; an 8 mm-lead screw can back-drive `[verified: https://pbclinear.com/blogs/blog/proper-lead-screw-selection-prevents-load-drift, 2026-12-01]`. | Med | `mech` | **B-002** (steps 19–20: sink with motors off, pass ≤ 0.5 mm at 0.8 kg `[assumed]`; added by T-0054) | — | open. Fallback is a parts swap (2 mm-lead screw). *[2026-12-04: with no stop button (C-46) the machine is stopped by pulling the 24 V plug, so the unpowered hold is the safety case.]* |
| RK-07 | **Handling marks or bends cards.** Peel posts bow every card on every move, and a card near the top of a pocket is moved many times over the machine's life. | Med | `mech` | **B-002** (card condition after test: none visible) | — | open. **Part gap**: B-002 handles each card a few dozen times; lifetime wear is not tested. |
| RK-08 | **The vacuum pump is not up to it, or sticks.** The chosen pump's vacuum, flow and current are unpublished `[assumed]` (ADR-0002); the one comparable machine reports its pump seal sticking after standing idle `[verified: https://www.magic-sorter.com/documentation/setup-the-machine, 2026-12-01]`. | Low | `mech` | **B-002** (steps 3–4 and pull-down time ≤ 1.0 s `[assumed]`) | — | open. **Part gap**: nothing tests a restart after days idle. |
| RK-09 | **Cards are not the size the pockets assume.** Sources give 63 × 88 mm and 63.5 × 88.9 mm `[verified: https://mtg.wiki/page/Card and https://draftsim.com/mtg-card-size/, 2026-12-01]`; the loose height of 100 real cards is unmeasured `[assumed]` 30.5 mm. | Med | `mech` | **B-004** (measure real cards; written by T-0051) | — | open. No purchase needed; Tyler can run it now. |
| RK-10 | **Printed parts do not fit each other or the cards** (pocket clearance, joints, rail clip) at the tolerances this printer holds. | Med | `cad` | **T-0013** (tolerance coupon and its bench request, called B-003 in T-0044) | — | open |
| RK-11 | **PLA parts near motors or holding the camera deform.** The one comparable machine prints motor-adjacent parts in PETG or ASA and camera parts in PETG for this reason `[verified: https://github.com/MagicSorter/magic-sorter-files, 2026-12-01]`. | Low | `cad` | **NONE**. No task chooses material per part. *[2026-12-04: `lanes/cad/RECORD.md` sets the rule (PLA; PETG near motors and the camera, C-09) but says the list of parts is not yet made.]* | — | **gap** |
| RK-28 | **A card ends up where no hand can reach it.** *[Added 2026-12-04.]* The machine is closed and "the user never reaches inside" (ADR-0015, requirement 5), but two states of the service stop and wait for a person: a card lodged in a pocket mouth (`JAMMED`) and a card dropped in the corridor or the tower (`LOOSE`) (finding `lanes/app/findings/T-0059.md`). No drawing gives access to either: the lid is unbroken, the corridor is 47 mm clear behind a back panel, and the base is under the bins. A dropped card can also foul the mast or the cart. At the stop budget of 1 in 2,000 moves `[assumed, C-43]` a first deck pull of about 1,930 moves meets about one stop of some kind; what share are jams or drops is unknown. *[2026-12-06: **answered on paper by ADR-0018** (T-0070, Tyler's O-1): the five top plates and three back covers lift off by hand on magnets, with the machine powered; one loop of magnet-operated switches stops every move while a cover is off; reach from the back face is 54, 151 and 196 mm through a 59.2 mm slot `[derived]` (`lanes/mech/cover_check.py`). The "unbroken lid" no longer holds (ADR-0018 narrows ADR-0015). The cover sensor's part is not chosen (T-0178).]* | Med | `mech` | **T-0070** (decide how a jammed pocket and a dropped card are reached; ADR-0018) | — | open, **design done** *[2026-12-06]*. ADR-0018 says T-0070 retires it; the register keeps it open until a hand or a tool really gets a card out, first tried on the MVP (F4) |
| RK-29 | **The lift wakes with the cup down in a closed bin.** *[Added 2026-12-06; proposed by T-0066.]* After a fault or a power cut the head may be inside a pocket or under a bin above, where nobody can see it. Homing the lift the wrong way drives the cup or the beam into a card or a wall. ADR-0020 (T-0072) homes the lift upward onto one switch on the beam, lift zero at the top, tripping 1.0 mm above travel height `[assumed]`; the sequence ran in real Klipper `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47370584653/job/145172076331, 2026-12-04]` (`docs/interfaces/README.md`, conflict 6, closed). Not shown: that the switch trips before the beam meets the bin above at the real clearance (1.9 mm `[derived from assumed]`, ADR-0016), or where the stop it meets in the tower sits (ADR-0020 decision 3, `mech`/`cad`). | Med | `fw` | **G4 build** (home from a cup-down start in every level of the MVP) | ADR-0020 in Klipper CI | open. Late by design: B-002 has one pocket and no bin above |
| RK-30 | **The bases' contents do not fit in 70 mm.** *[Added 2026-12-06; proposed by T-0066.]* Pump, valve, board, Pi, sensor, regulator, the jack and the rack all go in the starter's bases (ADR-0027 section 5). T-0089 placed every part at the drawn 70 mm with a 12 mm reserve along every joint wall `[derived from assumed]` (`lanes/mech/base_layout.py`). Open: `base_layout.py` copies its constants and has no saddles, and the X home channel runs through the tower base's end stop (T-0186); nothing in the bases is drawn yet. | Med | `cad` | **T-0183** (draw what stands in the bases) | T-0089 (done: fits on paper) | open |
| RK-31 | **The no-soldering promise fails.** *[Added 2026-12-06; proposed by T-0066.]* Requirement R11 asks for a build a first-timer can do; the architecture promises no soldering. Three parts were doubtful (light strip, 5 V regulator, vacuum sensor). T-0087 found a no-solder route for all three (clip connectors; a Mean Well DDR-15G-5 on screw terminals; SparkFun's Qwiic MicroPressure instead of the Adafruit board with a header), **and a fourth doubt: the ten Omron D2F-01FL-D switches have solder lugs and the D2F family has no pre-wired version**, so the promise is narrowed to "solder only the switch wires" (finding `lanes/elec/findings/T-0087.md`). | Low | `elec` | **NONE**. No task looks for a pre-wired switch of the same size | T-0087 | **gap** |

### Speed

| ID | Risk | Size | Owner | Retired by | First look | State |
| --- | --- | --- | --- | --- | --- | --- |
| RK-12 | **A move takes longer than the 12 s planning figure**, so filing and single-card retrieval are too slow. 12 s is a vendor's best case `[verified: https://www.magic-sorter.com/the-machine, 2026-12-01]`; plan across 12–30 s `[assumed]`. Filing 100 cards is then 20–50 min `[derived: 100 × 12 s to 100 × 30 s]`, and Tyler has said intake speed is the priority. | High | `mech` | **B-002** (full cycle time, typical and worst) | T-0019 (done: simulated) | open. *[2026-12-04: the part gap is closed. Tyler answered Q-008 (100 cards in 30 min is fine) and T-0020 set pass marks, all `[assumed]` until measured: 18 s per filed card, 15 s per pocket-to-pocket move (TH-T3), and 8 s typical for the lift-rig cycle B-002 can measure (TH-T4). B-002 measures no sideways travel, so the move time is first known on the MVP.]* |
| RK-13 | **The first pull of a whole deck takes hours.** About 6.4 h for 100 cards at 12 s per move, 3.2 h at 6 s `[assumed: simulated, T-0019]`; no pocket depth or placement policy studied gets under 2 h. R3 (retrieve a pasted decklist) is met only overnight, and Tyler has not accepted that (Q-008). This is a property of the concept (ADR-0001 option C), not of tuning. | High | `app` | **T-0062** *[2026-12-04: was NONE]* (deck planner choosing the easiest copy of each card, on a realistic collection) | T-0019 (done) | open. *[2026-12-04: no longer a gap. Tyler accepted an overnight first pull for the MVP (Q-008, "slow is fine here"), taken as 10 hours (C-42); a feeder per pocket is not needed on speed grounds. What remains is whether the software lever shortens it. Section 3 is kept as history.]* *[2026-12-06: T-0062 answered the software half: choosing the easiest copy and relocating the cards in the way brings three real 100-card Commander decks out of a full MVP wall in **5.0 to 5.5 h** against 19 to 21 h without them, inside the 10 h window with half to spare; a repeat pull of a returned deck is 43 min `[derived from assumed]` (finding `lanes/app/findings/T-0062.md`). What is left is physical: the real time per move (B-002, then the MVP).]* |

### Recognition

| ID | Risk | Size | Owner | Retired by | First look | State |
| --- | --- | --- | --- | --- | --- | --- |
| RK-14 | **The wrong printing is named with confidence.** Hash plus OCR of the collector line is unproven for exact printings `[assumed]` (audit C-38). *[2026-12-04: **confirmed by measurement.** On 1,200 degraded copies of real card images under expected conditions, 110 (9.2 %) were reported confident with the wrong printing, and none with the wrong name (name right 99.8 %) `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47286504729, 2026-12-04]`. The cause is systematic: promo, prerelease-stamped and "The List" versions carry the same printed collector number and set code as the ordinary printing, so reading the collector line confirms the wrong one; 201 of the 211 such errors across all scenarios share the true card's collector number (finding `lanes/vision/findings/T-0058.md`). Until the rule is replaced the machine relies on the name only (C-14), and a card whose printing is unsure is filed and listed for review (C-45, T-0085). Test images were degraded scans, not camera photographs.]* *[2026-12-06: **mitigated in CI.** T-0073 replaced the printing rule: confident-and-wrong printings fell from 110 to **0 of 1,200** under expected conditions and to **0 of 2,800** across all five scenarios, at the cost of review rising from 34.3 % to 51.5 % `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695, 2026-12-04]`; against the full index of 102,848 faces (T-0074) still none of 1,200 is confident and wrong, with 53.0 % to review `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47404038115, 2026-12-04]`. 0 of 2,800 bounds the rate below roughly 0.1 % for cards like the sample, not beyond it. Still open: sets Scryfall renumbers that are not yet listed (`RENUMBERED_SETS` fails safe and T-0101 audits it in CI), and real camera photographs, which only B-001 takes.]* | High | `vision` | **B-001** (part B: ≥ 95 of 100 right, 0 confident-and-wrong `[assumed]` thresholds) | T-0017 (offline prototype); T-0058 (done: real images in CI); **T-0073** replaces the printing rule and must show 0 confident-and-wrong printings in CI before B-001 can pass *[2026-12-06: done, 0 of 2,800]* | open, **mitigated in CI** *[2026-12-06]*; B-001 retires it |
| RK-15 | **Recognition is too slow or too big for the Pi 4.** No outside example of on-Pi recognition was verified (audit C-16); the Scryfall Default Cards file is 420 MB `[verified: https://www.scryfall.com/docs/api/bulk-data, 2026-12-01]`; the Pi's RAM is unknown (Q-001). *[2026-12-04: recognition is designed for a 2 GB Pi 4 (C-01). T-0058 measured 94 ms per card and 102 MB peak on a CI runner, not a Pi, with a 3,478-image index `[verified: same run as RK-14]`; the full index is T-0074.]* *[2026-12-06: the full index is built (T-0074): 10.9 MB on disk, about 176 MB resident once loaded and 300 MB at peak while loading, one search 9.6 ms, on an x86 runner `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47606391664, 2026-12-06]`. Inside the 2 GB budget (C-01); the Pi's own figures stay `[assumed]`. Memory with the screen's browser open is RK-32.]* | Med | `vision` | **B-001** (B5: ≤ 3 s per card on the Pi `[assumed]`) | T-0017 | open. **Part gap**: B-001 has no memory measurement; T-0017 should report it. |
| RK-16 | **Pictures are not good enough**: soft focus at 110 mm, glare on glossy or curled cards, uneven light. | Med | `vision` | **B-001** (part A: A1–A7) | — | open |
| RK-17 | **Reference images cannot be obtained or used as planned.** Scryfall image volume, rate limits and usage rules are unchecked `[assumed]` (audit C-37). *[2026-12-04: **retired** by finding `lanes/vision/findings/T-0058.md`. The rules were read and followed: bulk data files are the required route for many images, and the image file origins have no rate limit `[verified: https://scryfall.com/docs/api/rate-limits, 2026-12-04]`; data should be cached at least 24 hours and images not cropped, distorted or re-coloured when shown `[verified: https://scryfall.com/docs/api, 2026-12-04]`. A CI run downloaded 6,956 images (984 MB) with no failure and no rate-limit reply `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47282890138, 2026-12-04]`. Not covered: the full 101,510-printing download and index, which is T-0074, and agent sessions still cannot reach Scryfall themselves (CI can).]* | Low | `vision` | **T-0017** (closed by T-0058) | — | **retired** `[T-0058]` |

### Electronics and layout

| ID | Risk | Size | Owner | Retired by | First look | State |
| --- | --- | --- | --- | --- | --- | --- |
| RK-18 | **The camera has nowhere to sit.** It needs about 125 mm under the held card against 56.5 mm of pocket headroom, and its cable is 150–200 mm against about 0.6 m of carriage travel (ADR-0006, all `[assumed]` geometry). | Med | `elec` | **T-0088** *[2026-12-04: was T-0053]* (decide the station's position) | T-0053 (done: a fixed photo station, ADR-0013) | open. *[2026-12-04: the camera no longer rides the picker, so the cable half of the risk is gone. But ADR-0013, ADR-0015 with the twin, and ADR-0016 each put the station somewhere different (`docs/interfaces/README.md`, conflict 4), and the 125 mm it needs must be found inside 100 mm bins and a 70 mm base.]* |
| RK-19 | **The board cannot switch the pump, valve and lights, or the supply is short.** Output and driver current limits are unread `[assumed]`; the budget is 55 W on a 90 W adapter `[assumed: ADR-0005 allowances]`. | Med | `elec` | **T-0052** (limits from the maker's documents; re-run budget) | B-002 step 3 measures pump and valve current | open (T-0052 is ready) |
| RK-20 | **Two supplies misbehave together.** The Pi and the board power up separately; whether the Pi back-powers the board's logic over USB is `[assumed]` harmless (ADR-0005). | Low | `elec` | **NONE**. ADR-0005 says "check on the bench"; no bench request has the step. | — | **gap** |
| RK-32 | **The Pi runs short of memory or time with the screen's browser open.** *[Added 2026-12-06; proposed by T-0125.]* ADR-0025 puts a full-screen browser on the same 2 GB Pi 4 (C-01) that runs the service, Klipper's host side and recognition. The loaded index alone is about 176 MB resident on x86 `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47606391664, 2026-12-06]`; a browser's share and identification time on a Pi with it open are unmeasured `[assumed]`. *[2026-12-31, T-0544: on CI's arm64 runner, not a Pi, the service with the index takes about 247 MB and the browser about 510 MB `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/52964166145, 2026-12-31]`; on the sum a 2 GB Pi keeps about 390 MB in the worst moment `[derived from partly assumed: finding T-0544]`.]* | Med | `vision` | **B-001** (part B, timed and with free memory read while the browser runs; finding T-0125 asks for it) | T-0074 (index memory on x86) | open. B-001 steps 15 and 16 measure it |
| RK-33 | **The Pi cannot sit where both its short cables reach.** *[Added 2026-12-06; proposed by T-0125.]* The camera's ribbon is 150 mm (ADR-0013) and the screen's flat cable reaches the tower front. T-0089 put the Pi on a shelf at (60, 98) in base 1 and found both reach in 9 of 9 cases (camera 150 mm; screen cable 457 mm) `[derived: lanes/elec/scripts/pi_reach.py, socket positions assumed]`. Nothing is drawn: the photo station (T-0061, T-0088), the screen frame (T-0144) and the Pi shelf (T-0183) are each in review or to do. | Low | `cad` | **T-0183** (draws the Pi shelf against the drawn station and screen) | T-0089 (done: reaches on paper) | open |

### Software and data

| ID | Risk | Size | Owner | Retired by | First look | State |
| --- | --- | --- | --- | --- | --- | --- |
| RK-21 | **A detected double pick, or a fault in mid-move, leaves the catalog wrong.** Stack height finds a double one visit late; a Klipper fault loses position and drops the held card (finding T-0015, gaps 4–5). The catalog needs a "suspect pocket" state and a recovery routine. | High | `app` | **T-0045** (end-to-end suite: "recover from an injected double pick"; catalog equals the twin or the mismatch is reported) | T-0050 added the suspect state to ICD-05; T-0041 built the fault injection; T-0059 and T-0075 (done) designed and specified the recovery | open. *[2026-12-04: the design half of the gap is closed. The mitigation is now **repair at the place**: a double on a transfer is corrected from two height readings (destination one card high, source one low, then one confirming touch); a double at intake is picked again, photographed and filed; re-verifying a pocket through the camera is the fallback, and a pocket the service cannot be sure of is marked suspect (finding `lanes/app/findings/T-0059.md`, `software/service/STATE_MACHINE.md`, C-30). Power loss with a card on the cup is covered by a journal row written before the grip (ICD-05 section 3.9). All of it is shown against the twin only (`software/service` tests), with invented fault rates, and it leans on RK-04: the repair works only if the head can tell one card from two. The end-to-end suite (T-0045) is not built.]* |
| RK-22 | **The picker hits the wall.** Klipper checks a box of travel limits, not the wall; an extended reach moved sideways crashes (finding T-0015, gap 3). | Med | `fw` | **T-0081** *[2026-12-06: was T-0044, dropped]* (collision sweep of every replayed move in CI) | T-0040 (Klipper in simulation, running, #18) | open. T-0044 proves the geometry; that every move retracts first is a rule for ICD-03 (T-0023). *[2026-12-04: under ADR-0016 nothing retracts: the head travels over the pockets on a fixed beam with 1.9 mm to spare under the bin above, and levels change only in the tower. ICD-03 section 4 states the rules (lift before reach before track). How the lift finds a safe height after waking with the cup down in a closed bin is undecided (conflict 6, T-0072). T-0081 will sweep the real geometry through every recorded move in CI.]* *[2026-12-06: T-0044 was dropped; **T-0081 replaced it** and is done. The collision sweep now runs 5,663 moves of the machine as drawn with no interference, reading the retriever's envelope (T-0135) `[derived]`. Waking with the cup down is RK-29.]* |
| RK-23 | **The export does not import into Moxfield.** No official column list exists and third parties disagree `[assumed]` (audit C-39). | Low | `app` | **NONE**. Waits on Q-006 (a real export file from Tyler); the exporter task is proposed, not created. | — | **gap**. *[2026-12-04: Q-006 was closed without a sample: the exporter will accept every known column variant (C-06). Still no exporter task.]* |

### Scope, proof and supply

| ID | Risk | Size | Owner | Retired by | First look | State |
| --- | --- | --- | --- | --- | --- | --- |
| RK-24 | **The bench tests are too small to prove what they claim.** Zero failures in 500 cycles only shows a rate below about 0.6 % `[derived: 3 ÷ 500, the "rule of three"]`, while one deck pull is about 1,930 moves and an intake of 4,000 cards is 4,000 picks. Provisional thresholds in B-001 and B-002 are all `[assumed]`. *[2026-12-04: T-0020 is done and answers this as far as paper can. `lanes/qa/thresholds.md` sets three budgets (silent catalog errors 1 in 10,000 moves, stops needing a person 1 in 2,000, self-recovery 20 % of move time, all `[assumed]`, C-43 and C-44) and says for each bench test what its sample size really shows. No bench test planned can prove the budgets; the evidence is the MVP's audited running, TH-S1 to TH-S5, proposed for Tyler's G4 check.]* | High | `qa` | **G4 audited running** *[2026-12-04: was T-0020]* (TH-S1 to TH-S5: three 100-card filing runs, a hand audit after 3,000 moves) | T-0020 (done: thresholds) | open. Late by design, like RK-27; passing B-002 does not retire it |
| RK-25 | **Capacity falls short of the 4,000-card target (R6).** The MVP holds about 2,600 `[assumed]`; the 3 × 3 wall reaches 4,165 only at 85 % fill of every pocket `[derived: 49 × 100 × 0.85]`. Three open changes each take pockets away: the photo station (two positions, ADR-0013, pending #27), return pockets for decks (two, T-0019), and a wider pitch if the lead-in does not fit (T-0057). *[2026-12-04: the photo station did take two positions and the lead-in did fit. With seven positions kept back (three trays, two scratch, two for the station; ICD-01 section 3) the MVP has 29 storage pockets, 2,900 cards full, and a 3 × 3 wall has 47: 4,700 full but **3,995 at 85 % fill** `[derived: 54 − 7; 47 × 100 × 0.85]`, so R6's "about 4,000" is met with nothing to spare. Two open choices move it: the station at the foot of the tower gives two positions back per wall (T-0088); a scratch pocket on every level takes one more on a 3 × 3 wall (T-0062).]* | Med | `sys` | **NONE**. No document keeps a pocket and capacity budget. *[2026-12-04: ICD-01 section 3 has the MVP's reserved positions but no 3 × 3 row and no fill figure; `docs/ARCHITECTURE.md` section 1 now has the table.]* *[2026-12-06: the wall now grows by 1 × 2 columns, not upward (ADR-0027, Tyler's O-5): 17 / 29 / 41 storage pockets for 2 / 3 / 4 columns, **4,100 cards full and about 3,485 at 85 % fill at most** `[derived from assumed]`. R6 is met only with every pocket full; a fifth column needs a different cable stowage (ADR-0027 section 4). The budget is ADR-0027's table and ICD-01 section 3.]* | — | **gap** |
| RK-26 | **Bench parts cannot be bought as listed.** Suppliers are split between US and UK and Tyler's country is unknown (Q-002); the 24 V adapter is discontinued-but-stocked; the pump set has about 2 weeks' lead time `[verified: https://www.opulo.io/products/vacuum-pump-and-valve-set, 2026-12-01]`; one splitter is unsourced; several axis parts have no verified price. *[2026-12-04: T-0022 is done. Resolved: parts ship to the US from US sellers (C-02) with every price read on 2026-12-04 (`release/bom/bom.csv`); the 24 V adapter is an active part with 1,351 in stock at Mouser `[verified by finding lanes/bom/findings/T-0022.md, 2026-12-04]`; the splitter is sourced. Remaining: the pump set's two-week lead time, which makes order O-001 the longest wait in the project; the lift-axis parts and the 750 mm rail of ADR-0016 are unpriced or unverified, so order O-002 is not written; nine sellers, so nine carts.]* | Med | `bom` | **T-0077** *[2026-12-04: was T-0022]* (verify the ADR-0016 and lift-axis parts by lookup; T-0086 then writes O-002) | T-0022 (done: O-001) | open |
| RK-27 | **A first-time builder cannot build it from the guide (R11).** | Med | `docs` | **G4 build** (Tyler builds the MVP from the draft guide and logs every stumble; `meta/PHASES.md`, F4) | T-0021 (guide format) | open. Late by design; the F5 cold-read review is the second check. |

### Risks from the architecture table, and where they went

| Architecture row | Now |
| --- | --- |
| Double picks or missed picks corrupt the catalog | RK-01, RK-02, RK-04, RK-21; and RK-28 for the card that then needs a hand |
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

*[2026-12-06: six gaps: RK-03, RK-11, RK-20, RK-23, RK-25 and the new RK-31. RK-25 now has its table (ADR-0027) but no single owner of the pocket budget; it stays a gap until ICD-01 section 3 is frozen at G2.]*

*[2026-12-04: five gaps remain: RK-03, RK-11, RK-20, RK-23, RK-25. RK-13 now has an activity (T-0062) and Tyler's
acceptance; the part gaps of RK-12 and RK-21 (design) are closed. The rows below are as written on 2026-12-01.]*

| ID | What is missing | Smallest thing that would retire it |
| --- | --- | --- |
| **RK-13** | Any activity at all for deck-pull time | See section 3 |
| RK-03 | A pick test with foil cards | Add 20 foils to B-002's card list and a 100-cycle foil run (same shape as the curled-card run) |
| RK-11 | A material choice per printed part | A line in the `cad` record and the print plan: which parts are PETG. No bench work |
| RK-20 | The two-supply power-up check | One step in B-002 stage 2: power the Pi first, then the board, and the reverse; record what Klipper reports |
| RK-23 | The Moxfield format | Tyler's answer to Q-006, then the exporter task |
| RK-25 | A capacity budget | A table in ICD-01 (T-0023) or the mech record (T-0031): pockets per block, reserved pockets, cards at 85 % fill, for 3 × 2 and 3 × 3 |
| RK-21 (part) | Design of fault recovery in the service | The `app` task already proposed twice (state machine and crash recovery), after ICD-03 is drafted; and a mid-move-fault scenario in T-0045 |
| RK-05 (part) | Accuracy across the whole wall | Cannot be benched before F4. Keep it visible at G3: passing B-002 does not retire it. *[2026-12-06: read G4 for G3. Under ADR-0023 G3 is the order point and F4 is "order, bench, build", so this stays visible until Tyler's G4.]* |
| RK-07 (part) | Lifetime wear on a card | Extend B-002's last step: move the same 10 cards 200 times each and compare with untouched ones |
| RK-08 (part) | Pump restart after standing idle | One line in B-002: leave the rig off for a week, then record the first pull-down time |
| RK-12 (part) | A pass number for seconds per move | T-0020, once Q-008 says what "fairly quickly" means |
| RK-15 (part) | Memory use on the Pi | T-0017 reports it; add a row to B-001 |

## 3. RK-13: does option D need a paper study before G1?

*[2026-12-04: overtaken. Tyler answered Q-008 the same day: an overnight first pull is fine for the MVP, so option D
is not needed on speed grounds. The software half is T-0062. Kept as written.]*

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
  *[2026-12-04: done by T-0066; section 6 of the architecture points here.]*
- Four rows depend on pull requests open at the time of writing (#25 T-0050, #26 T-0051, #27 T-0053, #28 T-0054).
  If one is sent back for rework, its row here becomes a gap until the rework merges.
  *[2026-12-04: all four merged.]*
