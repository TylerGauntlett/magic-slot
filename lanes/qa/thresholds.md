# Pass thresholds for bench tests and gates

Status: **Proposed, for acceptance at G1** (T-0020, 2026-12-04; brought into line with ADR-0016, ADR-0020, the state
machine and the real-image results by T-0090, same day; three marks corrected and the twin's clock, calibration, the
shelf joint and the covers brought in by T-0113, 2026-12-05). G1 is an agent gate (ADR-0014): the synthesizer
accepts these on review, and Tyler can override any of them in `human/REVIEW.md`. Until a bench result exists every
threshold here is `[assumed]`: a number chosen with a reason, not a measurement.

This page is what F4's exit criterion points at ("bench first: B-001 and B-002 recorded in `human/bench/` and passing
the thresholds in `lanes/qa/thresholds.md`", `meta/PHASES.md`). Since ADR-0023 the bench runs after Tyler's one order,
so **G3, the order point, needs none of these met**: every mark here stays `[assumed]` through G3. It replaces the provisional thresholds in B-001, B-002 and B-003. B-001 and B-002 now
carry these numbers in their Record tables (T-0090). Where a bench request and this page disagree, this page wins.

Arithmetic: `python3 lanes/qa/thresholds_calc.py` prints every derived figure below (`--twin` adds the two
simulation tables; about two minutes). `[derived: §n]` means section n of that output.

## 1. The short version

- **Three kinds of failure, three budgets.** A *silent* error (the catalog is wrong and nothing noticed) is budgeted
  at 1 in 10,000 moves. A *stop* that needs a person is budgeted at 1 in 2,000 moves. A fault the machine *recovers
  from by itself* costs only time and is budgeted at 20 % on top of move time.
- **Time comes from Tyler's two statements** (Q-008): 100 cards filed in 30 minutes, and a first deck pull may run
  overnight. They give 18 s per filed card and 15 s per pocket-to-pocket move. **On the twin's clock a move is met
  (10 s) and filing sits on the line** (25 to 34 min: within for the top level, 30.4 min for both; section 3, TH-T1,
  TH-T3). The twin's clock is about 3 s a card too fast (T-0622, section 3). The marks stay; the design moves.
- **No bench test in the plan can prove the two rate budgets.** 500 clean cycles show a rate below 0.6 %, sixty
  times looser than the silent-error budget. So each rate has a *bench pass* (small sample, permits the build), an
  *MVP pass* (the first 3,000 audited moves of the real machine) and a *target* (what the design aims at).
- **The double-pick limit of 2 % holds only if the software undoes a double on the spot.** At 2 % the twin's
  reference controller, which marks pockets suspect and moves on, has 17 of 36 pockets suspect after filing 300
  cards and pulling 15 `[derived: §7]`. T-0059 must specify the on-the-spot recovery, and B-002 must show the head can tell one card from two
  when it sets down.

## 2. Inputs

| Input | Value | Tag |
| --- | --- | --- |
| Filing speed Tyler accepts | 100 cards in 30 min, unattended | Tyler, Q-008, `human/INBOX.md` 2026-12-01 |
| First pull of a new deck | "slow is fine"; overnight accepted | Tyler, Q-008 |
| Single card | minutes accepted | Tyler, G0 and `human/INBOX.md` 2026-12-01 |
| MVP bar | "usable, not practical" | Tyler, Q-008 |
| "Overnight" as a number | 10 h | [assumed] chosen here; judgment call |
| Moves in a first 100-card deck pull | 1,930 | [assumed] simulated, finding T-0019 |
| Moves in a repeat deck pull; one card, mean; one card, unlucky | 123; 45; 81 | [assumed] simulated, finding T-0019 |
| Cards in the MVP wall in normal use | 2,600 | [assumed] finding T-0019 |
| Card thickness | 0.3048 mm | [verified: https://mtg.wiki/page/Card, 2026-12-01]; B-004 T1 measures it |
| Height checks per move | 2 (source, destination) | [assumed] finding T-0041 |
| Placement error the pocket mouth accepts | ±0.75 mm budget; lead-in captures 3.0 mm | [assumed] ADR-0003; [measured in CAD: finding T-0057] |
| Seconds for a person to settle one card in the review queue | 15 s | [assumed] |
| Confident-and-wrong printings before the honest printing rule | 110 of 1,200 (9.2 %) | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695, 2026-12-04] degraded scans, finding T-0058 |
| After the rule: wrong printing reported as `exact`; cards that ask | 0 of 2,800; 618 of 1,200 (51.5 %): 605 `name_only`, 13 `none` | same run, finding T-0073; 3,478-image index, x86, not photographs |
| Filing one card in the twin: top level; bottom level; mean over 29 pockets | 18.0 s; 23.5 s; 21.2 s | [assumed] speeds, finding T-0063 |
| Tray: re-seat along the slide; droop fully out; sill clearance | ±0.7 mm required, ±0.3 mm design target; 0.93 mm estimated; 1.5 mm | [assumed] ADR-0016 "Trays", ICD-01 section 5 |
| Seconds for one retry of a missed pick | 5 s | [assumed] |

## 3. Budgets, and what each does to Tyler

### Silent errors: target 1 in 10,000 moves `[assumed]`

A silent error is an undetected double pick, an undetected drop, or a card filed under the wrong identity with
confidence. Nothing leaves the machine, so no card is lost, but the catalog points at the wrong card until someone
notices a wrong card in a retrieved pile and the pocket is re-verified.

| True rate | A first deck pull has at least one | Filing 2,600 cards has at least one |
| --- | --- | --- |
| 1 in 500 | 97.9 % | 99.5 % |
| 1 in 1,000 | 85.5 % | 92.6 % |
| 1 in 3,000 | 47.5 % | 58.0 % |
| **1 in 10,000** | **17.6 %** | **22.9 %** |
| 1 in 30,000 | 6.2 % | 8.3 % |

`[derived: §2]`. At the target, about one first deck pull in six leaves one card in the wrong place. Tighter would
be better and cannot be demonstrated in any test this project can afford (30,000 clean audited moves is about 125
hours of running at 15 s per move), so 1 in 10,000 is the stated aim and section 8 says what each test really shows.

### Stops that need a person: target 1 in 2,000 moves `[assumed]`

A stop is a pick that still fails after its retries, a jam, a dropped card the machine noticed, or a card that will
not release. The cost is Tyler's time and, overnight, an unfinished job.

| True rate | Filing 100 finishes untouched | Repeat deck untouched | First deck pull untouched | Stops per first deck pull |
| --- | --- | --- | --- | --- |
| 1 in 100 (B-002's old 1 %) | 36.6 % | 29.0 % | 0.0 % | 19.3 |
| 1 in 500 | 81.9 % | 78.2 % | 2.1 % | 3.9 |
| **1 in 2,000** | **95.1 %** | **94.0 %** | **38.1 %** | **0.96** |
| 1 in 18,000 | 99.4 % | 99.3 % | 89.8 % | 0.11 |

`[derived: §3]`. At the target, the everyday jobs (filing 100, a repeat deck) run through 19 times in 20, and a
first deck pull needs about one visit. That is "usable": it is acceptable only if **a stop at one pocket does not
end the night's job** — the service must mark the pockets involved suspect, carry on with every card it can still
reach, and report what is left in the morning (impact on T-0059). B-002's provisional 1 % would mean 19 stops in
one deck pull and is replaced.

### Self-recovered faults: at most 20 % added to move time `[assumed]`

Ten hours less 1,930 moves at 15 s leaves 118 minutes, 24 % of move time `[derived: §4]`; 20 % is budgeted.

| Fault | Rate allowed | Per first deck pull | Time added |
| --- | --- | --- | --- |
| First-try missed pick, retried | 5 % | 96 | 8 min |
| Detected double pick, undone on the spot (60 s `[assumed]`) | 2 % | 39 | 39 min |
| Detected double pick, if each needed a whole-pocket re-verify (40 min `[assumed]`) | 2 % | 39 | 26 hours — not workable |
| Height-check disagreement settled by the second touch (2 s `[assumed]`) | see TH-H2 | 1.3 to 120 touches | under 1 to 4 min |

`[derived: §4, §5]`. The first two rows together use 47 of the 96 minutes that 20 % allows.

### Time: 18 s per filed card, 15 s per move

| Seconds per move | First deck pull | Repeat deck | One card, mean | One card, unlucky |
| --- | --- | --- | --- | --- |
| 12 (planning figure) | 6.4 h | 25 min | 9 min | 16 min |
| **15** | **8.0 h** | **31 min** | **11 min** | **20 min** |
| 18 | 9.7 h | 37 min | 14 min | 24 min |
| 20 | 10.7 h | 41 min | 15 min | 27 min |
| 30 | 16.1 h | 62 min | 23 min | 41 min |

`[derived: §4]`. Filing is 30 min ÷ 100 = 18 s per card. Of that the picture takes 2 s and recognition up to 3 s; if
the two cannot overlap the travel, 13 s is left for the mechanical cycle.

**18 s is the mean over a filing run, not a limit on each card** (T-0090). The pass is Tyler's own number, TH-T1:
100 cards in 30 minutes. **The twin's clock** (T-0082: every move timed from its distance and the firmware's limits,
checked against Klipper's own planner) puts the machine as it is, with the two-speed touch (T-0137) and one scratch
pocket on each level (2 and 8, T-0196), here:

| Job, three columns, wall 85 % full unless said | The machine as it is | Mark |
| --- | --- | --- |
| File 100, top level only | **25 min** | TH-T1, 30 min: met |
| File 100, both levels | **30.4 min** (18.3 s a card) | TH-T1: over by half a minute |
| File 100, bottom level only | 34 min | TH-T1: over |
| File 100 into an empty wall, both levels; top level only | 33 min; 28 min | TH-T1: over; met |
| Card move, mean over a first deck pull (restore order, seeds 0 to 2) | **9.9 to 10.0 s** | TH-T3, 15 s: met |
| Slowest card move anywhere on the wall, travel to the source included | 27.4 s | TH-T3, 30 s: met |
| First deck pull as the service plans it (a card in the way moves once and stays; 1,930 moves, T-0019), 20 % recovery added | **6.4 h** | TH-T5, 10 h: met |
| First deck pull in the twin's restore order (3,567 moves, mean of 3): no recovery; 20 % recovery added | 9.9 h; 11.9 h | TH-T5: over once faults are counted |

`[derived from assumed: simulation/twin/TIMES.md as regenerated by T-0196; the last three through §14]`. Every limit
behind these is a placeholder in `machine.cfg` until B-002. So: **TH-T3 and TH-T5 are met on the twin's clock; TH-T1 is
met only for the top level and missed by half a minute for both**, with no fault counted. A finding about the design, not a reason to move
Tyler's numbers. What would settle it on hardware: the four numbers B-002 stage 2 records (the touch
speed that still meets TH-H2, the lift's real speed and acceleration, the time for vacuum to build) and the track's
speed and acceleration, which the lift rig cannot measure and the first build does (section 7). **The twin's clock is itself too fast, by about 3 s a card move (T-0622):** it adds up the moves and leaves out Klipper's own waits between them
(about 1 s a touch, 0.4 s a lift, 0.3 s a journey). The same two card moves took 11.0 and 15.5 s on the real Klipper with the simulated board, before any wait for the vacuum, and 8.3 and 12.9 s on the twin, with 0.3 s for it
`[measured: simulated board, run 53348742837]`. So 3 s or more belong on every move and every filed card of the table above until the twin counts them: about 36 min for 100 cards onto both levels, 13 s a move (TH-T3 still met), 8.4 h for the first
deck pull with recovery (TH-T5 still met), and 30.4 s for the slowest move, just over TH-T3's 30 `[derived from assumed]`. *(Until T-0239 this
table compared the touch at 5 mm/s all the way, and both scratch pockets on the top level, with what-ifs; both what-ifs are built.
The new figures are longer than the old what-if column's because the clock has since gained the rack's one-sided arrival,
the reach drawn back with a card held, and the finding touch at 20 mm/s.)*

