---
id: T-0497
title: Name the right cover in the prompts for a stuck and a dropped card
lane: app
phase: F1
status: review
priority: 2
model: opus
depends_on: [T-0449]
needs: none
outputs: [software/app/web/app.js, software/app/test_app_in_browser.py, software/service/attention.py, software/service/test_attention.py, docs/interfaces/ICD-04-service-api.md, software/app/wireframes.html, release/guide/USER_MANUAL.md, lanes/app/findings/T-0497.md]
claimed_by: R-20261228-1314-worker-T-0497
---

## Goal

A person whose card is stuck is told which cover to lift: the lid for the top level, the back cover for the bottom level. Today the app says "Lift the lid over that column" for both.

## Context

- `lanes/docs/findings/T-0449.md`: found while writing the manual. `software/app/web/app.js`, `attn()`, case `jam`: the text is fixed and the item's `cover` is not used
- ICD-04 section 2b, "Where to look": the service chooses `cover`; the app never works it out from pocket ids. Level 1 is reached through the lid, level 0 through the back cover (ADR-0018)
- For a `loose_card` the same section gives the **lid** of the column (T-0359), while the manual's step 8.8 takes the **back cover** off (ADR-0018, "Reaching a dropped card"). The app's prompt names no cover
- `release/guide/USER_MANUAL.md`, start of chapter 8's stuck card (its source comment) and step 8.1's "If not": the warning about the lid goes once the app is right
- `lanes/docs/test_check_guides.py` holds the manual's screen names and tapped buttons to the app (`guide pages`)

## Acceptance criteria

- [x] The `jam` prompt names the lid or the back cover from the item's `cover`, and the column counted from 1; an item without `cover` (a tray) gets words that name no wrong cover.
- [x] The cover for a `loose_card` is decided once: the app's prompt, the manual's step 8.8 and ICD-04 section 2b say the same. If ICD-04 is frozen by then, change the app and the manual to fit it, or follow the change rule for a frozen document.
- [x] A browser test opens a `jam` on each level and at a tray, and a `loose_card`, and reads the cover named; it fails on the code before the change.
- [x] The manual's warning in step 8.1 and the note in its source comment are removed. `service` and `guide pages` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The order of steps in the manual's chapter 8, beyond what the cover needs.

Created by R-20261228-1213-reviewer (2026-12-28) from review of T-0449 (#695).
