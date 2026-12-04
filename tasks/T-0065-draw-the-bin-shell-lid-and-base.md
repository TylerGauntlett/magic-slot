---
id: T-0065
title: Draw the bin shell, lid and base module
lane: cad
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [cad/parts/bin_shell.py, cad/manifest.lock.json, lanes/cad/findings/T-0065.md]
claimed_by: R-20261204-0746-worker-cad
---

## Goal

Draw the closed tissue-box bin of ADR-0015: shell around the 3 × 2 pocket block and its corridor, front window, how bins register and latch when stacked and placed side by side, the lid, and the base module. Use the corridor depth in `simulation/twin/params.py`; keep it a named parameter so T-0064 can change it.

## Context

- `docs/decisions/ADR-0015-enclosed-modular-bins.md`, `cad/parts/pocket_study.py`, `lanes/cad/findings/T-0057.md`, `cad/README.md`
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] Parts build in CI and are in the lock file; every printed piece ≤ 250 mm (split and say how pieces join if not)
- [ ] Two bins stacked and two side by side leave the corridor open between them (asserted in the part file)
- [ ] Tray openings line up with the feed, retrieved and reject pockets of `ENCLOSED_ROLES`
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0625-human-assist from ADR-0015 (Tyler's direction, 2026-12-04).

## Added 2026-12-04: front eject trays (ADR-0015 addendum 2; replaces the caddy item and the lid openings)

- [ ] The lid is unbroken. The input/output bin variant has three tray openings in its front face in place of the window
- [ ] The tray is drawn: holds 100 cards, face flush when shut, rear tab above the pocket wall, rails; fully extended it clears the bin below and the pick head reaches every card when shut (asserted in the part file)
