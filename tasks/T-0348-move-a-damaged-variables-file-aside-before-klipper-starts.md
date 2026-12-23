---
id: T-0348
title: Move a damaged variables file aside before Klipper starts, so off and on is the whole repair
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0213, T-0340]
needs: none
outputs: [release/firmware/install.sh, release/firmware/test-install.sh, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0348.md]
claimed_by: R-20261223-2021-worker-T-0348
---

## Goal

Power lost during a calibration never leaves a machine that will not start until a person types a command on the Pi.

## Context

- `lanes/fw/findings/T-0340.md`; ICD-03 section 3 (c), "A damaged variables file": four kinds of cut stop Klipper with `Unable to parse existing
  variable file`, and off and on does not help. With the file gone Klipper starts and the service sends its record again (section 6 b, "Restore").
- Proposed there: a check that `klipper.service` runs before Klipper (`ExecStartPre`, written by `install.sh`) reads the file as Klipper does and moves
  one that does not parse to `….damaged`. T-0213 edits the same two scripts, so it goes first.

## Acceptance criteria

- [ ] In CI, on the installed Klipper: each of section 4b's four refused files, then a new Klipper process: `ready`, `{}` stored, and the damaged file kept
      beside it under another name. A second damaged file does not destroy the first without a word.
- [ ] A good, an empty and a missing file are left as they are, byte for byte; a check that itself fails never stops Klipper from starting.
- [ ] The check reads the file with the same rules as the installed `save_variables.py` (both parse steps), and a Klipper upgrade that changes them turns the job red.
- [ ] ICD-03 section 3 (c) says what now happens and what the person still does; the finding gives `docs` the manual's new line (T-0301 writes the manual step).
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- What the service sends in the state `error` (T-0349).

Created by R-20261223-0506-reviewer (2026-12-23) from review of T-0340 (#427).
