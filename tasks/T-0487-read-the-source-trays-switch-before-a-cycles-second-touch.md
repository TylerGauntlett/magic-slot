---
id: T-0487
title: Read the source tray's switch before an ordinary cycle touches that tray a second time
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0398]
needs: none
outputs: [software/service/pickplace.py, software/service/test_pickplace.py, software/service/STATE_MACHINE.md, lanes/app/findings/T-0487.md]
claimed_by: R-20261229-0324-worker-T-0487
---

## Goal

A tray pulled out in the middle of an ordinary cycle is not touched again as if its pile were there, so the bay's floor never puts another tray in doubt or ends an intake.

## Context

- `lanes/app/findings/T-0398.md`, "Not covered" and Proposed next tasks: with the feed tray pulled just then, one unread card left the reject tray in doubt for nothing
- `software/service/pickplace.py`: `_settle_seat` and `_nothing_picked` call `_probe(src)` without asking `_tray_in(src)`; `_recover_steps` shows how recovery asks since T-0398. The touch after a `resolve` in the same cycle is the third such place: check whether its source can be a tray
- ICD-05 sections 3.6 ("A tray that is out") and 3.8; `STATE_MACHINE.md` sections 5 and 7

## Acceptance criteria

- [ ] Every second touch of a source tray in an ordinary cycle reads that tray's switch first. Out: no touch, no height kept, and what is then concluded about the card and the destination is written down for each place.
- [ ] Tests pull the feed tray, and the retrieved tray where it can be the source, just before each of those touches. They fail on the code before the change, and end with the catalog matching the twin or with a doubt that names a real unknown.
- [ ] `STATE_MACHINE.md` says it, and ICD-05 3.8 too if its words change.
- [ ] `service`, `sim e2e` and `sim pi parity` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Recovery after a power cut or a fault (T-0398).

Created by R-20261227-1807-reviewer (2026-12-27) from review of T-0398 (#661).
