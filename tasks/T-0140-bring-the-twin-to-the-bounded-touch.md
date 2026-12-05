---
id: T-0140
title: Bring the twin to the bounded two-speed touch and make the interface test read parameters
lane: sim
phase: F1
status: review
priority: 1
model: opus
depends_on: []
needs: none
outputs: [simulation/twin/twin.py, simulation/twin/movetime.py, simulation/twin/params.py, simulation/twin/test_icd.py, simulation/twin/test_icd03_commands.py, simulation/twin/TIMES.md, simulation/twin/README.md, lanes/sim/findings/T-0140.md]
claimed_by: R-20261205-1545-worker
---

## Goal

T-0109 changed `TOUCH` in ICD-03 and the firmware on the same day T-0104 brought the twin up to ICD-03, so the twin is behind again while `sim twin` stays green: `test_icd.py` compares command and error names only. Close the gap and make that kind of drift fail CI.

## Context

- `lanes/fw/findings/T-0109.md` (the proposal to sim: `touch(expect=)`, two-speed `touch_s`, bounds)
- `docs/interfaces/ICD-03-motion.md` sections 1, 3 and 5 as merged; `simulation/klipper/config/machine.cfg` (`TOUCH`)
- `sync/runs/R-20261205-0802-synth.md` (review of #117: the list of gaps)
- `lanes/sim/findings/T-0104.md`, `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`
- T-0137 (fw) may change the fast approach again: read its state first and build on what has merged

## Acceptance criteria

- [x] `Twin.touch()` takes `expect`; a bad `EXPECT` raises `E_BAD_PARAMETER`; "No trigger" when the surface is more than the slow limit below `EXPECT`; without `EXPECT` the probe stops 2.0 mm under the level's empty floor, not at `Z_MIN_MM`; margins read from `machine.cfg` or held equal to it by a test
- [x] After any probe error every command but `HOME` answers `E_NOT_HOMED`, as ICD-03 now says
- [x] The twin models a fast approach meeting a lodged card or a blocked mouth, so the service's tests can show what happens
- [x] `movetime.touch_s` is two-speed; `TIMES.md` re-run and the filing and deck-pull times against the two speeds Tyler accepted restated `[derived from assumed]`
- [x] `last_probe_z` documented as ICD-03 names it (`_CC.touch_z`)
- [x] `test_icd.py` reads `TOUCH`'s parameters (and each command's) from ICD-03 section 1 and fails when the twin lacks one; `FIRMWARE_ONLY_ERRORS` is kept only for names the twin truly cannot raise, each with its reason
- [x] `pytest simulation/twin software/service` passes; the `demo` workflow passes (CI renders the pictures)
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The service's use of `EXPECT` (T-0105, app). Anything another lane owns: propose it in the finding.

Created by R-20261205-0802-synth from the review of T-0109 (#117).

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0105 (merged) no longer uses `touch()`'s return value and tests the lock after a probe error only against a stand-in (`probe_errors_lock`) with an injected `SAMPLES` error: when the twin does this itself, delete the stand-in and re-run the service's tests against the twin. `triggered_prior` needs a behaviour test.
- Regenerate `TIMES.md` with the two-speed touch as configured and add the slowest move; it still calls the fast approach 'not something the firmware does today' (T-0113's review). T-0123 already moved filing to 23.2 s a card and the first deck pull to 21.1 h.
