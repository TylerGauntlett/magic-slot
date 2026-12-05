---
id: T-0093
title: Decide what carries an upper level, and bring ADR-0016 to the drawn shell
lane: mech
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/section_check.py, lanes/mech/RECORD.md, lanes/mech/findings/T-0093.md]
claimed_by: R-20261204-1925-worker
---

## Goal

Drawing the shell (T-0067) showed that an upper bin can be supported only along its front 19 mm, because the retriever sweeps everything behind: cad drew a 16 mm lintel and three wedge clips, a shelf. The lids, which carry the top guide rail, rest on that same shelf and on the 3 mm back panels. Decide whether this stays, and make ADR-0016 say what was drawn.

## Context

- `lanes/cad/findings/T-0067.md` (sag 0.36 mm full, 0.71 mm with creep, 0.23 mm empty to full, all `[assumed]`-derived; the alternatives)
- `cad/parts/bin_shell.py` (`verify()`), `lanes/cad/RECORD.md`
- `docs/decisions/ADR-0016-bin-module-mechanics.md` (244 mm at lines 27, 84, 171, 184; "sides open over the full depth")
- `human/bench/` (B-005, the shelf joint, is written by T-0095)
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] A decision with reasons: shelf as drawn, or posts on the pocket lands plus a rule that the track moves only with the head over the back row, or another answer; the cost to firmware, twin and filing time of any travel rule is stated
- [ ] The load path of the top guide rail (mast side loads through lids, lintel and back panels) is checked by hand calculation or a sweep across plausible PLA stiffness and creep, and the value that would break it is named
- [ ] ADR-0016 carries a dated amendment: outside depth 247 mm (3 + 194 + 47 + 3), the 16 mm front lintel, head and beam behind y = 18.5 mm, no tray push tab, the input/output bin on the top level
- [ ] `lanes/mech/section_check.py` re-derives the new figures and passes; `lanes/mech/RECORD.md` is corrected where it says 244 mm, with its status left at Proposed
- [ ] If the decision changes what the machine looks like or does, the twin parameters or `demo/` change in the same PR, or the finding names the sim task that must
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1757-synth from the findings merged on 2026-12-04 (T-0067).

## Amended by R-20261204-1903-synth (2026-12-04)

From T-0106 (writing the assembly steps): (1) an upper bin tips backward until its three clips are in, so one person must hold it with one hand and clip with the other, three times; whatever carries the upper level should let a bin stand by itself before it is fastened. (2) **Lids**: as drawn, five loose lid plates hang on the top guide rail by eight snaps with 0.8 mm barbs, the rail's centre is 15 mm from the back edge, and the mast's follower must enter the rail's slot as it comes down. The guide cannot say how to turn that over or lower it. Decide: a joint between lid pieces, or rail on the mast first and lids pressed on from above. Chapter 12 of `release/guide/ASSEMBLY.md` stops at an `OPEN` for it. (3) A bottom bin rests on its base only forward of 128 mm and is not fastened to it (read from the CAD source, not built).
