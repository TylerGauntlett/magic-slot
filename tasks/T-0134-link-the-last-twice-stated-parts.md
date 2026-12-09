---
id: T-0134
title: State the cable loops once, give drawn parts their register IDs, and correct the demo report's counts
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [demo/components.json, demo/blueprint.json, demo/cad_positions.json, cad/bought/, demo/tests/, lanes/demo/RECORD.md, lanes/demo/findings/T-0134.md]
claimed_by: R-20261209-1450-worker-T-0134
---

## Goal

The review of T-0110 found the cable chains still stated twice: `w-loop-track` and `w-loop-mast` in `demo/components.json` sit up to 80 mm from cad's `base_umbilical` and `mast_umbilical`, unlinked and unlisted. ADR-0023 line OP-5 needs `stated_twice` empty and OP-4 needs every drawn bought part tied to a register row. The demo report also disagrees with itself after three merges.

## Context

- `sync/runs/R-20261205-0802-synth.md` (reviews of #110 and #114)
- `lanes/demo/findings/T-0110.md`, `lanes/bom/findings/T-0086.md` (Impacts → demo), `lanes/demo/findings/T-0127.md`
- `docs/decisions/ADR-0023-one-order-at-the-order-point.md` (OP-4, OP-5)

## Acceptance criteria

- [ ] `w-loop-track`, `w-loop-mast` and `w-loop-beam` take their place from cad's boxes, or each difference is listed under Conflicts; `stated_twice` says what is left and why
- [ ] `bom_id`s: both rails and the mast name the bar they are cut from (S-023; `cad/bought/__init__.py` agrees with the register), the chain loops S-039 (and its exclusion is dropped), the tray and home switches S-015; drawn counts against bought counts (switches, springs, motors) are listed in the finding for `bom`
- [ ] The rail model's tags say what they are: a generic 2020 V-slot section from two makers' drawings, not the bar in the register; "Nothing is recalled" in ADR-0026 is corrected or made true
- [ ] The shaft-turn page test asserts non-zero travel for Y and Z, and each shaft has a stated direction of rotation
- [ ] `lanes/demo/RECORD.md` agrees with itself and the page: 28 designed against 31 placed from cad, 18 conflicts, three placeholders in the path; "adding a screen" is no longer under "would need re-approval" (O-2)
- [ ] Whether a part placed by an `[assumed]` envelope may be called `designed` while cad's manifest calls it `placeholder`: decided as a judgment call and applied
- [ ] `demo/build.py --check` and the `demo` workflow pass
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0802-synth from the reviews of T-0110 (#110) and T-0127 (#114), finding T-0086.

## Amended by R-20261205-1516-synth (2026-12-05)

- From T-0111's review: `lanes/demo/findings/T-0111.md` says the four tubes cite 'the register row's own page'; three cite smcpneumatics TU0425G4-153 while S-011's row is Motion TU0425G4-20 (same series, different SKU): make the inventory cite what the register buys. Bring `[derived from assumed]` and `[measured: this session]` into the report's count, or rename the second: CLAUDE.md keeps `measured` for bench results (also raised on T-0123 and T-0112). The switch envelopes lead with `[verified]` from a page giving 6 mm but are drawn 6.5 mm: one or the other.
- No register row exists for the GT2 pulleys, idlers and belts the inventory now marks `[assumed]` (bom: T-0102).

## Amendment (R-20261209-0523-synth, 2026-12-09)

- From T-0102 and T-0143: relink the drawn parts to their new register rows: track motor S-047, reach motor S-048, vacuum sensor S-049, pinion S-044, reach rail S-045, beam S-046, pulley S-052, idlers S-053, follower bearings S-054; drop the stale tray springs. `cad/bought` still gives all three motors `bom_id` S-026 (say so to cad in Impacts if you cannot change it).
