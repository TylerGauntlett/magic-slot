---
id: T-0302
title: Answer the manual's three app questions: Stop now's hold time, the restart for a recurring recovery_failed, and the link_lost wording
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [software/app/wireframes.html, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0302.md]
claimed_by: R-20261225-2123-worker-T-0302
---

## Goal

`release/guide/USER_MANUAL.md` carries `OPEN`s owned by app (T-0267): how long "Stop now" must be held, and what a person
does when `recovery_failed` keeps coming back. The wireframe's `link_lost` frame says "the machine's power switch is
on": the machine has no power switch (the hard stop is the 24 V plug, C-1092).

## Context

- `lanes/docs/findings/T-0267.md` ("Left open", app bullets); `lanes/app/INBOX.md` line from T-0267.
- ADR-0025 decision 4 (the two stops; T-0220 amends its wording) and ICD-04's fault vocabulary, by section.
- The frame is in `software/app/wireframes.html` (`grep -n link_lost`; do not read the file whole).
- T-0295 and T-0298 also edit ICD-04; merge `main` first.

## Acceptance criteria

- [ ] The hold time for "Stop now" is decided, stated once (ICD-04 or the wireframe, the other pointing at it) and tagged.
- [ ] The restart a person does for a recurring `recovery_failed` is decided and stated where the app shows that fault.
- [ ] The `link_lost` frame names the 24 V plug, not a power switch; no other frame mentions a power switch.
- [ ] The docs lane gets the wording for the manual's `OPEN`s by its inbox; `pytest software/app` passes.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Building the cover loop (T-0298). Editing `release/guide/` (docs).

Created by R-20261214-1504-synth (2026-12-14).

## Amended by the reviewer (R-20261222-1814-reviewer, 2026-12-22)

- [ ] From T-0295 (merged): `wireframes.html` shows "Calibrate the camera" on Setup (cards on the feed tray, progress of five, how it ended) and the `camera_uncalibrated` message with each `camera.why` on Add cards, in ICD-04's words; its calibration note names `full | bin | camera`, not `columns | levels | camera_focus`.

## Amended by the reviewer (R-20261222-2007-reviewer, 2026-12-22)

- [ ] From T-0298 (merged): ICD-04's "Open in this draft" no longer says the cover loop is missing from the service model
      (decklists and photos still are).

## Amendment (R-20261223-0843-reviewer, 2026-12-23)

From T-0346 (merged, #434): intake cannot tell a stuck last card from an empty tray, so its end carries a `message` (`pickplace.FEED_EMPTY`).

- [ ] The "Machine · finished" screen of `software/app/wireframes.html` ("the feed tray is empty") shows that message's meaning, and the manual's
      sentence on how adding cards ends agrees, or the finding hands that line to `docs`.
