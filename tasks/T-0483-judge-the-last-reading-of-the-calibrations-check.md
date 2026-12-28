---
id: T-0483
title: Stop the calibration at a pocket whose last reading is still too far from its bin's fit, and name it
lane: app
phase: F1
status: review
priority: 2
model: opus
depends_on: [T-0405]
needs: none
outputs: [simulation/twin/calibrate.py, docs/interfaces/ICD-03-motion.md, docs/interfaces/ICD-04-service-api.md, simulation/twin/test_calibration.py, simulation/twin/test_icd.py, software/service/test_jobs.py, lanes/sim/check_last_reading.py, lanes/app/findings/T-0483.md]
claimed_by: R-20261227-2339-worker-T-0483
---

## Goal

A calibration no longer accepts a pocket that is still far off after its third measuring. Today a damaged lead-in lets a pocket be up to 1.96 mm out without a word, against a placing budget of ±0.75 mm (ICD-01) `[computed from assumed]`.

## Context

- `lanes/sim/findings/T-0368.md`, "`Job.check`'s third reading" and Evidence: why it is a defect, and why the stop belongs at about 0.8 mm and not at 0.5 mm
- `simulation/twin/calibrate.py`, `Job.check` (inherited by `software/service/calibration.py`); `lanes/sim/check_last_reading.py` has the figures for each limit
- ICD-03 section 6 (b) step 5, "Check"; `test_icd.py`'s `test_a_pocket_off_its_bins_fit_is_measured_again_as_section_6b_says` holds the two together
- It waits on T-0405, which edits the same section of ICD-03

## Acceptance criteria

- [x] After the third reading the job stops when a pocket is farther from the others' fit than one named limit, and names the pocket that is farthest. The limit is chosen from a fresh run of `check_last_reading.py`; the finding gives the sound walls it stops and the worst pocket it still accepts.
- [x] ICD-03 section 6 (b) step 5, the docstring of `check` and `test_icd.py` say the same; ICD-03's "ready to freeze" mark is kept or withdrawn in the same pull request, with the reason in its change log.
- [x] The person sees which pocket and what to look for, in the words the service already uses for a pocket that stopped the calibration; if new words are needed, ICD-04 and the app have them.
- [x] A test plants a lead-in 2 mm off and shows the stop, failing first; a sound wall still calibrates.
- [x] `sim twin`, `service` and `sim e2e` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- `CHECK_MM`, the 0.5 mm at which a pocket is measured again; trays, which already stop when their readings disagree (T-0210).

Created by R-20261227-0657-reviewer (2026-12-27) from review of T-0368 (#645).

Note from R-20261227-1757-synthesizer (2026-12-27, C-2252): **G2's freeze of ICD-03 waits on this task**, as it does on T-0405 (in review, #663). Priority raised to 2 for that reason. Merge `main` first: T-0405 edits the same section 6 (b).
