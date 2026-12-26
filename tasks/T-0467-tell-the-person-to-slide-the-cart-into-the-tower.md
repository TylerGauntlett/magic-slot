---
id: T-0467
title: Tell the person to slide the cart into the tower when finding home fails
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0464]
needs: none
outputs: [docs/interfaces/ICD-04-service-api.md, software/app/web/app.js, release/guide/USER_MANUAL.md, lanes/app/findings/T-0467.md]
claimed_by: R-20261226-0848-worker-T-0467
---

## Goal

When `HOME` fails because the cart stopped half out of the tower, the person knows the one thing that ends it: slide the cart into the tower by hand and try again.

## Context

- ADR-0020 Amendment 1, item 3; ICD-03 section 4's `HOME` row; ICD-04's `home_failed` row ("Look for anything in the retriever's way through the tower lid")
- `software/app/web/app.js` `FAULT`; `release/guide/USER_MANUAL.md` the fault table; T-0463 (the app's fault texts) edits the same lines: merge `main` first
- ADR-0018 for what may be opened, and how; the motors are off after a failed `HOME`

## Acceptance criteria

- [ ] The app's `home_failed` text and the manual say, in this order: open the tower's lid, look for anything in the way, slide the cart all the way into the tower by hand, close the lid, find home again.
- [ ] The advice is right on both levels, since the person may not know which one the lift is on. On the top level the cart must not go into the well with the tower's lid off: the lever
      rises and meets the side of the lift's stop (ICD-01 section 5, "The lift's stop in the tower"; `lanes/mech/findings/T-0247.md`). One order that holds everywhere, or how the person tells the levels apart.
      *(Added by R-20261226-0406-reviewer; where it conflicts with the order above, this one wins.)*
- [ ] It says what to do when the cart does not slide: the lift may still stand pressed up against the first bin after the motors went off (ADR-0020 Amendment 1 item 3), and whether it sinks by itself is
      not known. Name the part to turn or press down, or say why none is needed `[assumed]` until B-002. *(Added by the reviewer.)*
- [ ] They say what to do if the head is still down in a pocket, so that nobody drags it sideways.
- [ ] ICD-04's row says the same; a test holds the app's text to it, or the finding says why not.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

Created by R-20261226-0223-worker-T-0464 (2026-12-26) from T-0464 (ADR-0020 Amendment 1).
