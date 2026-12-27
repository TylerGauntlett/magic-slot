---
id: T-0364
title: Check a jam cleared on a tray that was put back, and name the tray a loose card was going to
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0347]
needs: none
outputs: [software/service/pickplace.py, software/service/test_pickplace.py, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0364.md]
claimed_by: R-20261227-0411-worker-T-0364
---

## Goal

After a person pushes a jammed card onto a tray that sits off its last seat, nothing is doubted that is right; and when a card is reported loose,
the prompt says which tray it was going to, because it is most likely lying there.

## Context

- `lanes/app/findings/T-0347.md`, "What still asks a person" and "Proposed next tasks". Both are readings of the code, not results.
- `jam_cleared` compares the tray with `expected()` within 0.15 mm (`MISMATCH_MM`). A tray that is a new seat (`_new_seat`) may be up to 0.55 mm
  (`SEAT_MM`) off, so the answer "top" probably ends in `person_cleared_unverified` with the tray and the source both `suspect`.
- A cut during the tray's own touch leaves no `dst_h`, so the card is reported loose though it is on the tray.
- ICD-04 section 2b, `loose_card`: `where` and what the item carries today.

## Acceptance criteria

- [ ] A test clears a jam ("top" and "out") at the retrieved and the reject tray put back 0.3 and 0.45 mm off, both ways: the tray and the source are not
      `suspect` when the person's answer was right, and two cards down are still found. It is shown failing first, or the finding says it never did.
- [ ] The `loose_card` item names the destination tray when the journal has one, in ICD-04, `openapi.yaml` and the answer; or the finding says why not.
- [ ] `STATE_MACHINE.md` and ICD-05 section 3.8 follow if a rule changes; `service` and `sim e2e` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- A tray taken out and put back while the power is off (it asks a person, and logs nothing wrongly).

Created by R-20261223-1141-reviewer (2026-12-23) from review of T-0347 (#444).
