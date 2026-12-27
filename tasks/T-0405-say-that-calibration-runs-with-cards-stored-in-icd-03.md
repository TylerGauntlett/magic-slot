---
id: T-0405
title: Say in ICD-03 that the wall is calibrated with cards stored, and hold the sentence to the job the twin runs
lane: fw
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0405.md]
claimed_by: R-20261227-1635-worker-T-0405
---

## Goal

ICD-03 section 6 (b) no longer says the calibration job runs with the pockets empty where ICD-05 section 3.11, the service and the user manual run it with cards stored, so the motion interface can be frozen at G2 without a sentence its consumers contradict.

## Context

- `lanes/docs/findings/T-0370.md`, Impacts, `fw` (the line in `lanes/fw/INBOX.md` "from T-0370")
- `docs/interfaces/ICD-03-motion.md` section 6 (b): "The job, in the order it sends commands (pockets empty, nothing held)" and the timing table's "pockets empty" row; read section 6 only
- ICD-05 section 3.11; `release/guide/USER_MANUAL.md` chapter 10 (after a new suction cup, after a restored catalog)
- `sim twin` already fails when a calibration constant changes without section 6 (b) (digest, watch list)

## Acceptance criteria

- [ ] Section 6 (b) says what the job needs of the pockets (empty, or any stored height), and which of its touches land on cards and which on a floor; the finding shows it from the twin's job, not from prose.
- [ ] The timing table says which of its figures were taken with empty pockets, and whether a full wall changes the count of touches or the time `[derived]`.
- [ ] If the firmware's own macros assume an empty pocket anywhere in the job, the finding names the line and either corrects it with a test on the pinned Klipper or writes the fault as a task; if they do not, it says so.
- [ ] ICD-03's "ready to freeze" mark is kept or withdrawn in the same pull request, with the reason in its change log.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The service's calibration job; any new command, error name or limit.

Created by R-20261224-0734-synthesizer (2026-12-24) from the review note of T-0370 (#484): the line stood in fw's inbox with no task, and ICD-03 is on G2's freeze list.

## Amendment (R-20261224-1811-reviewer, 2026-12-24)

From T-0395 (merged, #529; `lanes/app/findings/T-0395.md`, Impacts: fw):

- [ ] ICD-03 section 2 has a row for `gcode_macro _CC` variable `grip`: 0 from the end of `RELEASE` to `GRIP`, 1 between. The service reads it to know that the pump is off before it measures the air
      (`software/service/moonraker.py`, `_zero`). The row says what it reads after a firmware restart, and names the test that goes red on a rename. It must be in before the document is frozen.

Amended by R-20261226-0603-synthesizer (2026-12-26): ICD-01 section 6 now states how far a joined bin may sit from its place (`lanes/mech/bin_placement.py`, T-0247). ICD-03 section 6 (b) can cite it in place of its own ±2.5 mm and ±0.3°, so the figure is stated once. ICD-03 sections 1 and 4 were changed in words by T-0464 (ADR-0020 Amendment 1): merge `main` first.
