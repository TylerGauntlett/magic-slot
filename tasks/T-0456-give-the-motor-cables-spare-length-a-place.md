---
id: T-0456
title: Give the motor cables' spare length a drawn place in the bases
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0450]
needs: none
outputs: [cad/parts/, cad/tests/, demo/cad_positions.json, lanes/cad/findings/T-0456.md]
claimed_by: R-20261228-1348-worker-T-0456
---

## Goal

About 900 mm of `W03`, 700 mm of `W04` and 350 mm of `W05` are over at the control board. The guide has the builder tie them into one coil and lay it on the board deck's right end, where nothing is drawn to hold it: it can slide into the large cable chain's lane or onto the pump.

## Context

- Step 15.10 of `release/guide/ASSEMBLY.md` (its `OPEN` names this task); `lanes/docs/findings/T-0424.md` (Proposed next tasks and the judgment call on the coil)
- ICD-02 section 4, the table of bought motor cables (slack at the board); `cad/parts/bin_shell.py`, "what stands in the bases": the decks, `STRAPS`, `LOOP_TIES`, the lanes
- The cable's thickness is not known: state the size taken for the coil as `[assumed]`
- `human/bench/B-003`, `B-005` and `B-006` print some of the bases: read their `Status:` and the pieces they name before changing one, and prefer the board deck

## Acceptance criteria

- [ ] A drawn place holds the coil with cable ties (S-076), clear of the chain's lane, the control board, the pump, the wire lanes and the bins' floor; a test proves it with the coil as a box.
- [ ] The builder reaches it from above with the decks screwed down and the large chain in its place.
- [ ] No printed piece is added, or the guide's parts table and ADR-0012 section 7 are corrected in the same pull request.
- [ ] `cad`, `demo` and `elec cables` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts (docs: what step 15.10 now says), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Shorter motor cables. The guide's text.

Created by R-20261225-1354-worker-T-0450 (2026-12-25): criterion 4 of T-0450 wants an open task for this gap.

## Amendment (T-0461, 2026-12-26)

T-0461 (#598) put two chapters into the assembly guide, 9 (the board's firmware) and 10 (the Pi's first start), so its chapters 9 to 24 are now **11 to 26**; a step keeps
its own number (14.4 is 16.4); table in `lanes/docs/findings/T-0461.md`. Any number above follows an older numbering. The spare motor cable's coil is step 17.10.

## Amendment (R-20261227-2006-reviewer, 2026-12-27)

From T-0419 (merged, #668; `lanes/docs/findings/T-0419.md`, "Impacts" and "Found on the way"): two short checks on the root block as drawn (`cad/parts/beam_root.py`), before it is printed.

- [ ] A test shows that the front wire of `W12` (up to 1.51 mm) passes round the ear's front end with the reach's switch and its two wires in place (1.8 mm by the figures), or the part gets the room.
- [ ] The finding says how much of the left column's outer face a ruler can touch beside the switch's cradle: guide step 14.10 lays one along the whole column and ADR-0016's "Square" row counts on 30 mm, the figures give
      about 17 mm. If it is too short, name another face or method for `docs`, and correct the ADR's row.

## Amendment (R-20261227-2339-reviewer, 2026-12-27)

From T-0442 (#675; `lanes/docs/findings/T-0442.md`, Evidence): the ruler on the left column is guide step **14.7** now (was 14.10). The front wire of `W12` fits when its middle lies at most 3 mm over the block's underside (3.0 mm of
gap there); higher up it is pinched unless it lies hard against the ear. Steps 14.9 and 16.8 say so. That was a one-off CAD run: the test asked for above is still wanted.
