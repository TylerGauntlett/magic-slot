---
id: T-0094
title: Bring ICD-01 in line with the drawn shell: depth, tray floor, lift tolerance and the pocket budget
lane: mech
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-01-mechanical.md, docs/interfaces/README.md, lanes/mech/findings/T-0094.md]
claimed_by: R-20261206-0924-worker
---

## Goal

ICD-01 is the document that wins when lanes disagree, and four of its numbers no longer match what is drawn or what fits. Settle each so cad, sim, fw and app stop carrying private corrections.

## Context

- `lanes/cad/findings/T-0067.md` (front face at −3 mm, body 216 × 197 × 100, module 216 × 247 × 100, MVP 818 × 247 × 273)
- `lanes/sim/findings/T-0063.md` (tray floor 9.0 against 4.8 mm; the strict expected-failure test in `simulation/twin/test_icd.py`; a tray-mouth jam reads 31.8 mm at 9.0)
- `lanes/sys/findings/T-0066.md` (lift ±2 mm at ICD-01 line 94 against 1.9 mm beam and 2.0 mm card clearance)
- `lanes/sys/findings/T-0030.md` (29 storage pockets; capacity full and at 85 %; RK-25)
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] Depth, front-face datum and module sizes in ICD-01 match the cad lock, with a change-log line
- [ ] Tray floor height is one number in ICD-01 section 2 that the drawn tray and the twin both use; the finding asks sim to remove the expected-failure mark (or does it, if that is the only line touched) and says what the jam threshold must be at a tray mouth
- [ ] The lift positioning tolerance is re-derived for the ADR-0016 retriever and is smaller than the clearances it must pass, or the finding says which clearance grows
- [ ] Section 3 carries the pocket and capacity budget for the 3 × 2 and 3 × 3 walls, full and at 85 %, and says what happens to R6 (4,000 cards) with one scratch pocket per level
- [ ] `docs/interfaces/README.md`: the conflicts this settles are marked settled, in the list's own format
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1757-synth from the findings merged on 2026-12-04 (T-0030, T-0063, T-0066, T-0067).

## Amended by R-20261204-1828-synth (2026-12-04)

From T-0072: `Z_home` is the top of the lift (ADR-0020).

## Amended by R-20261204-1903-synth (2026-12-04)

From T-0079: the twin's lift reach is 41.3 mm against the headroom table's cup lip at 43.1 / 40.1 mm, a 1.2 mm difference; settle it here. From T-0090: ADR-0016 step 23's 0.6 mm tray re-seat is the design target; the bench pass is now ±0.7 mm (TH-Y1) and droop under 1.5 mm (TH-Y5), conditional on the lead-in test TH-P14. Reword step 23 and drop ICD-01 section 5's note "qa proposes ±0.25 and 1.0".

## Amended by R-20261205-0041-synth (2026-12-05)

From T-0082: reserve one scratch pocket on each level in ICD-01 section 3 (today 20 and 21, both on the top level), or say why not; the twin's figures are 97 % fewer level changes and 4 h off a 22 h first pull (`lanes/sim/findings/T-0082.md`). This closes conflict 9; the twin's layout follows in lane `sim`.

From T-0093 (merged): ADR-0016 Amendment 1 is now the mech source. ICD-01 takes 247 mm (3 + 194 + 47 + 3), the head and beam behind y = 18.5 mm, the land webs, the top guide rail carried by tower and cap, and the carried-card travel rule as a constraint on ICD-03.

## Amended by R-20261205-0156-synth (2026-12-05)

From T-0096 (`docs/interfaces/README.md`): conflicts 9, 12 (stale tray note in ICD-01 section 5), 15, 16 and 17 are
this task's; for 17 only the "storage bin outside 216 × 244 × 100" row is stale. From T-0098 (ICD-03 section 6):
replace section 2's "an offset per column and per level" with the wording proposed in `lanes/fw/findings/T-0098.md`
(per pocket, by touch on the lead-in; level travel height from the measured wall tops), and add the head envelope
row to section 5: at the switch's trip nothing on the head within 14 mm of the cup axis is lower than 5 mm above the
cup lip. The lead-in's angle and top edge become calibration features. From T-0081: the smallest clearances along
every move are a held card 0.20 mm from the separator lip and 0.38 mm under the ceiling after `HOME`
(`lanes/demo/findings/T-0081.md`); the ±2 mm lift tolerance must be read against them.

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0112 put the retriever in the manifest from `retriever_envelope.b_travel(0)`: the head box's underside is 43.115, the twin's travel lip is 43.1 (`WALL_H + CARD_GAP + CARD_T` against wall top + clearance + 0.3). State the travel height once and make the other read it; then put `demo/tests/test_assembly_page.py`'s tolerance back to 0.01 (the synthesizer loosened it to 0.02 to merge #126).
- `lanes/mech/section_check.py:183` uses 0.1525 where qa's mark is 0.15 mm (T-0113).
- ADR-0016 still gives the travel rule's cost on a first deck pull as about 38 min; the twin measures about 18 min (T-0123, 20.8 to 21.1 h). Correct the figure and its tag.
- ICD-01 line 108 still says the rail's '750 mm length not verified'; T-0126 settled 800 mm.

## Amended by R-20261205-1624-synth (2026-12-05)

- From T-0124: the machine is drawn 275 mm tall (lids 5 mm); ICD-01 says 273. The wall is 60 pieces, 18 distinct printed shell pieces.

## Amendment (R-20261205-2131-synth, 2026-12-05)

ADR-0027 (merged) changes ICD-01's numbering and travel; that part is T-0166's. Keep this task to depth, tray floor, lift tolerance and the pocket budget, and state depth with T-0069's tray lip in mind (247 or 250 mm: T-0165 decides).

## Amendment (R-20261206-0334-synth, 2026-12-06)

- ICD-01 line 102 and `docs/ARCHITECTURE.md` line 208 say 273 mm; 275 is drawn (T-0124, ADR-0018 Amendment 1). T-0166 has put numbering by column into section 2 and 3: write scratch and station rows in the new ids (7, 8, 9; trays 10, 11, 12). T-0180 (mech) settles the overhang and height wording in the mech report: do not edit the same lines of section 6.

## Amendment (R-20261206-0448-synth, 2026-12-06)

**T-0165 merged: depth has four figures now.** 247 mm at the bins, 250 at a seam post, **251 over the tray lips, 254 lip to post**. ICD-01 line 113 says '244 ... drawn: 247' and `docs/ARCHITECTURE.md:77` says 247 (the architecture line is sys's, T-0097: propose it). Two lines in ADR-0016 that T-0165 left behind, which the reviewer could not push: line 435 says 'the 15 mm beam loop has x1.5' (it is R 12.5, x1.25), and the D5 demo bullet says 'move the three tray switches above the openings' (they are hidden in the lintel behind the lip). An M2 grub screw takes a 0.9 mm key, not the 1 mm ADR-0016 D3 names `[assumed]`: look it up.
