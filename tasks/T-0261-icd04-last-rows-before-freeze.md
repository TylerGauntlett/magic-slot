---
id: T-0261
title: Decide what ICD-04 still leaves open before its freeze: decklist parsing, photo lifetime and the cover loop's row in the state machine
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0219]
needs: none
outputs: [docs/interfaces/ICD-04-service-api.md, software/app/openapi.yaml, software/app/test_icd04_openapi.py, software/service/STATE_MACHINE.md, lanes/app/findings/T-0261.md]
claimed_by: R-20261213-1756-worker-T-0261
---

## Goal

ICD-04 has nothing left that only a decision can close, so the owner can mark it ready for the G2 freeze once T-0226 and T-0242 land.

## Context

- `lanes/app/findings/T-0219.md` (its T-0154 table says "Ready to freeze: no" and why) and the review of #290 in `sync/runs/R-20261211-0624-synth.md`.
- `docs/interfaces/README.md` and `lanes/sys/findings/T-0154.md` row 6: decklist parsing and how long a card's photo is kept have no owner.
- The service does not read the cover loop yet; ICD-04 now has `cover_open` (409) and says an unasked `cover_open` touches every occupied storage pocket (T-0219's call). `STATE_MACHINE.md` has no row for it.
- Review found the contract test compares only six vocabularies with the YAML enums (`Status.state`, `Copy.place` and `JobRequest.kind` can drift unseen) and does not check `?` against `required`.
- T-0241 and T-0242 edit `pickplace.py`; stay out of it. T-0226 owns the calibration kinds.

## Acceptance criteria

- [ ] Decklist parsing (which formats, what a line that names no printing means) and photo lifetime are decided, written in ICD-04 and `openapi.yaml`, each as a judgment call; T-0154 row 6 can close.
- [ ] `STATE_MACHINE.md` has the cover loop's row: what opens it, what the service does in each state, what an unasked `cover_open` touches.
- [ ] The contract test compares every quoted vocabulary in the document with its enum and `?` with `required`; a planted drift of `Status.state` fails it.
- [ ] ICD-04 stays Draft; the finding says what is left before "ready" (expected: T-0226, T-0242). `pytest software` passes; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The service half of the contract test and the four names the service lacks (`reject_tray_full`, `retrieved_tray_full`, `unavailable`, `retrieved_tray_not_empty`): app, proposed.

Created by R-20261211-0624-synth (2026-12-11).
