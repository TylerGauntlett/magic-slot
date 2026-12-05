---
id: T-0137
title: Guard the fast approach of TOUCH EXPECT against a lodged card, and make TOUCH SAMPLES=n usable
lane: fw
phase: F1
status: review
priority: 1
model: opus
depends_on: [T-0109]
needs: none
outputs: [simulation/klipper/config/machine.cfg, docs/interfaces/ICD-03-motion.md, simulation/twin/, simulation/klipper/, software/service/test_pickplace.py, lanes/fw/findings/T-0137.md]
claimed_by: R-20261205-1824-worker-fw
---

## Goal

T-0104 found that `samples_tolerance: 0.05` refuses `TOUCH SAMPLES=3` 21 % of the time at 0.030 mm touch noise and 58 % at 0.050 mm (reproduced in review), the band where qa wants the three-sample touch as the cure. Klipper also averages the samples while TH-H2 asks for the median. ICD-03's Verification row is stale too (it says 97 twin tests and five `E_` names; the twin has 244 and six, the service 80).

**Added on merging T-0109 (same run):** `TOUCH EXPECT=` approaches at 50 mm/s with the switch ignored until 3.0 mm above the expected top (`G1 Z{ fast }` in `machine.cfg`). A card lodged in the pocket mouth, or a held card stopped on a blocked mouth, sits far above the expected stack and would be struck at full speed; the twin models exactly those jams. ICD-03 makes "never lower than the truth" the service's duty, but a jam is not a service error, and the random test never offers an expectation more than 2.95 mm low. Guard it before `app` adopts `EXPECT`.

## Context

- `lanes/fw/findings/T-0109.md`; `sync/runs/R-20261205-0802-synth.md` (review of #117, problem 1)
- `lanes/sim/findings/T-0104.md` (Impacts → fw, the refusal table)
- `lanes/qa/thresholds.md` (TH-H2, section 5)
- `docs/interfaces/ICD-03-motion.md` sections 1, 3 and Verification; `simulation/twin/params.py` (`SAMPLES_TOLERANCE_MM`)

## Acceptance criteria

- [ ] The fast part of `TOUCH EXPECT=` cannot strike an obstacle above the expected top at more than the slow touch speed: probed all the way at a speed the switch and plunger survive `[assumed]`, or split at the mouth height, or another guard, chosen as a judgment call with its cost in seconds per touch; a CI test with a lodged card proves it
- [ ] ICD-03 no longer lists `E_REACH_LIMIT` on a row that cannot raise it; `test_held_card_reach_limit_is_the_cads` skips properly under pytest
- [ ] `samples_result` and `samples_tolerance` chosen so a three-sample touch is refused under 1 % of the time at 0.050 mm sd `[derived from assumed]`, shown with the twin's soak; the alternative (no tolerance, the service judges) as a judgment call
- [ ] ICD-03 section 1 and its Verification row state the new behaviour and the current test counts; the twin's constant follows in the same pull request and `sim twin`, `sim-klipper` and `service` pass
- [ ] What TH-H2 should now say, proposed to `qa` in the finding
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0802-synth from finding T-0104.

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0113 restated the pass marks: ICD-03 line 178 still gives TH-H4's middle band as '0.05 to 0.10 mm' (now 0.06); correct it with the Verification counts.
- TH-H2's band is now 'a three-sample touch, valid only after this task'. Review's arithmetic: under 1 % refusal at 0.050 mm noise needs a samples tolerance of about 0.15 mm (retries 1) or 0.21 mm (none), which is at or above TH-H1's 0.15 mm. Choose the tolerance and retries knowing that, and say what it means for TH-H1.
- `human/bench/B-002-pick-rig.md` step 11 says `PROBE_ACCURACY SPEED=10`. The reviewer recalls Klipper's parameter is `PROBE_SPEED` and that an unknown parameter is silently ignored (not checked against source). Check it under real Klipper in CI and correct the step if so; do not change the request's `Status:`.

## Amendment (R-20261205-1809-synth, 2026-12-05)

**Rework. Start a fresh branch from `origin/task/T-0137` (pull request #142, closed) and merge `main` into it; do not redo the work.** A fresh reviewer found every criterion above met on that branch (twin 302 + 2 xfail, service 93, macros 20, real Klipper v0.14.0 clean, refusal 0.732 % computed and 25 of 4,000 in the twin). It could not merge for two reasons, which are this rework's whole scope:

- [ ] **The twin follows the two-step touch, in the same pull request** (you may edit `simulation/twin/` and the one service test named below; say so in the finding). The branch predates T-0140 and T-0141. Merged onto `main`, `simulation/twin/twin.py` conflicts (the `touch` docstring), and then `simulation/twin/movetime.py:144` fails with `KeyError: 'touch_margin'`: T-0140's twin reads `touch_margin` from `machine.cfg` and models the plain fast move (`crash_mm`, `fast_crash`), which this change removes. Also depending on that model: `simulation/twin/test_icd.py:186-189`, `test_icd03_commands.py:318-319`, `times.py:194`, `TIMES.md:63`, `README.md:68`, and `software/service/test_pickplace.py:1165-1184` (T-0149's lodged-card test asserts `crash_mm > 20`). The twin charges the rise between samples at 50 mm/s where Klipper uses 5 mm/s (`lift_speed` defaults to the probe speed): fix it or set `[probe] lift_speed` explicitly.
- [ ] **The 2 mm rise after the finding probe is capped at travel height** (`machine.cfg` about lines 307-310; the head-down back-off already is), with a test: the reviewer put an obstacle 0.5 mm under travel height and `TOUCH` raised a ceiling crash; at 1.0 mm it ended 1 mm above travel height unflagged.
- [ ] After merging `main`: `sim twin` (328 on `main` today), the service suite (110) and the macro checks pass; ICD-03's Verification counts are restated from that run.
- [ ] Stale text the change leaves, fixed or listed in the finding for the owning lane: `lanes/qa/thresholds.md:211-214` (`touch_margin` paragraph), `software/service/pickplace.py:206-207` ("fast approach is unguarded"), `software/service/STATE_MACHINE.md:62`. The finding's halt overrun is 0.0012 mm, not 0.002.
