---
id: T-0585
title: Check the tray switches' wire way for a pair with its label on, or name the place where the label must sit
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0551]
needs: none
outputs: [cad/parts/bin_shell.py, cad/tests/, lanes/cad/findings/T-0585.md]
claimed_by: R-20261231-1136-worker-T-0585
---

## Goal

Each tray switch's pair (`W21` to `W23`) gets a wire label about 50 mm from the switch in step 0.8, and is pulled into the input/output bin in step 19.5. The way was checked for a round 3.0 mm, not for a label. After this task it is known that the label goes where step 19.5 puts it, or the guide names a place where it does.

## Context

- `lanes/docs/findings/T-0551.md`, "The label's size once on": a labelled pair is about 4.2 x 2.7 mm over 25 mm `[derived from assumed]`
- `cad/parts/bin_shell.py`: `FISH_JOIN_D`, `fish_path()` and the check that sweeps it; ICD-02 section 7, the row of `W21` to `W23` (the lug shaft, the hollow, 14.4 x 8 mm under each web)
- `release/guide/ASSEMBLY.md` steps 0.6 to 0.8 and 19.3 to 19.6. The label stays near the switch: only the first part of the way has to pass it

## Acceptance criteria

- [ ] A check moves the labelled piece along the part of the way it travels at each of the three windows, bends included, with the label's stiffness taken as "does not bend" (25 mm straight); a planted label that is too large fails.
- [ ] If it does not pass, the cheapest of these is done and the finding says why: another distance from the switch in step 0.8, the label put on after step 19.5, or a wider way.
- [ ] If a printed piece changed, `release/print/print-plan.md` and the derived lists follow; if a guide step changed, no step is renumbered.
- [ ] `cad`, `demo`, `guide pages`, `release checks`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Another label product (bom). The label at the free ends: it goes on after the pull.

Created by R-20261231-0807-reviewer (2026-12-31) from the review of T-0551 (#825). It may change a printed piece and a guide step, so T-0570 and T-0572 wait for it.
