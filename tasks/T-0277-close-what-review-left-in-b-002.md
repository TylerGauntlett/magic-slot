---
id: T-0277
title: Close what review left in the pick-rig bench page: register rows that now exist, the reused cover parts and where the 1,000 presses sit
lane: qa
phase: F1
status: claimed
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

- [ ] Every "no register row yet" in B-002 and `thresholds.md` is either true against `release/bom/bom.csv` or replaced by the row's ID.
- [ ] Points 5 to 8 are closed in the page; `Status: requested` stays and no verdict is written.
- [ ] The finding lists for bom which rows should name B-002 in `used_in` and carry the bench-subset mark (S-042, S-041, S-051) and that a 0.15 mm feeler belongs in the owned-tools list (T-0266 makes the register change).
- [ ] `python3 lanes/qa/release_checks.py`, `simulation/e2e/test_thresholds.py` and the guide checker pass.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- A first-build step lifting each real cover (qa inbox, proposed; it belongs to F4)
- `rig.cfg` (fw inbox)
