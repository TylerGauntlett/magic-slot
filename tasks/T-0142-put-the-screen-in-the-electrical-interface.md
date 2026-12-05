---
id: T-0142
title: Put the machine's screen in the electrical interface: socket, pins, power and cable
lane: elec
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, lanes/elec/RECORD.md, lanes/elec/findings/T-0142.md]
claimed_by: R-20261205-1622-worker
---

## Goal

ADR-0025 (T-0125, Tyler's override O-2) puts a 5-inch Raspberry Pi Touch Display 2 on the Pi's DSI socket. ICD-02 does not know it. Add it, so `cad` can route the cable and `bom` can order the right one.

## Context

- `docs/decisions/ADR-0025-screen-on-the-machine.md`, `lanes/sys/findings/T-0125.md` (N2)
- `docs/interfaces/ICD-02-electrical.md` (the vacuum sensor already uses header pin 6)
- `sync/runs/R-20261205-1516-synth.md` (review of #125): header pins, the 200 mm cable, depth and outline are `[assumed]` from page summaries

## Acceptance criteria

- [ ] ICD-02 names the DSI socket used on a Pi 4 (and that the camera keeps its own), the display's power and ground pins clear of pin 6, and its draw on the Pi's supply against the supply's rating, each read from the maker's page `[verified: url, date]`
- [ ] The cable supplied with the display and the longest cable that is sold and documented to work, `[verified]`; the Pi must reach both the camera (150 mm cable) and the display, so state the box the Pi must sit in for both and send it to T-0089 and T-0088
- [ ] The elec report's headline (two wall plugs, no mains inside) is confirmed or changed with the screen's load; the report gains a line
- [ ] If a page cannot be fetched from a session, route through a GitHub Actions job (ladder rung 2) rather than leaving `[assumed]`
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The frame and the cable way (T-0144)
- The app's touch layout (T-0076)
