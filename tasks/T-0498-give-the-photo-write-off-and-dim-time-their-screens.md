---
id: T-0498
title: Give a card's photo, "Write off" and the screen's dim time their screens in the app
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [software/app/web/app.js, software/app/wireframes.html, release/guide/USER_MANUAL.md, lanes/app/findings/T-0498.md]
claimed_by: R-20261229-0416-worker-T-0498
---

## Goal

The service has served a card's photo, writing a card off and the screen's dim time since T-0454, and no screen uses them. The user manual (T-0449) carries an `OPEN` mark for each.
After this task a person can see the machine's picture of a card in Review, write off a card that is out or missing, and set how long the machine's screen stays bright.

## Context

- `software/app/openapi.yaml`: `/photos/{card_id}` and `photo_url`, `/cards/{card_id}/write_off`, `/settings` (`screen_dim_after_s`, 30 to 3600)
- `docs/interfaces/ICD-04-service-api.md` sections 2f and the rows of those three paths. **The document is Frozen or about to be: no path, field or code is added here**
- `release/guide/USER_MANUAL.md`: the three `OPEN` marks that end in "→ `app`" (the dim time, writing off a card, the picture beside the printings); `lanes/docs/test_check_guides.py` holds every `Screen:` line and tapped button to `software/app/web`
- `lanes/app/findings/T-0454.md` (the routes) and C-2272, C-2276 (`grep` them in `human/calls/CALLS.md`)
- By reading, a re-verify gone on with still lists a written-off card at its floor (digest, kept proposal): say whether it does, with a test

## Acceptance criteria

- [x] Review shows the machine's photo of the card beside its candidates, and says plainly when there is none.
- [x] A card that is out or missing has "Write off", asked once before it is done; the lists that showed it no longer do.
- [x] More › Setup has the dim time, within the limits the service accepts; the machine's own screen follows it without a reload.
- [x] A browser test for each of the three. The finding says whether a re-verify still lists a written-off card, and corrects it if so.
- [x] The wireframes show the three, and the manual's three `OPEN` marks are replaced by steps (merge `main` first if T-0462 is open: it edits the same file).
- [x] `service`, `guide pages`, `demo` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- New routes or fields. The machine screen's keyboard and QR code (proposed, app's inbox).

Created by R-20261228-1511-synthesizer (2026-12-28) from the review notes of T-0449 (#695) and T-0454, and the proposal kept since C-2255.
