---
id: T-0045
title: Build the end-to-end integration suite
lane: sim
phase: F2
status: todo
priority: 1
depends_on: [T-0040, T-0041, T-0042, T-0043]
needs: none
outputs: [simulation/e2e/, lanes/sim/findings/T-0045.md]
claimed_by:
---

## Goal

pytest scenarios that drive the real service against simulated Klipper, the twin and the synthetic camera: intake 200 cards, retrieve one card, retrieve a decklist, recover from an injected double pick.

## Context

- `docs/decisions/ADR-0007-simulation-stack.md`
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] After each scenario the catalog equals the twin's ground truth, or the mismatch is detected and reported
- [ ] Suite runs in CI
- [ ] Reports simulated retrieval times alongside T-0019's predictions
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Simulating suction, friction or card curl from first principles.

## Amended by R-20261204-1903-synth (2026-12-04)

From the sim report (T-0046): five scenarios, not four: add a fault in the middle of a move (firmware shutdown, held card dropped, `HOME`, catalog still right). The suite builds on the twin after T-0104 and the service after T-0092 and T-0105; add them to what you check first. Run the soak at the qa threshold rates (`lanes/qa/thresholds.md`), not the invented 2 / 1 / 0.5 %. Simulated numbers are written "computed from `[assumed]`", never `[measured]`.

## Amended by R-20261205-0802-synth (2026-12-05)

- ADR-0023 line OP-2 cannot be met without this suite: it is on the critical path to the order point. T-0092 and T-0104 are merged, so the service runs on the default (enclosed) twin behind ICD-03's commands.

## Amendment (R-20261205-1809-synth, 2026-12-05)

T-0042 (merged) gives you `simulation/camera/` (`TwinCamera` on the real `Twin`; use scale 0.25 to 0.5; empty and dark frames are handled). Two cautions from review: no workflow runs `simulation/camera` yet, and the light and glare maps are pasted mirrored across the card's long axis (T-0157 fixes both); do not assert on which side glare falls until it merges.