## 4. Thresholds: pick and place (B-002)

"Was" is the provisional value in B-002 or ADR-0002. Every pass value is `[assumed]`.

| ID | Measurement | Bench pass | Was | Why this number |
| --- | --- | --- | --- | --- |
| TH-P1 | Double picks or drops **not flagged** by sensor or height check (hand count against the log) | 0 in the 500-cycle run and 0 in the 300 condition cycles (curled, nearly empty, full) | 0 in 500 | Silent error. 0 in 800 only shows a rate below 0.37 % `[derived: §1]`; the budget is checked at MVP level (TH-S3) |
| TH-P2 | Double picks, all (flagged or not) | ≤ 10 in 500; ≤ 2 in each 100-cycle condition run | ≤ 10 in 500 | Kept. 2 % costs 39 min per deck pull **if** TH-H3 passes and T-0059 undoes a double on the spot. If either fails, the limit becomes ≤ 1 in 500, and even then the twin shows 5 of 36 pockets suspect after 300 cards filed and 15 pulled `[derived: §8]` |
| TH-P3 | Picks that miss on the first try and succeed on a retry | ≤ 25 in 500 (5 %) | no threshold | 8 min per deck pull at 5 s a retry |
| TH-P4 | Picks still failing after **three attempts** | ≤ 1 in 500 | ≤ 5 in 500 after one retry | Each is a stop. 1 % would be 19 stops a deck pull. ≤ 1 in 500 shows a rate below 0.95 %; the budget is checked at TH-S4 |
| TH-P5 | Cards dropped in transit | 0 in 800 | 0 | A drop inside a closed bin is a stop at best and a jam in the corridor at worst |
| TH-P6 | Cards that did not release on vent | 0 in 800 | 0 | A stop; and a card carried back is a silent error if the vacuum reading misses it |
| TH-P7 | Time from valve switch to grip threshold; time to vent | typical ≤ 1.0 s each; worst ≤ 2.0 s | ≤ 1.0 s | Up to 1.7 s on top of the lift rig's 9.1 s (TH-T4, which leaves the pump out; RELEASE waits 0.3 s anyway). The typical figure replaces the twin's 0.3 s wait for vacuum (`params.GRIP_DWELL_S`); each 0.1 s is about 0.2 s a card move |
| TH-P8 | Card condition after the runs: creases, edge damage, cup or post marks | none visible, on the 10 most-handled cards beside 10 untouched | none visible | Kept. A dug-through card is handled again and again |
| TH-P9 | Stage 1 hand rig, out of 100, **past the machine's own 0.5 mm lip with the pile pushed under it** (B-002 step 8b), per pair of posts | at least one pair with 0 doubles and 0 drops | the same mark, but any lip or none counted (T-0578) | Kept. A go-ahead for stage 2, not a rate (0 in 100 shows below 3 %). The picks without a lip (steps 5 to 8) only choose the posts: no storage pocket of the machine is without one. Missed with every pair and met with another lip (none or 1.0 mm) → met with that lip, and `cad` draws it into the bins before one is printed for the wall. Missed with that too → `mech` changes the head |
| TH-P10 | Head force at the switch click; at full plunger travel (step 18), with the air tube in its clip, without a tube and, if only the first misses, with the soft link on the barb S-092 | 30 to 80 g; ≤ 150 g, each way | same | Kept: the spring and switch doing what the head geometry predicts. With the tube is what the machine does; without it tells the bow from the spring. A miss with the 4 mm tube is expected, 115 and 259 g, and a pass with the link, 72 and 117 g `[derived from assumed: finding T-0600]`; a pass of the link decides the head, and TH-P8 and TH-P9 are then read with it |
| TH-P11 | Lift sink with motors off at 0.8 kg: 1 min, 10 min, after rapping (step 19) | ≤ 0.5 mm in every case | same | Kept, with a condition: 0.5 mm is 1.6 cards, so the lift **must re-home before any height check** after its motor has been off (impact on `fw`) |
| TH-P12 | Lift after an emergency stop (step 20) | holds every time | same | Kept |
| TH-P13 | Spread of 30 releases, each way (step 21) | ≤ 0.5 mm (max − min) | same | Kept: a third of the ±0.75 mm placing budget |
| TH-P14 | Cards landing flat at 1.0, 1.5 and 2.0 mm offset, each direction (step 22) | 20 of 20 | same | Kept as a geometry check. 20 of 20 shows a jam rate below 14 % only; the real jam rate is counted in TH-S4 |
| TH-P15 | Pump (and the valve, if it grips while powered) holding a card on the cup without a break: case temperatures, vacuum and current over 4 h read by hand, then once more after at least 10 h (B-002 step 35, stage 1) | case **≤ 50 °C** and rising **≤ 2 °C in the last hour** at 4 h; after 10 h the card is still held, the pump still runs, and the reading is within **5 kPa** of the 4 h reading | — (T-0161) | A `FAULT` holds a card with the pump on and no time limit until a person answers (finding T-0149, C-248); overnight is 10 h (section 2). 50 °C leaves 5 to 10 °C under PLA's softening (about 55 to 60 °C `[assumed]`), and the pump sits on printed parts in a closed base. Fail → app's 30 min `hold_timeout` alternative (finding T-0149, judgment call 1) |
| TH-P16 | How far a held card hangs: the relaxed cup lip's height less the card's underside's, card gripped, ten flat and ten curled cards held ends down (B-002 step 38). A flat card on the lip reads its own thickness, 0.3 mm | **≤ 1.2 mm every card.** Over 1.2 and up to 1.5 mm: passes only on a machine whose calibration left every level's offset under 0.9 mm (`level_cal`, `GET /calibration`; 0.9 means it was cut short) | — (T-0161; was 1.5 for every card until T-0471) | `python3 lanes/qa/held_card_hang.py`, from mech's budget (ICD-01 section 4) `[derived from assumed]`: with the lift tower at its lowest there is room for a reading of 1.37 mm (1.24 with the whole ±0.5 mm of lift); with it at most 0.54 mm lower than column 0 it is 1.80. Missed by flat cards → the peel posts: a longer set-back, or posts further apart (`mech`). Missed by curled cards only → more room, or those cards stay out (finding T-0471) |
| TH-P17 | The printed belt clamp, 3 kg hung from each end for 10 min (B-002 step 48) | the belt moves **less than 0.3 mm** at either end; it still touches the post and the floor; no rib, post or wall torn, bent, white or cracked | — (T-0411) | 3 kg is 29.4 N: 1.8 times the most the belt pulls standing (16 N) and a stall's 30 N for a moment (ADR-0016 Amendment 3 C9 item 3) `[derived: §15]`. 0.3 mm is about the least the eye sees against a fine line `[assumed]`; a belt that jumped is out by 2 mm. It is not nothing: at 33 to 66 N a strand for each 2 mm tooth (C9 item 2) it is worth 5 to 10 N, so the builder still listens again the next day. 10 min is `[assumed]`: it shows teeth letting go, not months of creep. Fail → the clamp is redrawn; not a roller-feeder trigger |
| TH-P18 | The note of 174 mm of the bought belt under 1.26 kg, against the note computed from its weight (B-002 steps 46, 47) | within **5 %** | — (T-0411) | 5 % of note is 10 % of pull. The readings are good to about 1 % each (weight, length) and the formula leaves out the belt's stiffness. The heard note is made by the wanted pull itself, so it is used whether or not this is met; a miss says a reading or the formula is wrong. Allowed notes: 0.95 to 1.09 times it, 11.2 to 14.7 N `[derived: §15]` |
| TH-P19 | "A card is held": the cup line's pressure against the air **as measured with the pump off** (`params.vacuum_ok_below_kpa`, 10 kPa under it); B-002 steps 4 and 6: cup open with the pump gripping, cup blocked, a card on the cup, three each | cup open **at most 5 kPa** under the air; blocked and with a card **at least 20 kPa** under it, every reading | — (T-0239) | The service believes a card is there when the line is more than 10 kPa under the air (`software/service/pi_inputs.py`, `[assumed]`). The two marks put that line a factor of two from either side, so that a leaky card or a slow pump does not cross it `[assumed]`. A miss is a changed number, not a changed head: `app` moves the line to midway between the largest open and the smallest held reading. The head fails only if the two are under 10 kPa apart |
| TH-P20 | A printed piece on the kit's anodized plate, tilted until it slides, three times (B-002 step 56) | slides at **10° or more**, every time | — (T-0372) | tan 10° is 0.176. The root block and the cart's bridge are held by friction counted at 0.2 `[assumed]`; the block holds a stall down to 0.174 `[derived from assumed: finding T-0372]`. A miss → `mech`: a pin or a higher pull |
| TH-P21 | The reach motor's four screw holes, by the depth rod (B-002 step 57) | each **2.2 mm or deeper** | — (T-0372) | The sheet says 4.0, from a reseller. 2.2 mm of thread is what the screws need `[derived from assumed: finding T-0372]`; under 4.0 a screw may meet the bottom before its head clamps, so the reading also goes to `mech` |

**Roller-feeder triggers (ADR-0002), restated.** After two rounds of post, lip and vacuum changes, over a 500-cycle
run: (1) any miss of TH-P1; (2) more than 10 doubles; (3) more than 5 picks failing after three attempts; (4) any
miss of TH-P8; (5) touch repeatability worse than 0.050 mm standard deviation (TH-H2). Between a bench pass and a
trigger (for example 3 picks failing after three attempts) the answer is rework of the head, not a change of concept.

## 5. Thresholds: the stack-height check

