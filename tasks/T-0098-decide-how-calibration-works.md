---
id: T-0098
title: Decide how calibration works: what is measured, how, and where it is kept
lane: fw
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0098.md]
claimed_by: R-20261205-0144-worker
---

## Goal

ICD-01, ICD-03 and ICD-04 all lean on calibration (pocket positions, the tray pile sitting higher than a pocket pile, an upper level that sags a little when full) and nobody owns it. Decide the method on paper so the app, the twin and the build guide can be written against it.

## Context

- `lanes/sys/findings/T-0030.md` (the gap)
- `lanes/fw/RECORD.md` (the firmware holds pocket positions, C-60; the service names pockets by number)
- `lanes/cad/findings/T-0067.md` (rear-row stack up to 0.17 mm lower when the bin is full)
- `lanes/sim/findings/T-0063.md` (tray floor offset)
- `docs/interfaces/ICD-04-service-api.md`
- `lanes/fw/LANE.md`, `lanes/fw/INBOX.md`

## Acceptance criteria

- [ ] A written method: which offsets exist (per axis, per level, per pocket, per tray), how each is found (a touch on a known surface, a card of known height, by eye), how long a first calibration takes, and when it must be repeated
- [ ] Where each value is stored and who writes it, consistent with C-60 or changing it on purpose as a judgment call
- [ ] ICD-03 gains a calibration section; the wording needed in ICD-01 and ICD-04 is proposed to their owners in the finding
- [ ] What the twin must model to test it is proposed as a sim task; nothing here needs hardware, and the values a bench test must supply are named
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1757-synth from the findings merged on 2026-12-04 (T-0030).

## Amended by R-20261204-1828-synth (2026-12-04)

Input from T-0072: offsets are held per pocket, X and Y, within ±3.0 mm, set by `SET_POCKET_OFFSET` (ICD-01 words it per column and level). Confirm or change.
