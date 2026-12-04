---
id: T-0071
title: Add tray switches, the tower's track motor and the cable loops to the electrical design
lane: elec
phase: F1
status: todo
priority: 2
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0005-controller-and-power.md, lanes/elec/findings/T-0071.md]
claimed_by:
---

## Goal

The enclosed machine added inputs and moved a motor. Update the pin count and wiring plan so the control board still has room, and say where the barrel jack and boards mount in the drawn base.

## Context

- `docs/decisions/ADR-0005-controller-and-power.md`, `docs/decisions/ADR-0012-f1-reconciliation.md`
- `docs/decisions/ADR-0016-bin-module-mechanics.md` (track motor in the tower base, three cable loops)
- `lanes/app/findings/T-0059.md` (three tray switches the service can read)
- `lanes/cad/findings/T-0065.md` (base ports)
- `lanes/elec/LANE.md`, `lanes/elec/INBOX.md`

## Acceptance criteria

- [ ] Pin table lists every input and output with the pin it uses on the SKR Mini E3 V3.0 or the Pi, including the tray switches, and shows spare pins
- [ ] Series or separate tray switches decided with `mech`'s T-0069 in mind (cheapest to reverse if T-0069 is not merged yet)
- [ ] Cable lengths through the three loops estimated with the working shown
- [ ] Positions wanted for the barrel jack and board mounts in the base proposed to `cad`
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1503-synth

ICD-02 now exists (`docs/interfaces/ICD-02-electrical.md`, Draft); **`elec` owns it**. It puts one series tray loop on Pi GPIO 17 `[assumed]` (conflict 5): confirm it or move it to a board input, and edit the ICD. O-001 buys two S-015 switches; say in Impacts how many more the trays need.