| ID | Measurement | Pass | Was | Why this number |
| --- | --- | --- | --- | --- |
| TH-H1 | Height difference that counts as a mismatch (ICD-05 section 3.6) | **0.15 mm**: the change between two touches of a pocket differs from the change the catalogued moves predict by more than half a card | not set | Half of 0.3048 mm puts a false alarm and a missed card at the same distance. Compare touch with touch, never with count × thickness (finding T-0041). Re-set to half of B-004's measured thickness when it reports |
| TH-H2 | Touch repeatability: standard deviation of 50 touches on one stack, cup empty, and again with one card on the cup, at the configured touch speed (5 mm/s); B-002 step 11 | **≤ 0.030 mm** pass. 0.030 to 0.050 mm: pass only if every touch the service makes is a three-sample touch (`TOUCH SAMPLES=3`) **and** the firmware accepts such a touch at that noise, which it does since T-0137 (refused 0.7 % of the time at 0.050 mm `[derived from assumed]`). Above 0.050 mm: fail | max − min ≤ 0.20 mm | See the table and "the band" below. A 0.20 mm range over 50 touches is a standard deviation near 0.044 mm `[derived: §5]`, which would raise about 27 false alarms per deck pull. Step 11 also tries 10 and 20 mm/s: the fastest speed that passes becomes the configured touch speed (it sets TH-T1) |
| TH-H3 | Step in touch height between one card and two cards on the cup, set down on the same stack | between 0.20 and 0.40 mm in 20 of 20 pairs | not measured | Decides whether a double is caught before the card is released, which is what makes TH-P2's 2 % affordable. The bellows may absorb the step; that is contact physics the twin assumes away |
| TH-H4 | Lift zero across homes: `HOME` ten times; after each, **ten touches** on the same fixed surface and their mean (`PROBE_ACCURACY SAMPLES=10`; thirty if step 11 read above 0.030 mm); B-002 step 29 | spread (max − min) of the ten means **≤ 0.06 mm** pass. 0.06 to 0.10 mm: pass only with ICD-03 section 6 (a)'s remedy: the service touches the land beside pocket 8 after every `HOME` and subtracts the change (about 3 s a `HOME`). Above 0.10 mm: fail (ADR-0020 option B) | spread of one touch per home ≤ 0.05 mm (T-0090) | Every stored height hangs on the zero. A zero that wanders home to home with sd 0.016 mm costs 0.54 false suspects a deck pull, 0.020 mm 1.5, 0.025 mm 4.5 `[derived: §11]`. **T-0090's mark could not be passed**: touch noise alone at TH-H2's 0.030 mm gives ten single touches an expected spread of 0.092 mm, so a perfect home passed 2.4 % of the time. Ten touches a home take the noise of a mean to 0.0095 mm: a perfect home now passes 99.97 % of the time, and 0.06 mm is the median spread of a zero with sd 0.017 mm `[derived: §11]` |
| TH-H5 | Touch repeatability **on a 30° lead-in slope**: standard deviation of 30 touches on one wall of the rig's test pocket (P-005, which has the machine's lead-in), cup empty; and the switch's give there, as the difference between the trip heights on opposite walls (B-002 step 11b) | **≤ 0.050 mm** pass. 0.050 to 0.070 mm: pass only if `lanes/fw/calibration_sim.py`, run at the measured sd and give, leaves no pocket of 200 simulated builds over 0.5 mm. Above 0.070 mm: fail; calibration by touch on the lead-in (ICD-03 section 6) is replaced. Give: record only | — (finding T-0098) | **0.050 mm sd is the line calibration rests on** (T-0210, T-0234, T-0260). Calibration finds each pocket's centre by touching the lead-ins of the walls the head can reach (ICD-03 section 6 (b), T-0210). Simulated over 200 builds with the search as T-0516 left it (each wall from its top inward), the worst pocket is 0.42 mm out at touch sd 0.050 and 0.46 mm at 0.070, against the 0.5 mm budget; the worse of the two jobs, no build over at either `[computed from assumed: python3 lanes/fw/calibration_sim.py --touch-sd <sd>, and --job twin; T-0522]`. **The line did not move with the better search** (0.440 and 0.553 before): at 0.070 only 0.04 mm is left, with every other input still `[assumed]`, so the band to 0.070 passes only on a re-run at the measured values. Unequal give of ±0.6 mm holds 0.5 mm (0.48) and ±0.9 mm does not (0.56, 3 builds over) `[computed from assumed: same, --give-diff]`, so the give is recorded and fed to that re-run, not marked on its own. TH-H2 (a flat stack) does not cover a cup sliding on a slope |
| TH-H6 | Home over-travel: with the home switch set from the open side to trip 1.0 mm below the printed stop, the **closest gap** between the carriage top and the stop during (a) a single first approach at 10 mm/s, ten times, and (c) a full `HOME`, ten times, read from a peak witness (a modelling-clay dab squashed by the approach), at the lever and at the carriage's highest point; whether the lever bottomed; Klipper's messages (B-002 step 29b) | every gap after (a) and (c) **at least the set trip gap less 0.43 mm** (0.57 mm at a 1.00 mm trip gap); the lever never bottomed (gap at the lever never below its set trip gap less 0.55 mm); never "Endstop still triggered after retract". (b) at 20 mm/s, past ICD-03's 12 mm/s ceiling on purpose, and the 2 against 5 mm/s second-approach comparison: record only | — (finding T-0129) | 0.43 mm is what set-up and overrun together may use on the machine: 0.9 mm over the band at the trip, less 0.37 mm of ceiling relief under a bin (mech, T-0198), less the 0.1 mm wanted. The rig's flat stop has no relief and its trip gap is about 1.0, not 0.9, so the mark is taken from the gap it was set at. It was "≥ 0.4 mm" (0.1 + fw's old 0.3 relief, and the 1.0 read as 0.9): a rig reading 0.4 would have meant the band 0.07 mm **into** the bin above on the machine (T-0288). The model's worst corner at 10 mm/s reads 0.60 on the rig, at the 12 mm/s ceiling 0.58, and at (b)'s 20 mm/s 0.48: under the mark, as a speed over the ceiling should be, with the lever still 0.23 mm short of bottoming. The budget: at most 0.20 mm past the trip at 10 mm/s against the lever's 0.55 mm and 0.9 mm over the band (ICD-03 section 4) and a first approach of at most 12 mm/s (12.56) `[derived from assumed: lanes/fw/home_overtravel.py, T-0249]`. A feeler gauge after the lift has stopped cannot be used: it misses the elastic ring-up (0.106 of the 0.199 mm), and after a full `HOME` the lift has stepped back 1.0 mm. Fail of (a) or (c): lower the first approach and re-run before any bin is printed for the wall |
| TH-H7 | Lift nut backlash: carriage height arriving at the same target from above and from below, ten pairs, by the calipers' depth rod (B-002 step 37) | mean difference **≤ 0.23 mm**; 0.10 mm is the budget's figure, noted | — (T-0161) | `lanes/mech/lift_tolerance.py` budgets 0.10 mm for the lift nut `[assumed: ADR-0003]`. The nut is a plain one (S-021, Pololu 2688, ADR-0016 Amendment 3 C8): only the carriage's weight holds it on one flank, so the hand push of step 37 (b) is the reading that finds its play. The limit is the tolerance's, not the nut's; above 0.23 mm the drive alone uses up the ±0.5 mm lift tolerance at travel height (finding T-0094) |
| TH-H8 | Push of the lift stalled at its configured current (0.31 A asked, 0.306 set), 1.1 kg on it, read under the carriage on a kitchen scale; the highest of a slow climb, three times (B-002 step 39 (c)) | **≤ 57 N (5.8 kg)** every time, the weight included. **Over 51 N (5.2 kg)**: passes, but the lift's travel speed comes down (`_CC.f_z` 3000 to 1800, `fw`). The fixed surface's height within 0.06 mm before and after (TH-H4) | 60 N (6.1 kg) (T-0344) | What a failed cup switch sends up through the cup (ADR-0016 Amendment 3 C7 items 8 and 9). Expected 51 N, 40 of motor and 11 of weight, at an `[assumed]` screw efficiency of 0.4; **that efficiency is all the plates' margin rests on**. First to go is **the lift plate, at its yield, 63 N**, then the lip at 66, the M4 seats at 80, the cart plate at 141; the root block's M3 seats, first until T-0358, hold twice what they did since each has its washer (T-0365) `[derived from assumed: lanes/mech/section_check.py blocks "T-0318", "T-0336" and "T-0358"]`. This is a slow stall; `HOME` and `TOUCH` meeting a stop at speed add 2 to 4 N, hence 57 and not 60. A travel move at 50 mm/s adds up to 9, which passes the plate's yield once the slow push is over 51: that is the second line `[derived from assumed: finding T-0358]`. Over 57 → `run_current` comes down (`elec`, `fw`) |

**The confirm rule is the state machine's second touch** (`software/service/STATE_MACHINE.md`, section 1; conflict 12
of `docs/interfaces/README.md`). A first disagreement is not believed; the head lifts and touches again, and only
the second reading is classified. This page used to ask for three more touches and their median; it now follows the
software, which is built and tested. The arithmetic changes with it, because both new touches are compared with the
same stored touch and so are not independent.

What TH-H2 buys under that rule, for one first deck pull (3,860 checks) `[derived: §5, §9]`:

| Touch sd (mm) | First-touch disagreements (each costs one more touch) | Pockets wrongly marked suspect | A real one-card error not acted on, one check | Not acted on at both ends |
| --- | --- | --- | --- | --- |
| 0.020 | 0.0003 | none | 1 in 10⁷ | 5 in 10¹⁵ |
| **0.030** | **1.3** | **0.04** | **1 in 3,100** | **1 in 10⁷** |
| 0.035 | 8 | 0.4 | 1 in 500 | 4 in 10⁶ |
| 0.040 | 27 | 2.4 | 1 in 150 | 1 in 22,000 |
| 0.050 | 120 | 18 | 1 in 35 | 1 in 1,200 |
| 0.080 | 687 | 216 | 1 in 7 | 1 in 43 |

