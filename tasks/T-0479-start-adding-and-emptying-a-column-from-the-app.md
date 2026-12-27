---
id: T-0479
title: Let a person start "Add a column" and "Empty a column" from the app, and say a missing column and a lost calibration in ICD-04's words
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0363]
needs: none
outputs: [software/app/web/app.js, software/app/wireframes.html, software/app/test_app_in_browser.py, release/guide/USER_MANUAL.md, lanes/app/findings/T-0479.md]
claimed_by: R-20261227-0529-worker-T-0479
---

## Goal

The service can park the retriever for a new column and empty one that is to come off (ICD-04 section 2.1), but the built app has no button for either, so nobody can grow the wall (R10) without a
hand-made request. When this is done the user manual's chapters 12 to 15 and "After the cart got stuck" can be followed on the built app, word for word.

## Context

- `lanes/docs/findings/T-0363.md` (Evidence, the row on `app.js`; Impacts: app; first proposed task); `release/guide/USER_MANUAL.md`, `grep -n "T-0479"` (three `OPEN`s), steps 12.1, 14.1 and 15.5
- ICD-04: the `add_column` and `empty_column` rows of the jobs table (what each refuses: `wall_changing`, `wall_full`, `wall_uncalibrated`), 2a `calibration_lost` with its table of sentences, 2b's tables of
  items and of words (`add_column`, `take_column_off`, `column_missing`)
- `software/app/web/app.js`: `KIND`, the answers' labels (`gone`, `taken`), the prompt texts (`add_column`, `take_column_off`, `column_missing`), the "Export and setup" and "Calibrate" screens
- T-0463 edits the same file's fault texts. It is another task of this lane; do not do its work here

## Acceptance criteria

- [ ] "Export and setup" has **Add a column** and **Empty a column**; the second asks which column and offers only those ICD-04 allows. Each refusal shows its reason in the ICD's words. Both ask once before the machine moves.
- [ ] `take_column_off` and `column_missing` show ICD-04 2b's titles, sentences and button labels (**Leave it on**, **It is not coming back**, **I will put it back**, one button for each column of `ask_which`), and `gone` with
      cards in the column asks once more. A tray's `put_back` keeps its own words.
- [ ] `wall.calibration_lost` shows on Home with 2a's sentence for its cause, and with what to do when `waits_for_person` is true.
- [ ] The browser test takes a column on and one off through these buttons against the simulated machine; the wireframes show the same screens. `service` and `demo` pass.
- [ ] The manual's three `OPEN`s that name this task go, and its button names are the app's. `check_guides.py` and `guide pages` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- What the service does for these jobs. The playground's added column (T-0440).

Created by R-20261227-0347-reviewer (2026-12-27) from review of T-0363 (#641).
