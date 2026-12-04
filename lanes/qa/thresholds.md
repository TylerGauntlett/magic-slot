# Pass thresholds for bench tests and gates

Status: **Proposed, for acceptance at G1** (T-0020, 2026-12-04). G1 is an agent gate (ADR-0014): the synthesizer
accepts these on review, and Tyler can override any of them in `human/REVIEW.md`. Until a bench result exists every
threshold here is `[assumed]`: a number chosen with a reason, not a measurement.

This page is what F3's exit criterion points at ("bench results recorded and passing thresholds in
`lanes/qa/thresholds.md`"). It replaces the provisional thresholds in B-001, B-002 and B-003. Where a bench
request and this page disagree, this page wins until the bench request is updated (section 9 lists the edits).

Arithmetic: `python3 lanes/qa/thresholds_calc.py` prints every derived figure below (`--twin` adds the two
simulation tables; about two minutes). `[derived: §n]` means section n of that output.

## 1. The short version

- **Three kinds of failure, three budgets.** A *silent* error (the catalog is wrong and nothing noticed) is budgeted
  at 1 in 10,000 moves. A *stop* that needs a person is budgeted at 1 in 2,000 moves. A fault the machine *recovers
  from by itself* costs only time and is budgeted at 20 % on top of move time.
- **Time comes from Tyler's two statements** (Q-008): 100 cards filed in 30 minutes, and a first deck pull may run
  overnight. They give 18 s per filed card and 15 s per pocket-to-pocket move.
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
| Height-check false alarm settled by three more touches (2 s each `[assumed]`) | see TH-H2 | 4 to 361 touches | under 1 to 12 min |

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
| TH-P7 | Time from valve switch to grip threshold; time to vent | typical ≤ 1.0 s each; worst ≤ 2.0 s | ≤ 1.0 s | 2 s of the 8 s lift-rig cycle (TH-T4) |
| TH-P8 | Card condition after the runs: creases, edge damage, cup or post marks | none visible, on the 10 most-handled cards beside 10 untouched | none visible | Kept. A dug-through card is handled again and again |
| TH-P9 | Stage 1 hand rig, per post and lip variant, out of 100 | at least one variant with 0 doubles and 0 drops | same | Kept. A go-ahead for stage 2, not a rate (0 in 100 shows below 3 %) |
| TH-P10 | Head force at the switch click; at full plunger travel (step 18) | 30 to 80 g; ≤ 150 g | same | Kept: the spring and switch doing what the head geometry predicts |
| TH-P11 | Lift sink with motors off at 0.8 kg: 1 min, 10 min, after rapping (step 19) | ≤ 0.5 mm in every case | same | Kept, with a condition: 0.5 mm is 1.6 cards, so the lift **must re-home before any height check** after its motor has been off (impact on `fw`) |
| TH-P12 | Lift after an emergency stop (step 20) | holds every time | same | Kept |
| TH-P13 | Spread of 30 releases, each way (step 21) | ≤ 0.5 mm (max − min) | same | Kept: a third of the ±0.75 mm placing budget |
| TH-P14 | Cards landing flat at 1.0, 1.5 and 2.0 mm offset, each direction (step 22) | 20 of 20 | same | Kept as a geometry check. 20 of 20 shows a jam rate below 14 % only; the real jam rate is counted in TH-S4 |

**Roller-feeder triggers (ADR-0002), restated.** After two rounds of post, lip and vacuum changes, over a 500-cycle
run: (1) any miss of TH-P1; (2) more than 10 doubles; (3) more than 5 picks failing after three attempts; (4) any
miss of TH-P8; (5) touch repeatability worse than 0.050 mm standard deviation (TH-H2). Between a bench pass and a
trigger (for example 3 picks failing after three attempts) the answer is rework of the head, not a change of concept.

## 5. Thresholds: the stack-height check

| ID | Measurement | Pass | Was | Why this number |
| --- | --- | --- | --- | --- |
| TH-H1 | Height difference that counts as a mismatch (ICD-05 section 3.6) | **0.15 mm**: the change between two touches of a pocket differs from the change the catalogued moves predict by more than half a card | not set | Half of 0.3048 mm puts a false alarm and a missed card at the same distance. Compare touch with touch, never with count × thickness (finding T-0041). Re-set to half of B-004's measured thickness when it reports |
| TH-H2 | Touch repeatability: standard deviation of 50 touches on one stack, cup empty, and again with one card on the cup | **≤ 0.030 mm** pass. 0.030 to 0.050 mm: pass only with a three-touch confirm of every alarm. Above 0.050 mm: fail | max − min ≤ 0.20 mm | See table below. A 0.20 mm range over 50 touches is a standard deviation near 0.044 mm `[derived: §5]`, which would raise about 27 false alarms per deck pull |
| TH-H3 | Step in touch height between one card and two cards on the cup, set down on the same stack | between 0.20 and 0.40 mm in 20 of 20 pairs | not measured | Decides whether a double is caught before the card is released, which is what makes TH-P2's 2 % affordable. The bellows may absorb the step; that is contact physics the twin assumes away |

