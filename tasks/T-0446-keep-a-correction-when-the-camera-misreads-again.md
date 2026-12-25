---
id: T-0446
title: Keep a person's correction when the camera misreads the same card again
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0441]
needs: none
outputs: [docs/interfaces/ICD-05-catalog-schema.md, software/service/pickplace.py, software/service/test_corrections.py, lanes/app/findings/T-0446.md]
claimed_by: R-20261225-0348-worker-T-0446
---

## Goal

A card a person corrected stays that card, under the person's answer, when a pocket's check or an intake reads it wrong the same way as before.

## Context

- `lanes/app/findings/T-0441.md`, "Found on the way": a filed card was corrected to another name and its pocket checked; it became `missing`, and a new card was made under the old reading. Nothing is hidden, but the correction is undone
- `docs/interfaces/ICD-05-catalog-schema.md` 3.4 and the view `card_option` (a card's own printing, and its candidates only while it is `name_only`); `software/service/pickplace.py` where it reads `card_option`; `ident_log` keeps every earlier reading
- `software/service/STATE_MACHINE.md` (the re-verify and what an intake matches against); T-0425 and T-0431 edit the same files

## Acceptance criteria

- [ ] A test corrects a filed card to another name, has the camera misread it as before, and checks its pocket: same `card_id`, still the person's printing, nothing `missing`, no new card. The same for a card that was out and comes back through the feed tray.
- [ ] A real second copy of the misread printing, fed in while the corrected card is in the machine, is a new card; the finding says which cases stay ambiguous and what the service does then.
- [ ] A card confirmed on Review (same name, another printing) is kept the same way when the camera again names its old best guess.
- [ ] ICD-05 3.4 and `STATE_MACHINE.md` say how a reading is matched to a corrected card; the workflow `service` and `sim e2e` pass.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Making the camera read better (vision); writing a card off.

Created by R-20261225-0252-reviewer (2026-12-25) from review of T-0441 (#556).
