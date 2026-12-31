---
id: T-0591
title: Fold the Pi's 28 AWG jumper wires in three as well, or say on the maker's word why in half is enough
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0581]
needs: none
outputs: [docs/decisions/ADR-0019-wiring-and-protection.md, release/guide/ASSEMBLY.md, human/bench/B-002-pick-rig.md, lanes/elec/findings/T-0591.md]
claimed_by: R-20261231-1136-worker-T-0591
---

## Goal

T-0581 has the cover loop's wire (S-077, 7 strands, 0.089 mm²) folded in three in its lever connector, because in half it is 0.18 mm², under the 0.2 mm² the maker gives for solid and stranded wire. The Pi's jumper wires (S-065, 7 × 36 AWG) have
the same copper and still go in folded in half, in step 6.2. After this task the same wire goes in the same way everywhere, or the ADR says why not.

## Context

- `lanes/elec/findings/T-0581.md`: Evidence (row "221-412") and Proposed next tasks; ADR-0019 decision 3, the table and the last paragraph under it
- `release/guide/ASSEMBLY.md` step 6.2 (eighteen ends: twelve of S-055, 26 AWG, and six of S-065) and every step that puts one of the six jumper ends into a connector; step 6.11 (the wording for "in three")
- B-002 step 36 (c), its record row and the half of it that is there for the jumpers

## Acceptance criteria

- [ ] ADR-0019 decision 3's table has a row for S-065 with its area, strip length and fold; the paragraph under it says the same.
- [ ] Step 6.2 says for each of the two kinds of wire how much to strip and how to fold it, in its title, Way round, Do, Check and Picture alike, and no other step contradicts it ("as in step 6.2"). No step is renumbered.
- [ ] B-002 step 36 (c) tries what the guide says; a pull that no longer decides anything goes out.
- [ ] `elec cables`, `guide pages`, `release checks` and `board` pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The 26 AWG leads (S-055): in half they are 0.26 mm². The cover loop's wires (T-0581).

Created by R-20261231-0952-reviewer (2026-12-31) from the review of T-0581 (#819).
