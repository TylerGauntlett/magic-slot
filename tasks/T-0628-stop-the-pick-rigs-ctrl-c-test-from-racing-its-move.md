---
id: T-0628
title: Find out why Ctrl-C reached the pick rig's lift only after its move had ended, and make that test sure of its moment
lane: fw
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0596]
needs: none
outputs: [software/service/moonraker_live/pick_rig.py, lanes/fw/pick_cycles.py, lanes/fw/findings/T-0628.md]
claimed_by:
---

## Goal

`bench pages` was red once on a pull request that touches none of its scripts, and green on the re-run of the same commit. After this task
it is known whether the test or the script was late, and the one that was is put right.

## Context

- Actions run 53321163650, attempt 1 (2027-01-02, #917): `test_the_cycle_script[12-its-stops]` in `software/service/moonraker_live/pick_rig.py`
  sent SIGINT with a card on the way up and then found the lift at -101.0, the top of the move, where it asks for less. Everything else it
  checks was right: pump, valve and motor off, the script's words, Klipper in `shutdown`.
- `[54]` failed after it only because the first failure left Klipper in `shutdown`: one cause, two red tests.
- `lanes/fw/pick_cycles.py` (its signal handler and `emergency_stop`); `lanes/fw/findings/T-0596.md`.
- It matters beyond the test: a person's Ctrl-C has to stop the lift, not wait for the move. Look at the script first.
- A second case in the same file (added by R-20270102-1802-reviewer from `lanes/cad/findings/T-0619.md`): run 53308986626 read step 20's speed as 52.97 mm/s against
  50 ± 2, and seven later steps fell with it; the same inputs passed on the re-run. `top_speed()` takes its time from `time.monotonic()` in the test, not from Klipper's clock.
- A third user of `top_speed()` since T-0620: `joint_run` asks 200 ± 4 mm/s of the track by the same clock. It has not failed; mend it with the others (R-20270102-2048-reviewer).

## Acceptance criteria

- [ ] The finding says how long Ctrl-C takes to stop the lift in the script, over several tries in CI, and how long the move is from the height the test waits for to its top.
- [ ] If the script is late, it is mended. If the runner was, the test sends its signal at a moment with room to spare, or asks for the stop's delay with a stated limit; it still fails when Ctrl-C waits for the move to end, shown once by a planted fault. It is not skipped, retried or loosened.
- [ ] A failure in this test leaves Klipper ready for the next one, so that one cause is one red test.
- [ ] `bench pages` stays inside its 40 minutes; it and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).
- [ ] Step 20's speed is taken from Klipper's own clock (or the finding says why that is not possible), its limits are not widened, and a failed step leaves Klipper ready for the next.

## Out of scope

- What the cycle script does otherwise; the page B-002.

Created by R-20270102-1557-reviewer (2027-01-02) from the checks of #917. It holds nothing at the order point.
