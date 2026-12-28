---
id: T-0480
title: Let the motor check say what the setup guide says after the 24 V plug was out, and run the reader's own commands in CI
lane: fw
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [release/firmware/check-motors.py, release/firmware/install.sh, .github/workflows/fw-pi-install.yml, lanes/fw/findings/T-0480.md]
claimed_by: R-20261228-2052-worker-T-0480
---

## Goal

Script and guide say the same thing. `SETUP.md` chapter 4 (T-0355) tells the reader that after the 24 V plug was out the firmware comes back only with `sudo systemctl restart klipper`, and that the lift tower's lid stays on for every slide of the mast. `check-motors.py` still says "Plug the 24 V in and type the command again", which fails until Klipper is restarted, and does not mention the lid.

## Context

- `lanes/qa/findings/T-0355.md`: the step table's rows for chapter 4, and "Proposed next tasks" (the two fw lines)
- `release/firmware/check-motors.py`: `grep -n "Plug the 24 V in"` (two places, answers 3 and 4); `release/guide/SETUP.md` chapter 4's introduction and steps 4.2 to 4.4
- `release/firmware/install.sh`'s last line names `HOME` from the app, on a machine whose service does not start before the motor check (T-0448)
- ICD-01 section 5, "The lift's stop in the tower" (why the lid stays on)

## Acceptance criteria

- [ ] After a stop that asked for the 24 V plug to be pulled, `check-motors.py` either restarts Klipper itself when it finds the board gone, or tells the reader the one command to type; the finding says which and why. Its own tests cover the path.
- [ ] `check-motors.py` says when the tower's lid comes off and goes back on, in the words `SETUP.md` chapter 4 uses; no text of the script and no step of the guide disagree (a test reads both, or the finding says why not).
- [ ] `install.sh`'s last line no longer sends a new machine to `HOME` before the motor check; `SETUP.md`'s table of install stops still matches (`guide pages`).
- [ ] `fw-pi-install` runs the `grep` commands of `SETUP.md` steps 4.2 to 4.4 as copied from the guide, and fails when one finds nothing on a good install.
- [ ] If a word of `SETUP.md` has to change, the guide pin goes behind (OP-10): say so in the finding; do not publish a new guide release here.
- [ ] `fw-pi-install`, `guide pages`, `release checks` and `board` pass. Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- `CHECK_MOTOR` itself and ICD-03 (T-0405 edits it). Assembly chapters 9 and 10 (docs).

Created by R-20261227-0530-synthesizer (2026-12-27) from the review note of T-0355 (#635): two fw proposals merged into one task.