What TH-H2 buys, for one first deck pull (3,860 checks) `[derived: §5]`:

| Touch sd (mm) | False alarms | With three-touch confirm: false suspects | Extra touches | A real one-card error missed at both ends |
| --- | --- | --- | --- | --- |
| 0.020 | 0.0003 | none | none | 1 in 10¹⁵ |
| 0.025 | 0.06 | none | none | 1 in 10¹⁰ |
| **0.030** | **1.3** | **none** | **4** | **3 in 10⁸** |
| 0.040 | 27 | 0.002 | 82 | 1 in 80,000 |
| 0.050 | 120 | 0.16 | 361 | 1 in 4,200 |
| 0.080 | 687 | 30 | 2,061 | 1 in 130 |

The confirm columns treat touches as independent. A stack that settles or a curled card that springs is not, which
is why the plain pass stays at 0.030 mm and the band above it is conditional. In the twin, at the threshold fault
rates, no wrong pocket went unmarked at any touch noise up to 0.05 mm in 20 runs `[derived: §7]`.

## 6. Thresholds: recognition (B-001, and T-0058 in CI)

| ID | Measurement | Pass | Was | Why this number |
| --- | --- | --- | --- | --- |
| TH-R1 | Confident and wrong (B2) | B-001: 0 of 100. T-0058: 0 in at least 1,500 real images under expected conditions. Target: 1 in 500 filed cards | 0 of 100 | A silent error at intake, and intake is the only time a card is identified (C-07). 1 in 500 is about 5 wrong entries in 2,600 cards, each fixable in the app once seen. 0 of 100 shows only below 3 %; 0 of 1,500 shows below 0.2 % `[derived: §1, §6]` |
| TH-R2 | Sent to review (B3) | B-001 mixed deck: ≤ 10 of 100, and ≤ 2 of its 40 ordinary recent cards. Target: 5 % of filed cards | ≤ 10 of 100 | Tyler's time: 10 % is 2.5 min of review per 100 filed, 65 min for 2,600; 5 % halves it `[derived: §6]`. The B-001 deck is 60 % awkward cards on purpose, so its limit is looser than the target |
| TH-R3 | Confident and exact printing right (B1) | ≥ 90 of 100 | "≥ 95, counting only confident answers" | The old wording could not be met together with B3 (10 to review leaves at most 90). It now follows from TH-R1 and TH-R2 |
| TH-R4 | Seconds per picture (A7); seconds per card for recognition on the Pi 4 (B5) | picture ≤ 2 s mean; recognition ≤ 3 s mean, ≤ 6 s slowest | ≤ 2 s; ≤ 3 s mean | 5 s of the 18 s per filed card |
| TH-R5 | Picture quality A1 to A6 (field, detail, focus, focus range, glare, evenness) | as written in B-001 | same | Kept. They are design checks on the station, not rates |

## 7. Thresholds: time, trays, printed fit

