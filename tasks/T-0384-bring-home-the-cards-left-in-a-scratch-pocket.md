---
id: T-0384
title: Bring home the cards a cancelled or restarted job left in a scratch pocket
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0360]
needs: none
outputs: [software/service/, docs/interfaces/ICD-04-service-api.md, software/service/STATE_MACHINE.md, lanes/app/findings/T-0384.md]
claimed_by: R-20261227-1047-worker-T-0384
---

## Goal

No card stays in a scratch pocket for good. A re-verify that is cancelled, or cut by a restart, while it puts cards back leaves them in its hold (T-0366): the
catalog is right, but nothing brings them home, and each such pocket is one fewer for the next check or dig. A cancelled retrieval (T-0360) may leave the same.

## Context

- `lanes/app/findings/T-0366.md` ("Known gaps", first proposed task); `software/service/jobs.py` `_home`, `holds`, `_reverify`; `Machine._came_from`
- `STATE_MACHINE.md` sections 6 and 8; ICD-04 2d (what a cancel of a re-verify leaves); how T-0360 ends a dig that is cancelled
- A move nobody asked for: `Jobs` already starts `check_columns` by itself (T-0359), which is the pattern for one

## Acceptance criteria

- [ ] It is decided, and recorded as a call, when the cards go home: at the start of the next job, at the next idle moment, or when a person asks.
- [ ] Trusted cards in a scratch pocket go to the storage pocket each came from, else where a new card would go; a doubted scratch pocket is left to its own check.
- [ ] Tests over HTTP: a re-verify cancelled in the putting back, the same with a restart, and a retrieval cancelled in a dig if T-0360 can leave cards there. After each, both
      scratch pockets are empty and the catalog agrees with the twin.
- [ ] The tidy-up can be cancelled, and it never starts with a tray out, a cover off or a prompt open.
- [ ] ICD-04 2d and `STATE_MACHINE.md` say it; `service`, `sim e2e` and `sim pi parity` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Resuming a stopped re-verify from its readings (T-0306).

Created by R-20261223-1711-reviewer (2026-12-23) from review of T-0366 (#464).

## Amendment (R-20261223-2303-reviewer, 2026-12-23)

From T-0360 (#481; `lanes/app/findings/T-0360.md`, `STATE_MACHINE.md` section 8):

- A cancelled retrieval empties scratch before it ends (`jobs.TIDY`), and every later retrieval empties it first. Cards stay there after a cancel while a person is
  needed, after Stop now, and after a restart or power cut in a dig. Those are the retrieval cases for this task's tests.
- [ ] One rule says where such a card goes: `retrieval._aside` sends it to the shortest storage pocket with no wanted card, this task's second criterion to the pocket it came from.
      Reuse the first, or say why a re-verify's cards differ.

## Amendment (R-20261226-0659-reviewer, 2026-12-26)

T-0306 is merged (#602; `STATE_MACHINE.md` section 6 item 6). A stopped re-verify can go on only while no card has moved in or out of its pocket, hold or spare
(`pickplace.resumable`), and its hold may be trusted again by a person's word. Say whether the tidy-up leaves the hold of one that can still go on alone.
