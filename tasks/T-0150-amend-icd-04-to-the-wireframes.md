---
id: T-0150
title: Bring the service API (ICD-04) up to what the sketched screens show
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-04-service-api.md, software/app/wireframes.html, lanes/app/findings/T-0150.md]
claimed_by: R-20261209-1505-worker-T-0150
---

## Goal

The eight screens are sketched (T-0076) and use data the service API does not offer. Add it to ICD-04, or change the sketch where the API is right, so the app shell can be built against one contract. ICD-04 freezes at G2.

## Context

- `software/app/wireframes.html`, `lanes/app/findings/T-0076.md`
- `sync/runs/R-20261205-1624-synth.md` (review of #140: the full gap list)
- `docs/decisions/ADR-0025*` (the machine's screen), `lanes/app/findings/T-0141.md` (three fault causes)

## Acceptance criteria

- [ ] ICD-04 gains: a write-off endpoint; tray and cover attention kinds; location fields on attention items; cover-loop state and dim time in `/status`; the fault cause (`switch_failed`, `home_failed`, `recovery_failed`); and each of these the review listed, or a line saying why not: `missing` count and "one of N printings" in `/cards`, job start time, feed-pile estimate, suspect reason, a "retrieved tray ready to empty" state, software version
- [ ] A way to correct an already-confident card (requirement R4) exists in ICD-04 and is drawn in the wireframe
- [ ] `POST /stop` is not called "Emergency stop" anywhere (ADR-0025)
- [ ] The wireframe's slips are corrected: "13 of 618 review items, about 1 in 50"; tab bars and keyboard keys meet the page's own 44/48 px claim or the claim is restated with measured sizes
- [ ] States not drawn are drawn or listed as the app-shell task's to do: after "Stop now", failed or cancelled job, `invalid` and `not_found`, wall or reject tray full, switch-failed fault
- [ ] ADR-0025 decision 4 is touched up for the two recorded departures (the page's own keyboard, two stops), by a proposal in the finding for lane sys if the file is outside this lane
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Building the app (the shell is the next task)
- Sign-in and remote access (ADR-0011)

## Amendment (R-20261205-1809-synth, 2026-12-05)

From T-0149 (merged): the service has a fourth fault cause, `link_lost` (no answer from the controller). ICD-04's fault attention kind must carry the cause, and the screens need a prompt for it.
