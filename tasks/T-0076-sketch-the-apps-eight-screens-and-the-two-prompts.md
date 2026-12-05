---
id: T-0076
title: Sketch the app's eight screens and the two prompts
lane: app
phase: F1
status: claimed
priority: 1
depends_on: [T-0125]
needs: none
outputs: [software/app/wireframes.html, lanes/app/findings/T-0076.md]
claimed_by: R-20261205-1604-worker
---

## Goal

The app report's first headline decision is eight screens that nobody can look at yet. Draw one wireframe per screen and the flows for a jam prompt and a tray prompt, as a single static page, so the decision can be judged by looking.

## Context

- `lanes/app/RECORD.md` (decision 1), `software/service/STATE_MACHINE.md` (prompts)
- `lanes/vision/findings/T-0058.md` (the review item is "name known, pick the printing")
- `lanes/app/LANE.md`, `lanes/app/INBOX.md`

## Acceptance criteria

- [ ] One self-contained HTML file, no build step, readable on a phone; opens from the repo
- [ ] All eight screens plus the jam, loose-card and tray-open prompts; the Review screen shows candidate printings side by side
- [ ] No card images are embedded (Scryfall's rules); placeholders only
- [ ] Linked from `lanes/app/RECORD.md`
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1757-synth

- The Review screen will see about half of all cards (`lanes/vision/findings/T-0073.md`): sketch candidates side by side with a bulk confirm for two-entry lists.

## Amended by R-20261205-0156-synth (2026-12-05)

Tyler's override O-2 (2026-12-05): a screen on the machine that shows the catalog, like a 3D printer's. Wait for
ADR-0025 (T-0125) to say which screen and what it shows, then sketch its screens here beside the app's.

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0125 is merged (ADR-0025): the screen on the machine is a 5-inch touch panel, 720 × 1280 upright, showing this same web app full-screen. Sketch each screen at that size as well as the phone's, plus kiosk mode at boot and dimming after five minutes (finding T-0125, N1). Raised to priority 1: it is the visible half of Tyler's override O-2.
