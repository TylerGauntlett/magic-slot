---
id: T-0280
title: Match a re-verify's readings to the pocket's cards as a whole, count wrong settles in the soak, and correct what the state machine document says is left
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [software/service/, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0280.md]
claimed_by: R-20261213-1537-worker-T-0280
---

## Goal

T-0241 (merged, #317) closed the reviewed tie: an exact reading now prefers an exact card over a `name_only` card whose best guess is wrong. Its review found the general case barely moved, and that the merged text says the opposite. After this task a settle is never silent and wrong in the physical soak, and the documents say what is measured.

## Context

- `lanes/app/findings/T-0241.md` (its first proposed task and its last judgment call), `software/service/pickplace.py` (`_passes`, `_known`, `_log_found`, `_settle`), `software/service/test_pickplace.py` (`soak(physical=True)`, `partner`), `software/service/soak_report.py` (fourth table), `software/service/STATE_MACHINE.md` sections 6 and 9, ICD-05 3.4
- What review measured `[reviewer's scratch script, 20 seeds, 50 % wrong guesses, not in the repo]`: counting a settle as wrong when its printing differs from the physical card's printing at the time that catalog card was created, the physical soak gives **1.15 wrong settles a run of 68.75 with T-0241, against 1.25 of 69.75 before it**; 0 at 0 % wrong guesses. Re-measure it; do not copy it.
- The likely mechanism, from reading: a `name_only` reading takes the exact card of its wrong best guess (score 0 against 1); the true copy, read exact next, finds no exact card in pass 1, and pass 2 settles the `name_only` card still in the pocket as the wrong printing.
- **False on `main` today:** `STATE_MACHINE.md` section 9 ("What is left is a different defect, not a settle… Nothing is settled wrongly") and the same sentence in finding T-0241; section 6 says "section 9's fourth table counts it" and that table has no such column.
- T-0281 also edits `pickplace.py`, `test_pickplace.py` and `STATE_MACHINE.md` (other functions): merge `main` first if it has merged.

## Acceptance criteria

- [ ] The soak's fourth table has a "wrong settles" column, measured by a function in the repo (not a scratch script), and a test that fails on today's `main` with the mechanism above reproduced in one pocket.
- [ ] A re-verify matches the pocket's readings to its cards as a whole at the floor (or another rule you choose and record), so that test passes and the physical soak shows 0 wrong settles across the seeds and wrong-guess rates the fourth table uses; duplicates, phantom missing and wrong pockets are reported beside T-0241's figures. If 0 cannot be reached, say what is left, with its count, and what would close it.
- [ ] `STATE_MACHINE.md` sections 6 and 9 and ICD-05 3.4 say what the code does and what the soak measures; the sentence above is corrected; ICD-05 has a change-log line.
- [ ] `soak_report.py` can run one table by name (the four tables take about 10 minutes each today).
- [ ] `pytest software` and `pytest simulation/e2e` pass; every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Offering an unsettled `name_only` card in the review queue with a printing pre-selected (app, proposed; after the review screen exists)
- The count and restart paths (T-0281)
