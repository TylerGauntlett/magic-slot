---
id: T-0113
title: Correct three pass marks that cannot work as written, and bring the qa report up to date
lane: qa
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [lanes/qa/thresholds.md, lanes/qa/thresholds_calc.py, human/bench/B-002-pick-rig.md, lanes/qa/RECORD.md, lanes/qa/findings/T-0113.md]
claimed_by: R-20261205-0931-worker
---

## Goal

Review of T-0090 found two new pass marks that a good machine would fail by chance, and the qa report (merged the same hour, written before T-0090) now describes thresholds that no longer exist.

## Context

- `lanes/qa/findings/T-0090.md`, `lanes/qa/findings/T-0039.md`
- **TH-H4** (B-002 step 29): one touch after each of ten homes, pass at spread ≤ 0.05 mm. Touch noise alone at TH-H2's passing 0.030 mm gives an expected ten-reading spread near 0.09 mm (3.08 × sd, the page's own factor), so a perfect home reads as a fail
- **TH-R2b**: "≤ 20 of 40 ordinary cards" sits at the CI mean (50.4 %); a 40-card sample exceeds it about 46 % of the time by chance
- B-002 stage 2's table says S-020, S-023, S-026 and F-001 were "allocated in ADR-0012"; ADR-0012 says the next free number is S-019. They come from the old B-002, finding T-0022 and the bom report
- Minor: `thresholds.md` gives 388 and 188 as shares of the 605 `name_only` cards (T-0073 counts them against 618 review items); line 240 still says "TH-R1's target"; the head-geometry push omits 0.07 N of spring travel
- Stale in `lanes/qa/RECORD.md`: the key-marks table (TH-R1, TH-R2, TH-Y1 ±0.25, TH-H2), "three rows out of step", "do not run B-001 or B-002 from the requests as they are", the run-lock row (T-0078 merged), "82 twin tests" (80 pass, 2 fail on `main` until T-0104), the pointer to `thresholds.md` section 9 (now 10), the stage 2 list (lacks TH-H4, TH-E1, TH-Y7)
- `lanes/qa/LANE.md`, `lanes/qa/INBOX.md`

## Acceptance criteria

- [ ] TH-H4 is stated so that a head passing TH-H2 and a perfect home pass it (average several touches per home, or a mark net of touch noise), with the arithmetic in `thresholds_calc.py`; B-002 step 29 matches
- [ ] TH-R2b's 40-card mark is record-only or set where a sample at the CI rate passes at least 19 times in 20, with the arithmetic shown
- [ ] The provenance line and the three minor items are corrected
- [ ] `lanes/qa/RECORD.md` agrees with `thresholds.md` and the bench requests on `main`; the status note at its top is removed; it stays at Proposed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1903-synth from the findings merged on 2026-12-04.

## Amended by R-20261205-0041-synth (2026-12-05)

From T-0082: restate **TH-T1** (100 cards filed in 30 min) and **TH-T3** (15 s a move, mean) against the twin's clock (`simulation/twin/TIMES.md`): on the configured limits filing takes 32 to 41 min at 85 % full and a card move 21.0 s, all `[assumed]`. Do not loosen a mark Tyler set (30 min, overnight). Say which change meets each (a two-speed touch, T-0109, gives 23 to 32 min; with a scratch pocket per level a first pull is 8.6 h) and add to B-002 stage 2's Record rows the four numbers that decide it: the touch speed that still meets TH-H2, the real speed and acceleration of track and lift, and the time for vacuum to build. Added criterion:

- [ ] TH-T1 and TH-T3 each name the configuration that meets them on the twin's clock, or are marked "not met on assumed limits" with the bench step that settles it

## Amended by R-20261205-0156-synth (2026-12-05)

From T-0098 (`lanes/fw/findings/T-0098.md`): add to B-002 stage 2 a touch-repeatability step **on a 30° lead-in
slope** and the switch's give there on both sides, touching a B-003 coupon pocket; name the calibration's break
value (about 0.07 mm sd on the slope) in `thresholds.md`; TH-C1's "calibrate per bin" becomes "measure every
pocket"; TH-H4's middle band now has a remedy (ICD-03 section 6, item a). From T-0077: no tube in the register
states a vacuum rating; B-002 stage 1's leak-down step should name the tube used. From T-0081: `HOME` leaves
0.38 mm under the ceiling once the switch has tripped; T-0129 (fw) works out the over-travel budget and proposes the
threshold and bench step to you.

From T-0095 (`human/bench/B-005-shelf-joint.md`, merged during this run): adopt or change the proposed TH-J1a (back edge full under 0.30 mm), TH-J1b (rear row empty to full under 0.10 mm) and TH-J1c (after seven days, back edge under 0.50 mm and the same 0.10 mm swing). The coupon is the end third of a bin and reads about 1.26 times a whole bin; the calipers' push biases TH-J1a toward passing by about 0.04 mm `[derived, rough]`.

## Amended by R-20261205-0802-synth (2026-12-05)

- TH-H2: restate the 0.030 to 0.050 mm band against what the firmware does with `SAMPLES` (finding T-0104; T-0137 changes the firmware). The second-touch arithmetic is in section 5, not "section 9".
- ADR-0023: bench pass is the first exit of F4, not G3. Fix `thresholds.md` line 8, `lanes/qa/RECORD.md` lines 70 and 162, and the decision 3 gate table; the report still says the twin defaults to the open wall.
- B-002 stage 2 now lists the machine's own parts (200 mm screw, 240 mm column; C-142): check each stage 2 step against about 150 mm of travel and say what the 400 mm fallback screw (S-022) needs.
- The service uses TH-H1's 0.15 mm (ICD-05 3.6); `lanes/mech/section_check.py:183` still uses 0.1525.
- From T-0109: TH-H2 now also sets `TOUCH`'s fast margin (3.0 mm `[assumed]`; about 0.2 s per touch per mm).

## Amended by R-20261205-0916-synth (2026-12-05)

- ADR-0018 (T-0070) proposes a cover pass mark (a cover stays on, and lifts with one hand: 15 N is untagged) and a cup-press step for B-002: adopt or reword them.
