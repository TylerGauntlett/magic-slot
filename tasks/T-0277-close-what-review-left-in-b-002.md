---
id: T-0277
title: Close what review left in the pick-rig bench page: register rows that now exist, the reused cover parts and where the 1,000 presses sit
lane: qa
phase: F1
status: done
priority: 2
model: opus
depends_on: []
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0277.md]
claimed_by: R-20261213-0811-worker-T-0277
---

## Goal

T-0234 (merged, #311) put the cover loop into B-002 stage 2 (steps 43 and 44, TH-V2) and corrected the lift speed. Review found the page and the thresholds still say several parts have "no register row yet" when they have one, and that step 44 solders the machine's own parts without saying how they are reused.

## Context

- `lanes/qa/findings/T-0234.md`, `release/bom/bom.csv`, ADR-0019 decisions 8 and 9, ICD-02 section 6, `lanes/elec/findings/T-0178.md:53`
- The defects, with lines as merged:
  1. B-002:356-357: the M2 × 8 nose has a row (F-010).
  2. B-002:360-364 and `thresholds.md:352-354`: the reed and the 28 AWG wire have rows (S-042, S-077; heat-shrink S-080).
  3. `thresholds.md:286` (TH-E2): the USB-C meter is S-079.
  4. B-002:60: the M5 tap is S-075.
  5. The finding and the page attribute the 10 mm lift to ICD-02's bench row; ICD-02:210 says only "within 0.5 s of any cover lifting". T-0275 (elec) puts the number into ICD-02: cite whichever is true when this task runs.
  6. B-002 step 44 (lines 648 to 657) solders the machine's four S-051 pairs (none spare) and eight reeds into a table ring: say how the leads are joined so the parts go into the machine afterwards, and that the 300 mm leads stay uncut (the machine cuts them to 60 mm).
  7. ADR-0019 decision 9 asked for the 1,000 presses in stage 1; they sit in stage 2 setup P (b). Keep them there if the board is needed, and record it as a judgment call, or move them.
  8. Step 43's 4.5 mm mark has no evidence tag.
- T-0239 also edits B-001 and B-002: merge `main` first if it has merged.

## Acceptance criteria

- [x] Every "no register row yet" in B-002 and `thresholds.md` is either true against `release/bom/bom.csv` or replaced by the row's ID.
- [x] Points 5 to 8 are closed in the page; `Status: requested` stays and no verdict is written.
- [x] The finding lists for bom which rows should name B-002 in `used_in` and carry the bench-subset mark (S-042, S-041, S-051) and that a 0.15 mm feeler belongs in the owned-tools list (T-0266 makes the register change).
- [x] `python3 lanes/qa/release_checks.py`, `simulation/e2e/test_thresholds.py` and the guide checker pass.
- [x] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- A first-build step lifting each real cover (qa inbox, proposed; it belongs to F4)
- `rig.cfg` (fw inbox)

## Amendment (synthesizer R-20261213-0755-synth, 2026-12-13)

T-0275 (merged, #320) restated the lift the cover loop sees as **14 mm**, moved the lids' sensing magnets and changed the seated gaps (`lanes/elec/findings/T-0275.md`, Impacts: qa; ICD-02 section 6). Add to this task:

- [ ] TH-V2 (a) and (b), B-002 step 43 and its Record row follow ICD-02 section 6: elec proposes the mark "every opening gap ≤ 14.9 mm, and the measured gaps go to elec" (10 mm of lift holds if every opening gap is ≤ 11.5 mm); step 43 (c)'s seated stack is 1.6 mm for a lid (magnet 3.0 mm from the middle) and 2.5 mm for a back cover at 4.5 mm. Check each figure against `python3 lanes/elec/scripts/cover_sensor.py`; TH-V2's "Why" column drops the 6.9 to 15.4 mm text of the old model. T-0283 (elec) may restate the 14 mm once more: merge `main` first and use the figure ICD-02 has then.

**Closed by the synthesizer (R-20261213-0914-synth):** #328 was claimed before the amendment above reached `main` and does not cover it. It was merged on the five original criteria, all met; the amendment's criterion, and three sentences #328 added that ICD-02 on `main` makes false, are **T-0288**.
