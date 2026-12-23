---
id: T-0366
title: Check a doubted pocket over HTTP: the re-verify job, offered as an answer to a suspect pocket
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0359]
needs: none
outputs: [software/service/, software/app/openapi.yaml, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0366.md]
claimed_by: R-20261223-1515-worker-T-0366
---

## Goal

A person can have the machine check a pocket it doubts. Today (T-0359) the only answer to a `suspect_pocket` item is `pocket_is_right`, so a
person who does not know has no way on.

## Context

- ICD-04 section 2b (`suspect_pocket`), 2d (`reverify`), section 1 (`camera_uncalibrated`, `no_card_data`); `STATE_MACHINE.md` section 6
- `software/service/attention.py` (`CHOICES`, `look`, `carry_out`), `jobs.py` (`RUN`, `refusal`, `start_own`), `pickplace.py` `reverify`
- T-0306 (resume a stopped re-verify) edits the same method: merge `main` first, or do this one after it

## Acceptance criteria

- [ ] `reverify` is in a `suspect_pocket` item's `choices`; the answer starts a `reverify` job with an id, or is refused as ICD-04 says, the item staying open. The item closes when the pocket is verified.
- [ ] The job picks an empty, trusted hold and spare, also when the doubted pocket is a scratch pocket or a scratch pocket is doubted or not empty; with none free it is refused with a code the document lists.
- [ ] What a tray's `suspect_pocket` item offers is decided and written down.
- [ ] A jam, a cover and a fault in mid-job are answered over HTTP, and what then happens to the job and to the hold is stated and tested; so is a cancel, in the emptying and in the putting back.
- [ ] `done`, `total` and `results` of a `reverify` job are what ICD-04 2d says (write them there if they are not); every answer fits `openapi.yaml`.
- [ ] `service`, `sim e2e` and `sim pi parity` pass. Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Resuming a stopped re-verify (T-0306); re-verifies the service starts by itself; `resolve` as a job.

Split off from T-0359 by R-20261223-1141-worker-T-0359 (2026-12-23), as that task allows.
