---
id: T-0463
title: Say in the app what the wireframes say on faults, the camera's calibration and Stop now
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/app/web/app.js, software/app/wireframes.html, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0463.md]
claimed_by: R-20261227-2154-worker-T-0463
---

## Goal

A person at the built app reads, for every fault and for the camera, what to look at and what to do next, in the wireframes' words. The first build meets these screens first.

## Context

- `lanes/app/findings/T-0302.md` ("Proposed next tasks"); `software/app/wireframes.html`: Add cards ("the camera is not calibrated"), "Calibrate the camera", "More states", "Two ways to stop"
- ICD-04 sections 2a (`camera.why`, `camera.changed`), 2c (causes and what to look at) and 2d (`calibration_stopped`, `message`)
- `software/app/web/app.js`: `FAULT`, `LOOK` (two causes today), `holdButton()`, the camera cards on Home and Add
- `lanes/elec/findings/T-0300.md`, "Wording for the docs lane", row "The controller is not answering": **neither end of the Pi's USB cable is in reach by hand**. T-0302 and T-0300 ran
  at the same time, so ICD-04's `link_lost` row, the app and the wireframe still send a person to that cable

## Acceptance criteria

- [ ] `link_lost` (and `shutdown`, if it names the cable) asks first for the 24 V plug: is it in; if the prompt comes back, pull it, wait ten seconds, put it back; it says that a card on the cup drops then. The USB
      cable comes last, as the one that needs column 2 opened. ICD-04 2c, the wireframe and `app.js` agree.
- [ ] Every fault cause ICD-04 2c lists for a person has its "what to look at" in the app; a test fails when a cause is added there without one.
- [ ] Add cards and Home say why the camera needs calibrating (`camera.why`, with `camera.changed` in words); how a camera calibration ended is shown, its `message` as it comes.
- [ ] Setup offers "Calibrate one bin".
- [ ] The machine's Home offers Stop now at all times (ADR-0025 decision 4), not only while a job runs; the "After Stop now" frame shows the dropped card after the fault is answered, as ICD-04 2c says.
- [ ] `pytest software/app` passes in CI; finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The user manual (T-0462). New routes (T-0454).

Created by R-20261226-0031-reviewer (2026-12-26) from review of T-0302 (#594).

## Amendment (R-20261227-1609-reviewer, 2026-12-27)

- [ ] From T-0397 (#659): `app.js`'s `loose_card` text says the card is "most likely lying on top" of the tray it was going to. When that tray was out as the card fell (Stop now during `TRAY_HELD`),
      it lies in the bay instead, under or behind the tray. The text names both places: on top of the pile, then pull the tray and look in its bay. The wireframe's frame agrees.