At 0.030 mm the second touch is enough. Above about 0.035 mm it is not: 2.4 pockets wrongly suspect per deck pull at
0.040 mm, 18 at 0.050 mm (the twin's soak agrees at 0.040 mm and comes in under at 0.050 mm, finding T-0104).

**The band from 0.030 to 0.050 mm** (restated by T-0113 against what the firmware does). The cure is in the touch,
not in a different confirm: `TOUCH SAMPLES=3` touches three times and reports one height. Klipper **averages** the
samples unless `samples_result: median` is set; the mean of three has 0.58 of the noise, so 0.050 mm becomes
0.029 mm, inside the plain pass; a median has about 0.67, so 0.050 mm becomes 0.034 mm `[derived: §13]`. Either
will do; T-0137 chooses. It costs 1.6 s a touch, 3.2 s a card move (each extra sample rises 2 mm and comes down at
5 mm/s) `[derived from assumed: §13]`. The old `samples_tolerance: 0.05` refused a three-sample touch 21 % of the
time at 0.030 mm and 58 % at 0.050 mm `[derived from assumed: finding T-0104]`; T-0137 set it to TH-H1 with one retry
and the mean, which refuses 0.7 % at 0.050 mm `[derived from assumed: finding T-0137]`, so the band is a real pass.

**`samples_tolerance` is TH-H1.** `simulation/klipper/config/machine.cfg` `[probe] samples_tolerance` must equal TH-H1
(0.15 mm today): a three-sample touch may span at most the mismatch threshold. When B-004 resets TH-H1, the
configuration changes in the same pull request. `python3 lanes/qa/release_checks.py` check 5 fails when the two
differ (T-0161).

The figures
treat touch noise as normal and each touch as independent of the last; a stack that settles or a curled card that
springs is not, which is why the plain pass stays at 0.030 mm. In the twin, at the threshold fault rates, no wrong
pocket went unmarked at any touch noise up to 0.05 mm in 20 runs `[derived: §7]`.

## 6. Thresholds: recognition (B-001, and T-0058 in CI)

| ID | Measurement | Pass | Was | Why this number |
| --- | --- | --- | --- | --- |
| TH-R1a | **Wrong name** reported as certain (`exact` or `name_only` with the wrong card name) | B-001: 0 of 100. CI: 0 in at least 1,500 real images under expected conditions. Target: 1 in 500 filed cards | TH-R1, 0 of 100 | A silent error at intake that also breaks finding the card by name, and intake is the only time a card is identified (C-07). Measured so far: 0 wrong among 1,187 names reported certain of 1,200, which shows only below 0.25 % `[derived: §10]` |
| TH-R1b | **Wrong printing** reported as `exact` | B-001: 0 of 100, **and 0 among its 10 stamped-twin and renumbered cards** (step 9). CI: 0 in at least 1,500 real images under expected conditions, **on the full-size index** (T-0074). Target: 1 in 500 filed cards | TH-R1, 0 of 100 | The name is right, so the card is found and retrieved; the catalog lists the wrong set. Before the honest printing rule this was **110 of 1,200 (9.2 %)**. The rule (T-0073) reached 0 of 2,800, which shows below 0.11 %, but on a 3,478-image index and after one correction made on the test photos (1 of 1,200 before it). What it still has to reach: the same 0 with all 101,510 printings in the index, and 0 on photographs (B-001) |
| TH-R2a | Came back `none` (goes to the reject tray; nothing is catalogued) | B-001 mixed deck: ≤ 10 of 100, and ≤ 2 of its 40 ordinary recent cards. Target: 2 % of filed cards | TH-R2, ≤ 10 of 100 | A person has to take the card off the tray and feed it again. 13 of 1,200 (1.1 %) in CI. 2 % is 2 cards per 100 back on the tray |
| TH-R2b | Came back `name_only` (filed under its name; the app asks which printing) | B-001: **record only** on the mixed deck; **≤ 25 of the 40 ordinary recent cards**. The true printing is in the list every time. Target: 25 % of filed cards; **about 50 % is accepted for the MVP** | TH-R2, 5 % target | See "Why TH-R2 was restated" below. 50 % is 12.6 min of picking per 100 cards filed, 5.5 h for 2,600; 25 % halves it `[derived: §10]`. It is time spent later in the app, and the card can be found and retrieved by name meanwhile. The 40-card mark was ≤ 20 (T-0090), which sat at the CI rate itself (50.4 %): a camera exactly as good as the scans failed it 46 % of the time. ≤ 25 is the smallest mark such a camera passes 19 times in 20 (95.5 %); a camera at 70 % still fails it 4 times in 5 `[derived: §12]` |
| TH-R3 | Usable result: name right, and the printing either right or in the list offered | ≥ 90 of 100; ≥ 38 of the 40 ordinary recent cards | "confident and exact printing right ≥ 90" | The old wording counted only `exact`, which the honest rule gives for about half of cards. What matters at intake is that the card ends up findable and its printing one tap from right |
| TH-R4 | Seconds per picture (A7); seconds per card for recognition on the Pi 4 (B5) | picture ≤ 2 s mean; recognition ≤ 3 s mean, ≤ 6 s slowest | ≤ 2 s; ≤ 3 s mean | 5 s of the 18 s per filed card. Both are read the machine's way since T-0239: the picture through `pi_camera.Picamera2Camera` (step 7e), the card with a station calibration made on the bench (`identify(..., station=)`, step 11). CI's 0.41 s a card is a 4-CPU runner's, not a Pi's (finding T-0237) |
| TH-R5 | Picture quality A1 to A6 (field, detail, focus, focus range, glare, evenness) | as written in B-001; A3's collector line readable centred and **1.45 mm** off centre | same; A3 was 5 mm off centre | Kept. They are design checks on the station, not rates. 1.45 mm is the placement tolerance of ICD-06 section 1; past 2.63 mm across, position 7's wall hides the card's edge, so 5 mm could not be shown `[derived from assumed: finding T-0208]` |
| TH-R6 | Recognition with the machine's full-screen browser open (ADR-0025), B-001 steps 15 and 16: on the 4 GB Pi, and on the same Pi limited to 2 GB (`total_mem=2048`) | Both: TH-R4's marks (≤ 3 s mean, ≤ 6 s slowest). As 2 GB: lowest `MemAvailable` **≥ 300 MB** with Klipper running (≥ 450 MB without it), no process killed, the page still shown | — (T-0146) | **The 2 GB-to-4 GB mark** (ADR-0025 revisit): 4 GB passes and the 2 GB run fails → a builder with a 2 GB Pi is told to buy the 4 GB one, and S-001 becomes the 4 GB board. 300 MB is a reserve for what the reading leaves out, the camera's pictures (about 60 MB) and a page that grows `[assumed]`; the 150 MB more is Klipper's and Moonraker's room, 73 MB on CI's arm64 runner [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/52964166145, 2026-12-31]. Stricter than the machine needs, kept on purpose (T-0544): `ident.py` holds a second index, about 230 MB more than the machine's own calibration `[derived: finding T-0544]`. Expected as 2 GB: about 650 MB with Klipper, 700 MB without, ± 150 `[derived from partly assumed: finding T-0544]`. Failing on time at 4 GB too is not a memory problem: the lighter status page is ADR-0025's fallback |
| TH-R7 | The walls round the card (B-001 A9, step 7c): the grey of position 7's walls inside the window, at the exposure used | median **30 to 200 of 255** `[assumed]` | — (T-0239) | ICD-06 section 1a's row "Colour". 60 to 86 is expected where a card's white reads 230 `[derived from assumed]`. `vision` reads it from the files. Outside → the exposure or the filament changes, not the station |
| TH-R8 | The gap round the card (B-001 A10, step 7c): its width at the middle of each side, card centred; the card pushed to a corner | **2.6 ± 0.5 mm** across, **3.4 ± 0.5 mm** along; every edge of the card in view when pushed `[assumed]` | — (T-0239) | ICD-06 sections 1 and 1a: 2.63 and 3.38 mm round a centred card `[derived: station_geometry.py]`. The 0.5 mm is print and hand placing `[assumed]`. A narrower gap means that a card inside its ±1.45 mm can lose an edge |
| TH-R9 | The polarisers (B-001 A11, step 7d) | crossed: **no stripe** on the card. Parallel: a stripe about 15 mm either side of the card's long centre line, record only `[assumed]` | — (T-0239) | ADR-0013 Amendment 1, on which ICD-06 section 1's lights rest: the crossed pair is what lets the strips sit beside the lens. A stripe in `crossed.jpg` with none expected → the film is not linear, or not turned; then ADR-0006's fallback |
| TH-R10 | The camera's own flat cable on the drawn route, both 45° folds pressed once (B-001 step 21) | camera found, and **10 min** of video without a stop or an error `[assumed]` | — (T-0239) | ADR-0013 Amendment 3 assumes the 4 mm bend, the two folds and which way the contacts face at each socket. 10 min shows a broken conductor, not months. Fail → the curled route or a new cable, `cad` |
| TH-R11 | Ten pictures through the machine's own camera adapter (B-001 step 7e) | all ten taken, sharp and evenly lit; **red and blue the right way round**; time as TH-R4; gain and colour temperature record only `[assumed]` | — (T-0239) | `software/service/pi_camera.py` has run on no real camera (finding T-0396). A blurred first picture → `LENS_S` (0.5 s) is too short; a dark one with the strips on the board → `LIGHTS_S` (0.3 s) |

**Why TH-R2 was restated (T-0090).** It was one number, "sent to review", with a target of 5 % and a bench limit of
10 of 100. The honest printing rule sends 51.5 % of test cards back with a question, so the target could not be met
by the rule that meets TH-R1b, and one of the two had to give. TH-R1b stays: a wrong printing filed silently is
never found, a question is merely answered. The 51.5 % is two different things. 13 of 1,200 (1.1 %) are `none`:
those cards come back out of the machine and cost a person's attention at the machine, so they keep the old limits
(TH-R2a). 605 of 1,200 (50.4 %) are `name_only`: filed, findable, and waiting for one tap in the app (TH-R2b). Of
all 618 cards that ask (T-0073 counts its reasons against the 618, not the 605), 388 are a collector line that
could not be read, which a real camera may do better or worse than degraded scans; 188 are two or more printings
that print the same line, which no camera can settle; 26 are a number read without its set code
`[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695, 2026-12-04, via finding T-0073]`.
By printings, 22.7 % have such a rival. So the 25 % target needs twins told apart by image (proposed in finding T-0073), and B-001's one
pass mark on it is set at the CI rate, to catch a camera that reads the line worse than the scans did.

## 7. Thresholds: time, trays, printed fit

| ID | Measurement | Pass | Was | Why this number |
| --- | --- | --- | --- | --- |
| TH-T1 | Filing 100 cards, start to finish, nobody touching it, retries included | ≤ 30 min | — | Tyler's number (Q-008). This is the pass; 18 s per card is its mean, not a limit on each card (section 3). **On the twin's clock, no fault counted: met for the top level (25 min); 30.4 min for both levels, wall 85 % full; not met into an empty wall (33 min) or to the bottom level only (34 min)** `[derived from assumed: TIMES.md]`. Settled by B-002 steps 11, 12 and 34 and TH-P7 (touch speed, vacuum time, lift speed) and the track's limits on the first build |
| TH-T2 | Mechanical filing cycle (feed → photo station → pocket → back), **mean over the run**, without picture and recognition time | ≤ 13 s | "record only" | 18 − 2 − 3. **Not met at the configured speeds:** the lift's part alone is 9.1 s and the pump (TH-T4), the travel about 6 s on the twin `[derived from assumed: TIMES.md, a third of 18.4 s]`. The mark stays, because it follows from Tyler's 30 minutes; the design moves (section 3) |
| TH-T3 | Pocket-to-pocket move, mean over a job; slowest | ≤ 15 s; ≤ 30 s | "record only"; 12 s planning figure | 8.0 h for a first deck pull of 1,930 moves, leaving 2 h of the 10 for recovery. **On the twin's clock: met (10.0 s mean; 27.4 s slowest)** `[derived from assumed: TIMES.md, §14]`. Measured on the machine as the mean over TH-S5's deck pull; the lift rig times only the lift (TH-T4) |
| TH-T4 | B-002 lift-rig cycle (touch, grip, lift, lower, vent, lift; no sideways travel), **less the pump**: step 12's typical cycle less its typical grip, and less what its typical vent is over 0.3 s. Worst: the longest cycle whose pick went at the first try, pump and all | typical **≤ 9.5 s**; worst **≤ 24 s** | typical ≤ 8 s; worst ≤ 12 s | The configured speeds alone take 9.1 s with 100 cards in the two pockets and 11.2 s with one `[computed from assumed: lanes/qa/cycle_time.py, the waits timed on the simulated board]`, so 8 s failed every rig, and no pair of step 34's brings it under 8.3. 9.5 leaves 0.4 s; a lift at half its speed and acceleration takes 10.4 and misses. The pump has its own row, TH-P7; with both of its typical limits used up the whole cycle is 10.8 s. Worst: nearly empty pockets, both of TH-P7's worst, and both touches taken again (4.3 s each; about one touch in 14 at TH-H2's noise) is 23.4 s. A second try adds about 7 s and is TH-P3's. **What it leaves of TH-T2: 3.9 s less the pump for the travel, which takes about 6 on the twin: see TH-T2** |
| TH-T5 | First deck pull; repeat deck; one card, mean | ≤ 10 h; ≤ 40 min; ≤ 15 min | — | Follow from TH-T3 plus the 20 % recovery budget. The first deck pull is met on the twin's clock as the service plans it, where a card in the way moves once and stays (6.4 h with recovery). In the twin's restore order, with the machine's scratch pocket on each level, it takes 9.9 h before any fault is counted and 11.9 with recovery (section 3) `[derived from assumed: TIMES.md, §14]` |
| TH-Y1 | Tray re-seating along its slide: position after closing, 30 open-and-close cycles, with 50 cards and with 100 (B-002 step 23) | within **±0.7 mm** of the first; ±0.3 mm is the design target and is noted, not required | ±0.25 mm | Changed to ADR-0016 and ICD-01 (conflict 12). ±0.25 mm was a third of the ±0.75 mm placing budget, set before a tray design existed. Placing 0.75 plus tray 0.7 is 1.45 mm, inside the 2.0 mm the lead-in is tested to `[derived: §10]`, **so this pass holds only if TH-P14 passes at 2.0 mm** |
| TH-Y2 | Tray sideways play when seated | within ±0.25 mm | — | Agrees with ADR-0016 (runner play 0.25 mm per joint) |
| TH-Y3 | Tray floor height after re-seating: the largest difference between any two closings (max − min; B-002 step 23) | **at most 0.55 mm** | within ±0.5 mm of the first | The service compares a closing with the one at the last calibration, whichever that was, and takes 0.55 mm (`SEAT_MM` in `software/service/pickplace.py`). ±0.5 mm of the first closing would let two of them be 1.0 mm apart, which it cannot take (finding T-0368) |
| TH-Y4 | Seated switch, set with a 0.15 mm feeler between lip and bin face (B-002 step 31) | never reads seated with the tray 0.5 mm or more out | — | A tray left ajar is outside TH-Y1 and must stop the job. A 0.25 mm feeler leaves the switch closed until 0.53 mm out at its worst movement differential; 0.15 mm gives 0.43 `[derived from verified: finding T-0228]` |
| TH-Y5 | Front-edge droop, fully out, 100 cards on it (B-002 step 25) | **under 1.5 mm**, and it closes without being lifted | ≤ 1.0 mm | Changed to ADR-0016 (conflict 12): 1.5 mm is the sill clearance, the real limit; the design's own estimate is 0.93 mm, which the old 1.0 mm would have passed by 0.07 mm on assumed play |
| TH-Y7 | Release force at the hook, and how far the tray pops by itself, with 0, 50 and 100 cards (B-002 step 24); release by the head lowering 1.5 mm (step 26) | under 150 g; pops at least 10 mm every time; 20 of 20 by the head | — (ADR-0016 steps 24 and 26) | ADR-0016's own pass marks, given a number here so the Record table has one source. 10 mm is enough to take hold of `[assumed]`; the design pops 18 mm full |
| TH-Y6 | 100 pick-and-place cycles on a tray pocket, tray opened and closed every 10 | the limits of TH-P1 to TH-P6, scaled | — | The tray is a pocket that moves |
| TH-C1 | B-003 coupon: 100 mm lengths | within ±0.20 mm | same | Kept. 0.2 % over a 216 mm bin is 0.43 mm, already over half the placing budget, so pocket positions are never taken from CAD: **every pocket is measured** by touch (ICD-03 section 6 (b): worst pocket 0.29 mm at the 95th percentile, about 16 min for the MVP `[computed from assumed: lanes/fw/calibration_sim.py]`). TH-H5 is not read on this coupon, whose pocket has straight walls: it needs P-005 (T-0527) |
| TH-C2 | B-003: the specification pocket takes one card flat and a stack of 15 | as written | same | Kept |
| TH-J1a | B-005 shelf joint coupon: drop of the back edge with both pockets full (G_B − B_B) | under 0.30 mm | not set | Adopted as B-005 proposes it (T-0095, from mech's line in finding T-0093). 1.9 mm of room under the back edge; 0.30 mm leaves over 1.5 mm for creep, print error and the lift. Separates the shelf with working webs (about 0.09 mm expected) from one without (about 0.40 mm) `[derived from assumed: B-005]` |
| TH-J1b | B-005: change at the rear row from empty to full (E_M − B_M) | under 0.10 mm | not set | Adopted. The pocket goes suspect at 0.15 mm (TH-H1); a bin filling must leave 0.05 mm of that for touch noise and the level table |
| TH-J1c | B-005 after seven days full: back edge (G_B − D7_B); rear row empty to full again (E7_M − B7_M) | under 0.50 mm; under 0.10 mm | not set | Adopted. A slow settle is re-taken by calibration (ICD-03 section 6); a settle that eats a quarter of the room, or a swing that grows with creep, is not |
| TH-J2a | B-006 base joint (T-0230): printed `bin_base_board` and `bin_base` (columns 1 and 2) go together by hand (steps 2.3, 2.5) | joined by hand, no tool; strapped tight round the top band (never on the far face's latch, pins or tongue), a sheet of paper (0.1 mm) enters the seam nowhere | — | `[assumed]`. The pins' taper and the faces as drawn (finding T-0187); a face that stands proud would add to TH-J2c in every joint |
| TH-J2b | B-006: the snap latch (steps 2.3, 2.8 to 2.10) | clicks home, holds a firm pull without the key, parts with the 2 mm hex key alone; 20 of 20; no white mark or crack at the arm's root | — | `[assumed]`. The latch and its release are T-0187's call; no force is set because no force on a joint is known yet (the cart and cover act on bins, not on the joint) |
| TH-J2c | B-006: **base gap** g, latched minus strapped, read over two rods 10 pitches apart across the joint (steps 2.6, 2.11) | **≤ 0.30 mm**, at first and after 20 matings | — | `[computed from assumed: lanes/qa/joint_split_sweep.py]`. A base that sits off *with* its rack adds nothing along the wall; on four-column built walls calibration starts to stop above its no-joint rate at 0.35 mm a joint (2 of 24 against 1), and a wall as drawn never stops on it (the wall count refuses first, about 2.4 mm). A fail points at the catch: draw it in (C-588) |
| TH-J2d | B-006: **tooth spacing** s across the joint, strapped minus the mean of the two bases alone (step 2.6) | **within ±0.10 mm** | — | `[computed from assumed: the same script]`. Teeth off relative to their base add up along the wall: on four-column built walls calibration starts to stop above its no-joint rate at 0.15 mm a joint (2 of 24 against 1), 16 to 17 of 24 at ADR-0027's 0.45; on a wall as drawn at 0.75 (`test_calibration.py`). A fail does not condemn the joint: `max_offset` or a per-column offset (fw, T-0177) changes before a fourth column |
| TH-J2e | B-006: step across the seam in the trough floor (depth rod) and in the rack's tip line (a straight edge along the tips, a sheet of paper and the sheet folded once under it, since the 0.84 mm tip lands are too narrow for the depth rod) (step 2.7) | floor **≤ 0.20 mm**; the folded sheet (0.2 mm) enters on neither side of the tip line | — | `[assumed]`: T-0155's rail step; paper 0.1 mm a sheet `[assumed]`. On the tip line it is about 0.15 mm of backlash (2 × 0.20 × tan 20°), inside TH-J2h |
| TH-J2f | B-006: the printed rack: (a) a 1.75 mm rod sits in each of the ten gaps at each end (step 1.4); (b) the steel pinion rolled by hand across the joint (step 3.5) | (a) every gap; (b) 10 of 10 without catching or jumping | — | `[assumed]`. Roots (0.66 mm) print rounded and tips are 0.84 mm (finding T-0167): record only, unless a gap will not take a rod |
| TH-J2g | B-006: the seam saddle's leaf (steps 1.2, 1.3) | prints free, stands **≥ 1.0 mm** above the saddle (drawn 1.5); after 10 presses within 0.3 mm of its first height, no crack | — | `[assumed]`. T-0187 doubted its 10.5 mm one-sided overhang |
| TH-J2h | B-006 part C: backlash over each base and across the joint (step 4.1) | **0.20 to 0.70 mm** at every place | — | `[derived from assumed: ADR-0027 Amendment 1]`: the centre distance's tolerance range around the drawn 0.45 |
| TH-J2i | B-006: step between rail tops at the seam (step 3.4); between the top rail pieces' undersides, on the table and in the wall (steps 4.5, 4.8) | **≤ 0.20 mm**; the top rail goes on with no tool | — | `[assumed]`: T-0155, T-0166 |
| TH-J2j | B-006: Adafruit 5467 (S-051) in its seat: (a) seats dry and stays tipped (step 3.1); (b) each pin through one mated joint, at first and pins 1 and 6 over 20 matings; (c) halves stay seated (steps 3.2, 3.3) | (a) yes; (b) each **< 25 Ω**; (c) 20 of 20 | — | `[assumed]`: T-0071's 100 Ω for the loop, shared by the MVP wall's four mated joints (T-0187), a quarter each |
| TH-J2k | B-006: wall-end switch and the cap's striker leaf as T-0254 drew it (1.8 × 8 mm, 57 mm tall, pushed 51.05 mm up) (steps 3.6 to 3.9): (a) D2F lever force at the click; (b) that force ÷ the leaf's stiffness; (c) 20 pushes onto a 4 mm gauge, about the bend at the hard stop; (d) the leaf prints straight | (a) **≤ 25 g** (0.25 N); (b) **≤ 1.36 mm** (k 0.184 to 0.342 N/mm by design); (c) no crack, still straight; (d) its gap to the end wall at root and free end within **0.3 mm** of each other, no split layer | — | (a) `[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-09]` (T-0129, carried by T-0180); (b) the bend before the trip `[derived from assumed: finding T-0255]`; (c) 11.6 of 13.3 MPa across the layers at the stop `[derived from assumed]`; (d) `[assumed]`, asked by T-0191 |
| TH-J2l | B-006 part C: (a) `MEASURE_WALL` five times; (b) again after 1,000 passes across the joints at 1,000 mm/s² (steps 4.3, 4.4) | (a) right count 5 of 5, remainder spread ≤ 0.5 mm; (b) no error, within 0.5 mm of (a)'s mean, no visible tooth wear | — | `[assumed]`: 0.5 mm is `MEASURE_WALL`'s step (finding T-0180). The remainder's ±10 mm window (`REMAINDER_MM`) breaks at 2.39 mm a joint at four columns; B-006 records g + s against it |
| TH-J2m | B-006: the bought rail's slot, three figures at a sawn end (step 3.10) | mouth **5.9 to 6.3 mm**; depth **5.4 to 5.9 mm**; lip **≤ 2.0 mm** and ≤ depth − 3.5 | — | Mouth `[derived: snap_leg_strain()]`: 1.69 % of 1.74 at 5.9, 0.25 mm of barb left at 6.3. Depth `[derived from assumed: cover_sensor.py]`: the clip is 5.4 deep; 0.5 mm low leaves the weakest back reed 1.08 times its need, 0.7 low 1.00. Lip: `RAIL_LIP`, `SNAP_SHELF` |
| TH-J2n | B-006: the back reed's clip in that slot (step 3.11) | clicks, holds a light pull, pinches out by hand, **10 of 10**; no cracked, white or bent arm; the reed slides into its tunnel by finger | — | `[assumed]`: `RH_*`, `REED_FIT` (T-0308). In use it comes out only when a reed dies |
| TH-J2o | B-006: one S-084 plug joined, 60 mm of lead an end folded beside it (step 3.12): (a) at the housings, and the whole; (b) the folded lead alone where it passes behind one of the three bars | (a) **≤ 3.7 × 7.6 × 54 mm**; (b) **≤ 2.6 mm** thick | — | `[derived from CAD: bin_shell.py PLUG_POCKET, PLUG_BAR_T]`: the pocket is 4.0 × 8.0 × 55.0 mm and 2.8 deep behind a bar, less 0.3, 0.4, 1.0 and 0.2 for the print `[assumed]`. **Read before any joint frame is printed.** A miss of (a) changes the pocket or the post, of (b) the bars or the spare lead (T-0574) |
| TH-J2p | B-006 part C: the two-piece joint frame: (a) strut and its two M2 screws (step 4.6); (b) the snap under load (step 4.7) | (a) snug 3 times of 3; tab to rail 204.6 mm **within 0.5**; (b) **1.5 kg** on each rail end for a minute, no crack | — | `[assumed]`: (a) T-0252's fit, T-0332's thread; (b) twice the 0.72 kg one frame's snap carries (`section_check.py` "T-0332"), all on one end |
| TH-J2q | B-006 part C: the cart's way from the wall-end switch's click to the hard stop (step 4.9) | **0.94 to 2.8 mm** | — | `[derived from assumed: finding T-0330]`. Under it `MEASURE_WALL`, which needs 0.74, runs onto the stop; over it the lever carries more than 1.02 N at the stop |
| TH-J2r | B-006 part C: one post's plug apart, every cover on (step 4.10) | `cover_loop` reads **`PRESSED`**, 3 posts of 3 | — | `[derived: cable_runs.py plug_problems()]`. `RELEASED` means that column's covers are not seen: the machine is not run |
| TH-J2s | B-006 part C: column 2 open on the built wall, both struts off, **no tape** (step 4.11) | the rail stays up **1 min** by itself; pushed forward with a fingertip, each post's plate stays **≥ 4.0 mm** behind the bin (a 3 mm hex key passes behind a 1 mm ruler) | — (T-0509) | `[derived from assumed: lanes/mech/rail_open.py]`: 6.0 mm drawn, 5.0 left at three columns with every fit 0.15 mm looser than drawn, 4.4 at two. Under it a bin going straight up may catch the plate |
| TH-J2t | B-006: the printed rack's teeth: (a) after the pinion has rolled over them by hand (step 3.5); (b) after the track motor has slipped on the hard stop for about half a minute, some 1,070 times (step 4.12) | (a) no crack, white root, lean or chip; (b) the same, and `MEASURE_WALL` the same count **within 0.5 mm** of before | — (T-0515, T-0592) | `[derived from assumed: section_check.py "T-0515"]`: at most 43 MPa a blow with the root's corner counted, where printed PLA takes 40 once and about 16 a thousand times; the hard stop is the stiffest jam there is. A fail: a stronger tooth (cad, mech) before the end cap base is printed again |
| TH-J2u | B-006 part C: the first joint frame's plug pocket, before the other two are printed (step 4.13): (a) its three bars; (b) a 28 AWG wire behind each; (c) the joined plug with its folded lead | (a) **3 of 3** whole and straight without a brim, a 1.5 mm key passes at each free end; (b) **3 of 3** from the free end, by finger; (c) goes in between the two lower bars, and **nothing stands in front of the post** | — (T-0574) | `[derived from CAD: bin_shell.py plug_pocket()]`: 1.8 mm is drawn at a free end for a wire of 1.2; the mast passes 2 mm in front of the post. That 1.2 mm bars stand on the plate without a brim is `[assumed]`. A fail of (a): the frame again with a brim, then thicker bars (cad) |
| TH-J2v | B-003 (coupons TC-10, TC-11): one printed rack tooth with a weight hung on its tip (steps 26 to 34), two copies: (a) the steady push; (b) the force of the worst blow, **once and slowly** | (a) **4.0 kg for 10 min**; (b) **16.1 kg for 1 min**; after each no crack, white line or lean, and at most **0.10 mm** shorter over the tips | — (T-0599) | `[derived from assumed: cad/coupons/_rack_teeth.py, from section_check.py "T-0515"]`, held to B-003 by `cad/tests/test_rack_teeth.py`; the 0.10 mm is `[assumed]`. A fail of either, before the order: coarser teeth and another pinion (mech, cad). A pass says nothing about a thousand blows: that is TH-J2t |
| TH-V1 | A cover (ADR-0018): (a) pull to part one magnet pair through the drawn skin, read on a kitchen scale; (b) force to lift a lid plate off by its edge, one hand; (c) machine carried and tipped 15° with every cover on | (a) **at least 0.5 N a pair**; (b) **at most 15 N**; (c) no cover moves | — (ADR-0018 asks for one) | (a) A back cover needs 0.20 N from its two pairs when tipped 15°, so 0.10 N a pair is the edge (ADR-0018 "revisit" 3); 0.5 N is five times that, for the jolts of carrying `[assumed]`. Designed at 2.5 N a pair `[assumed: ADR-0018]`. (b) The lids are designed to lift at 8.6 N (a bin's), 12.1 N (the lift tower's) and 11.4 N (the end cap's) `[derived from assumed: lanes/cad/magnet_pull.py]`; 15 N (about 1.5 kg on a hand scale) is what one hand lifts by an edge without bracing `[assumed]`. (a) on a coupon carrying one pair (proposed for B-003's next print, `cad`); (b), (c) on the first build: B-007 steps 1.5 and 1.8 |
| TH-V2 | The cover loop (ADR-0018, ICD-02 section 6, B-002 steps 43 and 44): (a) each of the eight reeds with its own S-041 magnet at its own cover's place (five as a lid's, 3.0 mm from the reed's middle; three as a back cover's, 4.5 mm, over the end), the gap at which it opens as the magnet goes up and closes as it comes down; (b) closed at its seated gap plus 0.5 mm (1.6 mm a lid, 2.5 mm a back cover) with the magnet 1 mm off along and across; (c) the `cover` input reads open after a lift; (d) the loop's resistance through the eight reeds and the four mated S-051 joints, after each of 20 mates of each joint, and the input open for every joint parted | (a) every opening gap **≤ 14.6 mm** (lid) and **≤ 15.7 mm** (back cover), every closing gap ≥ 1.6 and ≥ 2.5 mm; an opening gap above its mark is not a build fault: the gaps go to `elec`, which re-places the magnet; (b) closed every time; (c) within about **0.5 s**; (d) **under 100 Ω** every reading, open for every joint and every reed `[assumed]` all | — (finding T-0178 asks for one) | (a) ICD-02 section 6 states that a cover lifted **15 mm** opens its reed (T-0283). On this bench, with one reed and its magnet alone, that holds if the opening gap is at most 14.6 mm at a lid's place and 15.7 mm at a back cover's; a 10 mm lift, which ICD-02 does not claim, would need 10.1 and 11.3 mm `[derived from verified and assumed: python3 lanes/elec/scripts/cover_sensor.py]`. The closing marks are the drawn gaps (1.1 mm: magnet face 0.9 in the lid, reed 0.2 under the landing face; 2.0 mm at a back cover) plus the 0.5 mm high that ICD-02's proof allows. The same model puts step 43's opening gap at 6.0 to 13.4 mm (lid) and 6.8 to 15.0 mm (back cover) with the reed's pull-in read through the maker's actuator, whose magnet is `[assumed]` to be at least 0.25 T, and at 12.5 to 16.3 and 13.9 to 18.3 mm with the class's 10 to 15 ampere-turns read directly `[derived from verified and assumed: finding T-0288]`. **So (a) may fail** on the second reading: then elec re-places the sensing magnet with the measured gaps. (b) holds in the model by 1.2 times or more over the strongest pull-in, at every blade span swept. (c) is ICD-02 section 6's bench row, "within 0.5 s of any cover lifting 15 mm". (d) 100 Ω is ICD-02's figure; the 4.7 kΩ pull-up `[assumed]` still reads low through far more, so the mark is about contacts going bad, not about the input. The real covers, raised 15 mm on the first build, are TH-F9 |
| TH-F1 | B-007 step 1.1: the drag of dried thread locker (S-088), as a weight on the key's arm | at most **20,000 g × mm** (M5), **6,000** (M3), **12,000** (M4) | — (T-0350 asked) | ADR-0016 Amendment 3 C7 and C8 tighten these screws to 0.20, 0.06 and 0.12 N m `[assumed]`; each mark is that torque ÷ 9.81, rounded down `[derived]`. Over it a "light pull" is used up by the film before the head clamps. Fail → the guide adds the drag (`docs`) |
| TH-F2 | B-007 step 1.2: the board's name on a Pi with nothing installed yet | shown | — (T-0461) | `[assumed]`: the kernel names a USB serial device without the machine's software. It proves card, firmware and cable while the base is open |
| TH-F3 | B-007 step 1.3: the lift's home switch slides with its wire round the ear | at A-12.12 and at A-14.9; the wire not flattened | — | `[assumed]`: a wire of 1.51 mm in 1.8. A-27.5 sets this switch by sliding it |
| TH-F4 | B-007 step 1.6: the third column's lid sensor, left without glue | flat after **10 of 10** lid lifts | — (C-2200) | `[assumed]`. A sensor that creeps out holds the lid up, or reads a lifted lid as closed |
| TH-F5 | B-007 step 1.7: the lift tower's lid against the first bin's; the cart through the seam | at most **1.1 mm** either way; only the cart's own click, 5 of 5 | — (T-0247) | `[derived from assumed: lanes/mech/lift_tolerance.py]`, the worst case the lead-ins are drawn for. Whether it is under the 0.54 mm TH-P16's second mark needs, `level_cal` says better |
| TH-F6 | B-007 step 2.1: column 2 opened and closed once | the rail stays up **10 min** with both struts off; both bins out and in; no other piece comes off | — (T-0462) | `[assumed]`. On the drawing the way is clear; what holds the rail is the lids beside the column (T-0509; TH-J2s tries that first); the tape only steadies the posts. It is the only way to the control board |
| TH-F7 | B-007 step 2.2: the places the manuals send a hand to | **yes, 7 of 7** | — (T-0300, T-0497, T-0467) | `[assumed]`: 70 mm of finger past an opening (ICD-02 section 7), a hand of 30 × 190 mm (T-0497) |
| TH-F8 | B-007 step 2.3: each axis moves 5 mm at `CHECK_MOTOR`'s current | smoothly, **3 of 3** | — (T-0448) | `[assumed]`: 0.40, 0.25 and 0.31 A. The direction is a setting, not a mark |
| TH-F9 | B-007 step 2.4: the real covers: `cover_loop` with each raised 15 mm, and with all closed | `PRESSED` **8 of 8**; `RELEASED` closed | — (T-0234, T-0178) | ICD-02 section 6 states 15 mm; TH-V2 reads the same reeds one by one on the bench, earlier. A miss stops the build: the machine would move with a cover open |
| TH-F10 | B-007 step 2.5: the lift's switch over the first pocket column on the bottom level, by hand | clicks before the coupler stiffens, **3 of 3** | — (T-0460, T-0464) | `[measured in CAD: lanes/mech/home_raise.py]` says the bridge is met in time. A miss stops the build: the lift would push the arm into the upper bin |
| TH-F11 | B-007 step 3.1: `HOME` with the cart half out of the tower on the bottom level | gives up within **40 s**; bin in its clips and whole; the manual's six steps end on Idle | — (T-0464, C-2102) | Klipper gives up after 22 s `[derived: finding T-0466]`; 40 leaves room for a stopwatch and the moves before `[assumed]`. 9 to 29 N on a printed bin `[derived from assumed]` has never been tried |
| TH-F12 | B-007 step 3.2: the wall's full calibration | finishes, in **20 min or less** | — (T-0525) | `[assumed]`: **for a wall of up to three columns**, the first build's, where the simulated job takes about 16 min; the other 4 are room for a real machine's pace. **A fourth column adds about 6 min** (about 22 in all), so the mark there is **26** `[computed from assumed: ICD-03 section 6 (b)]`. It is not the longest time a person is told, which also has to cover a roughly printed wall |
| TH-F13 | B-007 step 3.3: the largest pocket offset of the first calibration | **±2.3 mm** along X, **±1.9 mm** along Y | — (T-0247) | `[derived from assumed: lanes/mech/bin_placement.py]`: what a joined bin alone can be off, worst case; 1.05 and 0.68 root-sum-square. The firmware takes 3.0, which also has to hold the home switch and the base gaps |
| TH-F14 | B-007 step 3.4: 110 round trips of the cart at 200 mm/s and 1,000 mm/s² with the pump on, about 11 min | every command `ok`; `track_slips` unchanged; the 4 A fuse whole; a finger stays on its holder | — (T-0113, T-0161) | ADR-0019's fuse soak and the track's limits in one run: no rig has the track, or the load of three motors and a pump `[assumed]`: 11 min |
| TH-F15 | B-007 step 3.5: the 24 V pulled with a card carried | the card falls at once; the machine finds it or asks for it | — (T-0349, T-0381, T-0340) | A card lost without a word is a silent error (section 3). Stands for the USB cable too, whose ends cannot be reached |
| TH-F16 | B-007 step 3.6: the export read by Moxfield | every card, set and number right, **none refused** | — (T-0441, T-0449) | `[assumed]`: the columns come from another program's file |
| TH-F17 | B-007 step 4.4: the screws with thread locker after about 3,000 moves | bridge and root block have not turned, no gap, no screw moves under a light pull | — (T-0350) | `[assumed]`: the light torques of ADR-0016 C7 and C8 hold when the locker, not the clamping, resists the shaking |
| TH-F18 | B-007 step 3.7: the machine's own screen, as the Pi starts it | picture upright over the whole panel, no arrow, no text on top; **11 of 11** taps; **one touch wakes the dark panel, 5 of 5**; the app shown after **5 of 5** starts | — (T-0521) | `[assumed]`: CI has shown all this on a stand-in, with no panel, no touch and no backlight. A dark panel that one touch does not wake looks like a dead machine; the way out is a dimmed light, one number in `screen.py`. Five starts, because the 10 s the panel is given are a guess, and a miss leaves the screen dark until the next start. A miss stops nothing: the phone shows the same app |
| TH-F19 | B-007 step 3.8 (a): the lens position the camera's calibration found, against B-001 row A3's best, both heights allowed for | within **±0.10 dioptres** | — (T-0547 asked) | The lens is given 0.8 s before each picture `[assumed]`, and a slower one leaves the focus beside the sharpest place without a word. Harm starts at about 0.16: a held card's bow and the level's height take 0.34 of the ±0.5 that TH-R5 asks of the lens `[derived from assumed: ICD-06 section 1, "Focus"]`. It is no proof of a lens in time: B-001's pictures are 0.5 apart, so its best is known to about 0.13 to 0.25. Only a second calibration with a longer wait tells the two apart, and a miss asks for it |
| TH-E1 | The Pi's supply and the 24 V supply switched on in either order, and each alone (B-002 step 30; risk RK-20) | In both orders Klipper reports ready without anything being unplugged, and `HOME` runs. With only the Pi powered: pump, valve and motor stay off and nothing on the board is warm after 5 min. With only the board powered: outputs stay off | not set (ADR-0005 "check on the bench") | Whether the Pi back-powers the board's logic over USB is `[assumed]` harmless. The pass is "harmless, and it recovers by itself" |
| TH-E2 | What the screen adds to the wiring (ADR-0025, ICD-02 sections 3, 3a, 5), B-001 steps 17 to 20: (a) header pin 14 is a ground; (b) the screen on the 457 mm cable S-056; (c) the same with the lift motor running beside the cable; (d) the Pi's 5 V current with screen, browser, camera and recognition running | (a) under 1 Ω to pin 6 and to a USB shell; (b) picture, 10 of 10 taps, and one touch wakes the dark screen 5 of 5; (c) no blanking, flicker or stray taps, 10 of 10 taps, no `dsi`/`drm`/`touch` lines in `dmesg`; (d) peak **≤ 1.9 A** and `get_throttled` `0x0` | — (T-0146) | (a) the sensor's ground moved to pin 14 (T-0142); pin 14 as ground is the standard layout `[assumed]`. (b), (c) the maker gives no length for a cable away from the screen's back, and the bought cable's makers name only the older display `[assumed: T-0142]`. (d) 1.9 A is ICD-02 section 3a's budget with its burst allowance, of the supply's 3.0 A `[derived from partly assumed loads]`; it needs a USB-C current meter that records its peak: register row S-079 (Adafruit 6271, `bench only`, optional; without it (d) records only `get_throttled`) |
| TH-E3 | The controller's restart (B-002 step 52): from `FIRMWARE_RESTART` to `ready`, ten times from a running firmware and ten after an emergency stop | **≤ 30 s** every time; the state leaves its old word within **5 s** `[assumed]` | — (T-0184 asked) | Tyler stands at the machine after Stop now and waits for this. The twin assumes 5 s (`FIRMWARE_RESTART_S`). T-0184's service gave up after 30 s; since T-0349 it waits **120 s** a start, because Klipper itself looks for its board for up to 90 s, so 30 s now leaves a factor of four. The 5 s: the service takes an unchanged answer for the old one for 10 s (`RESTART_SEEN_POLLS`, 1.4 s at most in CI). Over 30 → `sim` takes the real figure, `app` says on the screen how long it takes; over 60 → `app` lengthens the wait; over 5 for the old word → `RESTART_SEEN_POLLS` grows |
| TH-E4 | A bin's printed floor over the standing track motor (B-002 step 53): S-047 at 0.4 A, 3 mm under the floor, boxed in, 30 min | the floor's underside **at most 15 °C over the room** at 30 min and once settled `[assumed]` | — (T-0179 asked for one at 45 °C) | PLA softens from about 55 °C `[assumed]`. The mark is a **rise**, because a bench is cooler than the worst room: 45 °C, `elec`'s proposal, reached in a 21 °C room would be 59 °C in the 35 °C room the design allows. 15 over 35 is 50 °C, TH-P15's line, 5 under PLA's softening. `elec`'s model gives the motor's **case** 11 °C at the worst enclosure (46 °C in that room, `lanes/elec/scripts/track_current.py`), and the floor should be cooler than the case. Over 15 → `hold_current` comes down to 0.3 A (6.7 °C in the model) after `mech` agrees to 9.2 N of holding force, or that bin's floor is printed in PETG |

B-004 is a measurement with no pass mark; its thickness reading resets TH-H1.

**What the shelf-joint coupon is and is not** (TH-J1a to c). The coupon is the end third of a bin, the softest part,
and reads about 1.26 times what a whole bin does, so its lines are stricter than the machine's by about 0.06 mm at
TH-J1a. The calipers' push biases TH-J1a towards passing by about 0.04 mm `[derived, rough: B-005]`. The two roughly
cancel, so the lines are adopted as written; a near miss is a second look by `mech`, not an automatic redesign.

**The base joint's two halves** (TH-J2c, TH-J2d). The twin applies one number a joint the worst way, as tooth
spacing (T-0177). `lanes/qa/joint_split_sweep.py` runs the same calibration with the error as a gap between bases
instead, so B-006 reads the two apart from the same teeth: latched against strapped gives the gap, strapped against
each base alone the tooth spacing. Run it with `--columns 3` for the three-column figures (tooth spacing 2 of 24 at
0.15 mm; base gap 2 of 24 at 0.30, from 0 with no joint error).

## 8. What each test can and cannot show

Upper limit on the true rate, with 95 % confidence, after seeing k events in n tries `[derived: §1]`:

| Seen | Rate is below | Enough for |
| --- | --- | --- |
| 0 in 100 | 3.0 % | A go-ahead (stage 1, B-001) |
| 0 in 500 | 0.60 % | Permission to build the MVP |
| 0 in 800 | 0.37 % | The same, a little firmer |
| 0 in 1,500 | 0.20 % | TH-R1a's and TH-R1b's CI mark, which is their 1-in-500 target |
| 1 in 3,000 | 0.16 % | — |
| 0 in 3,000 | 0.10 % | A tenth of the way to the silent-error target |
| 0 in 6,000 | 0.05 % | The stop target (1 in 2,000) |
| 0 in 30,000 | 0.01 % | The silent-error target (1 in 10,000) |

So passing B-002 says "nothing is badly wrong", and the MVP's own audited running is the real evidence.

MVP-level passes, proposed for the G4 packet (Tyler's gate; he decides what "works end to end" means):

| ID | Measurement | Pass |
| --- | --- | --- |
| TH-S1 | Three filing runs of 100 cards | each ≤ 30 min; at most 1 stop across the three |
| TH-S2 | Cards filed in those runs: wrong name or wrong printing reported as certain; `none`; `name_only` | ≤ 1 of 300; ≤ 15 of 300; recorded, with the true printing in the list every time |
| TH-S3 | Hand audit of every pocket against the catalog after the first 3,000 moves | 0 cards in a wrong place in a pocket not marked suspect |
| TH-S4 | Stops needing a person in those 3,000 moves | ≤ 3 (1.5 expected at the target) |
| TH-S5 | One first pull of a 60-card or 100-card deck, started and left | finished or reported within 10 h; every card not delivered is named |

## 9. Bench status words

The first line of every bench request ends `Status: <word>`. The blueprint panel reads that word and shows a part
as **proven** when it contains "pass" (`demo/build.py`). So the word is defined here, and "pass" may appear in a
`Status:` line only in the form `passed`.

| Word | Meaning | Who sets it |
| --- | --- | --- |
| `requested` | Written; not run, or not finished | The task that writes the request |
| `results in` | Tyler has filled in Results; nobody has compared them with the Record table yet | Tyler, or the session he tells |
| `passed` | **Every** row of the Record table that has a pass mark is met, in every stage of the request, and the numbers are in Results | The synthesizer or a human-assist session, never the worker whose design is being tested |
| `failed` | At least one row with a pass mark is missed, and the rework has not been re-run | Same |
| `measured` | For a request with no pass marks (B-004): the numbers are in | Same |

A request with stages (B-002) carries a second line, `Stages:`, saying where each stage stands in plain words
("stage 1 met its marks on 2026-12-20"). The `Status:` word stays `requested` until the last stage is in, so a
stage 1 result cannot turn the lift, mast and cart green. A "record only" row never fails a request.

## 10. Edits this page asked of other files

Made by T-0597: TH-F19 with B-007 step 3.8 (where the camera's calibration put the lens; the minutes it took and the room light are record only). No older pass mark moved.

Made by T-0599: TH-J2v with B-003 steps 26 to 34 (a rack tooth under a hung weight, before the pinion is ordered). TH-J2t did not move.

Made by T-0529: B-007 step 3.7 and TH-F18 (the machine's own screen); B-001 steps 13 to 18 start the browser with the machine's own program, without a desktop, on the real
app, and TH-E2 (b) asks that one touch wakes the screen. No older pass mark moved.

Made by T-0525: B-002 step 58 (a pile off its middle, in place of a cart that no rig can hold); B-007 step 1.9 (the strip that sets the beam square), a line
in step 3.4 (the track motor after a stall) and a count of stalls in step 4.3, all record only. TH-F12 says what a fourth column adds; its 20 min did not move.

Made by T-0515: TH-J2t with B-006 step 4.12 and a look at the teeth in step 3.5 (the printed rack when the track motor slips).

Made by T-0509: TH-J2s and B-006 step 4.11 (the top rail with both struts beside column 2 off); TH-F6's note says what holds the rail.

Made by T-0622: TH-T4 without the pump, from `lanes/qa/cycle_time.py` and held to it by check 7 of `release_checks.py`; TH-T2 and TH-P7's reasons after it; section 3 says what the twin's
clock leaves out. B-002 steps 12, 28 and 34 and the Record row. TH-T1, TH-T2 and TH-T3 keep their marks.

Made by T-0527: TH-H5 and B-002 step 11b use the test pocket with the lead-in (P-005), not the B-003 coupon, which has no slope; the step looks
at the outer peel post before it touches. No pass mark moved. ICD-03 section 6's row "on a 30° lead-in slope" still names the coupon → `fw`.

Made by T-0522: TH-P22 (0 of 40 touches at a pile's edge move a card), B-002 step 11c and its Record row are gone, a day after T-0488 made them. Since
T-0516 the calibration searches each wall from its top inward and never comes down on a pile, so they decided nothing. The number TH-P22 is not used
again. TH-H5, TH-C1, TH-F12, TH-J2d and B-006 quote the calibration as it runs now; no pass mark moved.

Made by T-0481: B-007 (the first build) and rows TH-F1 to TH-F17; TH-V1 (b) with the lids' drawn figures; TH-Y3 as the spread of any two
closings, here and in B-002; TH-P20 and TH-P21 with B-002 steps 56 and 57 (T-0372). Check 7 of `release_checks.py` holds B-007's computed marks.

Made by T-0471: TH-P16 in two marks from `lanes/qa/held_card_hang.py`, held to it by check 7 of `release_checks.py`; B-002 steps 10 and 38
(what is subtracted from what, curled cards ends down, done before the 500 cycles, what to change on a miss) and the Record line.
Since made by T-0482: the peel posts' set-back and spacing chosen for the hang as well as for doubles (`lanes/mech/peel_posts.py`).

Made by T-0239: rows TH-P19, TH-R7 to TH-R11, TH-E3, TH-E4; TH-H8 at 5.8 and 5.2 kg; TH-R5's A3 at 1.45 mm; TH-H7 on the plain nut; section 3's clock,
TH-T1, TH-T3 and TH-T5 on the machine as it is (T-0196). **B-003's three overhang readings (its steps 23 to 25) get no `TH-` row:** they are not
pass marks of a machine but settings, each written straight into `lanes/qa/overhang_scan.py` (`BRIDGE_MM`, `REACH_MM`, `LIMIT_DEG`), whose check
then says which printed piece needs supports. B-001: steps 7e and 21, Part B through a station calibration. B-002: steps 1, 4, 31, 36, 39, 41, 42 and 45 brought up to
what is drawn, steps 49 to 55 new. B-005: a `shelf_lower` printed before the hook slot still counts. B-006: step 4.5 lifts the joint by hand.
Proposed, not made, outside this lane: see `lanes/qa/findings/T-0239.md`.

Made by T-0411: B-002 steps 46 (the belt weighed, the note for its weight), 47 (the note under a known pull, TH-P18) and 48 (the clamp's 3 kg,
TH-P17); the head's own screws in its parts table; `pick_head` and `pick_head_mount` from one build, with a look at the clamp's ribs in the slicer.
Outside this lane, because `build_bom.py --check` fails a bench page that names a row the bench subset lacks: B-002 in `used_in` of S-070,
S-076, F-008 and F-009. Proposed, not made: the guide's belt step takes the bench's note once it is read → `docs`.

Made by T-0344: B-002 step 45 and its rows follow the bridge's settled grip (ADR-0016 Amendment 3 C7 item 9: wheels at x ±20, one M5 in the
plate's own hole, nothing drilled); step 39 (c) and TH-H8 read the lift's push at a stall.

Made by T-0288: TH-V2 and B-002 steps 43 and 44 follow ICD-02 section 6's 15 mm lift, each reed at its own cover's place;
TH-H6's mark restated on mech's 0.37 mm relief and the rig's 1.0 mm trip gap, and step 29b's ceiling is ICD-03's 12 mm/s;
TH-H5 on the calibration job that runs (T-0260); step 41's floor is a measured OP of 6.0; step 45 reads the bought cart
plate before it is drilled (it no longer is: T-0344); the head's supports named. Proposed, not made, outside this lane: a cart bridge that grips
the plate's real thickness → `mech`, `cad`.

Made by T-0277: B-002 and TH-E2 name the register rows that now exist (S-075 tap, F-010 tray nose, S-042 reed,
S-077 loop wire, S-079 meter); step 44 joins the machine's own S-051 pairs and reeds so they go into the machine
afterwards (bench tails unsoldered from the contacts; reed leads left whole and joined only in their last 20 mm,
which the machine's 60 mm cut removes); TH-V2's lift attributed (replaced by T-0288); step 43's 4.5 mm mark
tagged; setup P (b)'s 1,000 presses kept in stage 2 with the reason. Proposed, not made, outside this lane:
B-002 in `used_in` and the bench-subset mark for S-041, S-042, S-051 and F-010, and a 0.15 mm feeler in the owned
tools → `bom` (T-0266) and `docs`.

Made by T-0234: B-002 steps 41 (the switches sorted by where they trip), 42 (the home lever riding a seam), 43 and 44
(the cover loop, TH-V2), setup J's meter check at the jack, setup P's `^WALL_END`, plug-pulled reading and 1,000-press
count, step 29b's homing speed ceiling (12 mm/s since T-0249) and the machine's set-up under column 0's lid, step 31's 0.15 mm feeler (TH-Y4),
TH-H5 restated on T-0210's reachable-wall calibration; B-001's and B-002's parts named by their register rows (S-049,
S-050, S-078, S-079). Proposed, not made, outside this lane: a row for the reed, the M2 × 8 tray nose and the 28 AWG
loop wire (since made: S-042, F-010, S-077, with heat-shrink S-080; B-002 names them since T-0277), and the reeds,
magnets and contacts into the bench subset → `bom` (T-0266, still open); a 0.15 mm feeler in the guide's tools →
`docs`; the ride strip → `cad`; `cover_sensor.py`'s copy check (fails on `CONTACT_YZ`) → `elec`.

Made by T-0574: B-006 step 3.12 and TH-J2o tell the housings from the folded lead, step 4.13 and TH-J2u read the first frame's bars.

Made by T-0331: B-006 steps 3.10 to 3.12 and 4.5 to 4.10, and rows TH-J2m to TH-J2r.

Made by T-0230: B-006 (base joint) and rows TH-J2a to TH-J2l, with `lanes/qa/joint_split_sweep.py`. Proposed, not
made, outside this lane: the 1,000-pass script for part C (`fw`); the striker steps wait for T-0191's cap base
(`cad`); ICD-01 section 6 and the twin to carry the two halves apart (`mech` + `sim`, as T-0177 proposed).

Made by T-0161: B-002's stage 1 sensor (S-049 with S-050 in place of S-010), switch trip setting, tapping, steps 35
(TH-P15) and 36, the stage 2 board set-up J to P, steps 29b (TH-H6), 37 (TH-H7), 38 (TH-P16) and 39, and their Record
rows; B-001 part A for the stand as drawn (T-0061), its parts list's order (O-003) and its index (release
`index-20261204`); check 5 in `lanes/qa/release_checks.py` (`samples_tolerance` = TH-H1). Proposed, not made, outside
this lane: ICD-03 line 178 "step 29" → "step 29b" (`fw`, T-0210); the rig's Klipper config and cycle script (`fw`);
S-049 and S-050 into the bench subset and S-010 dropped, and rows for a surface thermometer and the stand's two
polarisers (`bom`); two coupon shapes for B-003's next print (`cad`, from finding T-0144).

Made by T-0146: B-001 Part C (steps 13 to 20), its Record rows for TH-R6 and TH-E2, and its "What Part C decides"
table; B-002 stage 2 step 40 (three readings of the bought rail, for ADR-0016 Amendment 2 and C-158). Proposed, not
made, outside this lane: S-043 and S-056 into the order's bench subset for B-001, and a register row for a USB-C
current meter → `bom` (since made: S-079, named in TH-E2 since T-0277); S-001's board follows TH-R6 → `bom`, `docs`.

Made by T-0113: B-002 steps 4, 11, 12, 29 and new steps 11b, 33 and 34, its Record tables, the head-geometry push,
and a travel check of stage 2 against the machine's own lift parts; B-001's TH-R2b cell (≤ 25 of 40). Proposed, not
made, outside this lane: `lanes/mech/section_check.py` line 183 compares with 0.1525 mm where TH-H1 is 0.15 mm
(ICD-05 section 3.6 uses 0.15) → `mech`; a magnet pair on B-003's next coupon for TH-V1 (a) → `cad`; the track's
speed and acceleration measured on the first build, before TH-S1 → `docs` (build guide) and `fw`.

Made by T-0090: B-001's and B-002's Record tables, steps and parts tables; ADR-0002 triggers 3 and 5. Still open,
outside this lane: **ICD-05 section 3.6** (the mismatch threshold is 0.15 mm, TH-H1); **ICD-01 section 5** (its note
"`qa` proposes ±0.25 and 1.0" can go: this page now agrees with it); **ADR-0016 step 23** (its pass "within 0.6 mm
in total" is the design target; the bench pass is ±0.7 mm, TH-Y1).
