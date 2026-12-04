---
id: T-0072
title: Update the motion command set and homing for the enclosed machine
lane: fw
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [simulation/klipper/, docs/interfaces/ICD-03-motion.md, docs/decisions/ADR-0020-lift-homes-upward-on-a-ceiling-switch.md, lanes/fw/findings/T-0072.md]
claimed_by: R-20261204-1533-worker-fw
---

## Goal

The service's state machine and ADR-0016 changed what the firmware must do: new named commands, new travel, home in the well, and a homing order that is safe when the head was left down inside a pocket. Put it in the Klipper config that CI already runs.

## Context

- `lanes/fw/findings/T-0015.md`, `simulation/klipper/` (T-0040)
- `software/service/STATE_MACHINE.md`, `lanes/app/findings/T-0059.md` (fw impacts)
- `docs/decisions/ADR-0016-bin-module-mechanics.md` (X 649 mm, Y 117 mm, Z 141.3 mm, home in the well)
- `lanes/fw/LANE.md`, `lanes/fw/INBOX.md`

## Acceptance criteria

- [ ] `LIFT`, `GOTO_STATION` and a tray-release macro exist and run in the `sim-klipper` job
- [ ] `HOME` raises the lift before the reach axis moves; a test in CI shows the order
- [ ] Travel limits match `simulation/twin/params.py`
- [ ] The double touch is one `PROBE` with samples and tolerance, or the finding says why two commands stay
- [ ] Error strings that distinguish "firmware shut down" from "command refused" are listed for ICD-03
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1503-synth

ICD-03 now exists (`docs/interfaces/ICD-03-motion.md`, Draft, drafted by `sys`); **`fw` owns it**: accept or change its nine command names and six error strings in this task and edit the file (add it to your outputs). `docs/interfaces/README.md` conflict 6 is yours: no document says how the lift finds a safe height with no position when the cup is down in a pocket inside a closed bin (1.9 mm above the beam at travel height). Choose the means (an upward-facing switch on the lift carriage is the obvious candidate), write `[homing_override]`, and run it in `sim-klipper`; if it needs a part or a mechanical change, say so to `mech` and `bom` in Impacts. If it needs an ADR, use ADR-0020 (reserved). Also from `lanes/qa/thresholds.md`: re-home the lift before any height check after its motor has been off (TH-P11); run current 1.0 A (conflict 13).
