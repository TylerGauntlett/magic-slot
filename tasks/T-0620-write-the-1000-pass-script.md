---
id: T-0620
title: Write the 1,000-pass script of B-006 step 4.4, and run a short version of it in the workflow bench pages
lane: fw
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0595, T-0596]
needs: none
outputs: [human/bench/B-006-base-joint.md, software/service/moonraker_live/pick_rig.py, .github/workflows/bench-pages.yml, lanes/fw/findings/T-0620.md]
claimed_by: R-20270102-1802-worker-T-0620
---

## Goal

B-006 step 4.4 runs the cart across the joints 1,000 times, and the script it asks for does not exist, so the page tells a person to skip the step and pass mark TH-J2l (b) cannot be read.
After this task the page has the script, says how it is started and stopped, and CI has run a short version of it.

## Context

- `human/bench/B-006-base-joint.md`: "How to send Klipper a command", steps 4.3 and 4.4, and the `OPEN` line at the top of chapter 4; `lanes/qa/thresholds.md` row TH-J2l
- `software/service/moonraker_live/pick_rig.py`: `JOINT_STEPS`, `JOINT_SKIPPED`, `five_counts`; `lanes/qa/findings/T-0595.md`
- `human/bench/B-007-first-build.md` step 3.4: a shell loop over `GOTO_POCKET`; T-0596's cycle script, for how it logs and stops

## Acceptance criteria

- [ ] The script homes, runs the cart across every joint of the wall at travel speed and 1,000 mm/s², the number of passes a setting (1,000 by default), ends with `MEASURE_WALL`, and stops safely on an error of Klipper's and on Ctrl-C. The page says about how long it takes.
- [ ] `bench pages` starts it as the page says with a few passes, held to what the board did, and one planted fault is noticed; `JOINT_SKIPPED` is empty; the job stays inside its 40 minutes (about 29 are used before T-0596).
- [ ] Step 4.4 no longer says to skip it, and the page's `OPEN` for the script is gone. No pass mark changes.
- [ ] `board` and `bench pages` green. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- What the teeth look like after 1,000 passes: B-006 reads that on the real machine.

Created by R-20270102-0122-reviewer (2027-01-02) from the review of T-0595 (#895).

Note (R-20270102-0548-reviewer, 2027-01-02, review of T-0596): `bench pages` now takes about 33 of its 40 minutes. B-006's steps already run last, on a Klipper of their own
(`machine` in `pick_rig.py`), so give them a second job of the workflow beside B-002's, and do not raise the limit; the two together must still run every test. `lanes/fw/pick_cycles.py` is the model for logging and stopping.
