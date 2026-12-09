---
id: T-0146
title: Add the screen's load to the recognition bench test, and three rail readings to a no-purchase bench request
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [human/bench/, lanes/qa/thresholds.md, lanes/qa/findings/T-0146.md]
claimed_by: R-20261209-1645-worker-T-0146
---

## Goal

ADR-0025 runs a full-screen browser on the same Pi that identifies cards. B-001 must measure identification with the browser open. T-0126 also asks for three caliper readings of the bought rail.

## Context

- `lanes/sys/findings/T-0125.md` (N6); `lanes/bom/INBOX.md` line 9: Tyler's Pi is a 4 GB Pi 4, so measure on that board and state what a 2 GB board would need
- `lanes/mech/findings/T-0126.md` (the rail's slot lip, land and cavity are `[assumed]`; C-158)
- `lanes/qa/thresholds.md` section 9: a worker never writes a bench verdict

## Acceptance criteria

- [ ] B-001 gains steps: identification time and free memory with the kiosk browser open on the app's status page, and the pass mark it is held to (a new or existing TH- row, `[assumed]`)
- [ ] The mark at which a builder with a 2 GB Pi is told to buy 4 GB is named
- [ ] The three rail readings T-0126 asks for are added to the bench request that runs when the rail arrives (they need the bought rail, so not B-003 to B-005); say which
- [ ] No bench request's `Status:` is changed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Changing recognition itself

## Amendment (R-20261205-1809-synth, 2026-12-05)

From T-0142 (merged), three checks to add to B-001 with the screen running: the display cable with the motors running, the sensor's ground on pin 14, and the Pi's 5 V current against the 1.9 A budget `[assumed]`.
