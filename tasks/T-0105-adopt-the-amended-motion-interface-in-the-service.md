---
id: T-0105
title: Adopt the amended motion interface in the service's motion adapter
lane: app
phase: F1
status: claimed
priority: 1
depends_on: [T-0104]
needs: none
outputs: [software/service/, lanes/app/findings/T-0105.md]
claimed_by: R-20261205-0923-worker
---

## Goal

The service matches motion errors by names that ICD-03 no longer has, assumes positive heights, and does not know the machine parks and releases its motors after ten idle minutes. Bring the adapter and the state machine in line.

## Context

- `docs/interfaces/ICD-03-motion.md` section 3 (a refusal, a Klipper message, a shutdown)
- `lanes/fw/findings/T-0072.md` (Impacts: app)
- `software/service/STATE_MACHINE.md`
- `lanes/app/LANE.md`, `lanes/app/INBOX.md`

## Acceptance criteria

- [ ] The adapter finds the `E_` name inside the message text; `E_NO_TOUCH` and `E_HOME_FAILED` are gone from the service
- [ ] Heights from `TOUCH` are handled with zero at the top; the height table and the double-pick repair still pass their tests
- [ ] A job that starts after an idle park sends `HOME` first, with a test
- [ ] The model check against ICD-05 still passes
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1828-synth from the findings merged on 2026-12-04.

## Amended by R-20261205-0802-synth (2026-12-05)

- From T-0104: read `twin.last_probe_z` (ICD-03's raw Z) and catch `KlipperError` (`.message` carries Klipper's text). A second `TOUCH` with the head down is legal, so use it instead of `lift()` between the two touches. A pulled-out tray now reads 1.8 mm below its floor `[assumed]` instead of raising: confirm no path relies on the exception. `HOME` ends on the top level.
- T-0109 merged in the same run: ICD-03 now has `TOUCH EXPECT=`, the trip height is read from `_CC.touch_z` (not `probe.last_probe_position`; `STATE_MACHINE.md:32` is stale), and after any probe error everything answers `E_NOT_HOMED` until `HOME`. Adopt the read and the `HOME`-after-error path now. **Do not send `EXPECT` yet**: the twin does not model it (T-0140) and its fast approach is unguarded against a lodged card (T-0137).
