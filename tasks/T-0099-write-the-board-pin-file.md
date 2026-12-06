---
id: T-0099
title: Write the control board's pin file with the lights output, checked in CI
lane: fw
phase: F1
status: claimed
priority: 2
depends_on: [T-0071, T-0072]
needs: none
outputs: [simulation/klipper/, .github/workflows/, lanes/fw/findings/T-0099.md]
claimed_by: R-20261206-1006-worker
---

## Goal

The Klipper configuration that CI checks still has the limits from before ADR-0016, no lights output, and pins nobody has matched to the board. Write the real pin map once the elec and command-set tasks have settled it.

## Context

- `lanes/fw/RECORD.md`, `lanes/fw/findings/T-0034.md`
- `docs/interfaces/ICD-02-electrical.md` (pin table after T-0071)
- `docs/interfaces/ICD-03-motion.md` (travel 649 / 117 / 141.3)
- `lanes/sim/findings/T-0040.md` (Klipper in CI)
- `lanes/fw/LANE.md`, `lanes/fw/INBOX.md`

## Acceptance criteria

- [ ] `machine.cfg` uses the pins of the SKR Mini E3 V3.0 from a source found by search and tagged, with the ADR-0016 travel limits and a lights output
- [ ] The Klipper CI job loads it and fails on an unknown pin
- [ ] Every pin in ICD-02 appears once and only once; differences are proposed to elec
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1757-synth from the findings merged on 2026-12-04 (T-0034).

## Amended by R-20261204-1828-synth (2026-12-04)

Narrowed on review: T-0072 already wrote the travel limits, the lights output and a pin file. What is left: load the real pin file in CI against the SKR Mini E3 V3.0's data dictionary so an unknown pin fails, and reconcile every pin with ICD-02 once T-0071 has settled it.
