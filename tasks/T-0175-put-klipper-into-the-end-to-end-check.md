---
id: T-0175
title: Put Klipper into the end-to-end check: replay the suite's command stream through real Klipper and fail on any refused command
lane: sim
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [simulation/e2e/, .github/workflows/sim-e2e.yml, simulation/klipper/, lanes/sim/RECORD.md, lanes/sim/findings/T-0175.md]
claimed_by: R-20261206-0852-worker
---

## Goal

The end-to-end suite (T-0045) runs the real service on the twin by Python calls; Klipper is not in the loop, though the sim report's decision 3 defines the end-to-end check as the service, the twin, the simulated camera and the command stream Klipper accepted, together. G2 needs that. Record the commands each scenario sends and run them through Klipper's batch mode with the real `machine.cfg`.

## Context

- `lanes/sim/findings/T-0045.md` and the review in `sync/runs/R-20261206-0334-synth.md`; `lanes/sim/RECORD.md` decision 3
- `simulation/klipper/` and the `sim-klipper` workflow (batch mode, no Docker; T-0040 first ran Klipper this way); `simulation/e2e/harness.py` (`motion.Link` is where every command passes)
- Agent sessions cannot run Klipper's build locally in every case: use the workflow (ladder rung 2)

## Acceptance criteria

- [ ] Each e2e scenario writes the G-code command stream it sent (ICD-03 names and parameters) to a file
- [ ] A CI job replays every stream through real Klipper batch mode with `simulation/klipper/config/machine.cfg` and fails on any rejected command, unknown parameter or out-of-range move; it is shown to fail on a deliberately bad stream
- [ ] The job is named so its check-run reads `sim e2e` (today it is `test`)
- [ ] `lanes/sim/RECORD.md` decision 3's end-to-end row says what is built and what is not
- [ ] The finding states plainly which parts of G2's first criterion now hold and which do not
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- ICD coverage and new scenarios (T-0176)
- Wall widths other than three columns (T-0177)

Created by R-20261206-0334-synth (2026-12-06).