| ID | Measurement | Pass | Was | Why this number |
| --- | --- | --- | --- | --- |
| TH-T1 | Filing 100 cards, start to finish, nobody touching it, retries included | ≤ 30 min | — | Tyler's number (Q-008) |
| TH-T2 | Mechanical filing cycle (feed → photo station → pocket → back), mean, without picture and recognition time | ≤ 13 s | "record only" | 18 − 2 − 3 |
| TH-T3 | Pocket-to-pocket move, mean over a job; slowest | ≤ 15 s; ≤ 30 s | "record only"; 12 s planning figure | 8.0 h for a first deck pull, leaving 2 h of the 10 for recovery |
| TH-T4 | B-002 lift-rig cycle (touch, grip, lift, lower, vent, lift; no sideways travel) | typical ≤ 8 s; worst ≤ 12 s | "record only" | Leaves 5 s of TH-T2 for travel out and back |
| TH-T5 | First deck pull; repeat deck; one card, mean | ≤ 10 h; ≤ 40 min; ≤ 15 min | — | Follow from TH-T3 plus the 20 % recovery budget |
| TH-Y1 | Tray re-seating along its slide: position after closing, 30 open-and-close cycles, empty and with 100 cards | within ±0.25 mm of the first | — (inbox, ADR-0015 addendum 2) | A third of the ±0.75 mm placing budget. Cheap to relax: the lead-in is tested to 2.0 mm (TH-P14) |
| TH-Y2 | Tray sideways play when seated | within ±0.25 mm | — | Same budget |
| TH-Y3 | Tray floor height after re-seating | within ±0.5 mm | — | Loose on purpose: the pile changes whenever a tray is opened, so the service must take a new height baseline after every "seated" signal (impact on T-0059) |
| TH-Y4 | Seated switch | never reads seated with the tray 0.5 mm or more out | — | A tray left ajar is outside TH-Y1 and must stop the job |
| TH-Y5 | Front-edge droop, fully out, 100 cards on it | ≤ 1.0 mm, and it closes without being lifted | — | Must not foul the bin below (ADR-0015) |
| TH-Y6 | 100 pick-and-place cycles on a tray pocket, tray opened and closed every 10 | the limits of TH-P1 to TH-P6, scaled | — | The tray is a pocket that moves |
| TH-C1 | B-003 coupon: 100 mm lengths | within ±0.20 mm | same | Kept. 0.2 % over a 216 mm bin is 0.43 mm, already over half the placing budget, so pocket positions should be calibrated per bin, not taken from CAD (impact on `fw`, `mech`) |
| TH-C2 | B-003: the specification pocket takes one card flat and a stack of 15 | as written | same | Kept |

B-004 is a measurement with no pass mark; its thickness reading resets TH-H1.

## 8. What each test can and cannot show

Upper limit on the true rate, with 95 % confidence, after seeing k events in n tries `[derived: §1]`:

| Seen | Rate is below | Enough for |
| --- | --- | --- |
| 0 in 100 | 3.0 % | A go-ahead (stage 1, B-001) |
| 0 in 500 | 0.60 % | Permission to build the MVP |
| 0 in 800 | 0.37 % | The same, a little firmer |
| 0 in 1,500 | 0.20 % | TH-R1's target |
| 1 in 3,000 | 0.16 % | — |
| 0 in 3,000 | 0.10 % | A tenth of the way to the silent-error target |
| 0 in 6,000 | 0.05 % | The stop target (1 in 2,000) |
| 0 in 30,000 | 0.01 % | The silent-error target (1 in 10,000) |

So passing B-002 says "nothing is badly wrong", and the MVP's own audited running is the real evidence.

MVP-level passes, proposed for the G4 packet (Tyler's gate; he decides what "works end to end" means):

| ID | Measurement | Pass |
| --- | --- | --- |
| TH-S1 | Three filing runs of 100 cards | each ≤ 30 min; at most 1 stop across the three |
| TH-S2 | Cards filed in those runs: confident and wrong; sent to review | ≤ 1 of 300; ≤ 30 of 300 |
| TH-S3 | Hand audit of every pocket against the catalog after the first 3,000 moves | 0 cards in a wrong place in a pocket not marked suspect |
| TH-S4 | Stops needing a person in those 3,000 moves | ≤ 3 (1.5 expected at the target) |
| TH-S5 | One first pull of a 60-card or 100-card deck, started and left | finished or reported within 10 h; every card not delivered is named |

## 9. Edits this page asks of other lanes' files

Not made here (they are outside this task's outputs); each is one line in a bench request.

- **B-002 Record table**: replace thresholds by TH-P1 to TH-P14 and TH-T4; change "picks failing after one retry"
  to "after three attempts" and add a first-try-miss count; replace the touch-height row by TH-H2 (standard
  deviation, cup empty and with a card).
- **B-002 new steps**: TH-H3 (20 touches with one card and 20 with two on the cup); the same 10 cards picked 200
  times each for TH-P8 (also asked by finding T-0002); TH-Y1 to TH-Y6 once a tray exists (T-0064, T-0065).
- **B-001 Record table**: B1 becomes TH-R3; B3 gains the ordinary-card limit; B5 gains the 6 s slowest.
- **ADR-0002**: trigger 3 "after one retry" → "after three attempts"; trigger 5 "±0.10 mm" → "0.050 mm standard deviation".
- **ICD-05 section 3.6**: the mismatch threshold is 0.15 mm (TH-H1).
