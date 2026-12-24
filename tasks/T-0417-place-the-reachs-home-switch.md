---
id: T-0417
title: Place the reach's home switch and draw its seat
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0400, T-0408]
needs: none
outputs: [docs/interfaces/ICD-01-mechanical.md, docs/decisions/ADR-0016-bin-module-mechanics.md, cad/parts/beam_root.py, lanes/mech/findings/T-0417.md]
claimed_by: R-20261224-1906-worker-T-0417
---

## Goal

The switch that tells the machine where the reach's zero is has a place, a seat and something that presses it. ICD-02 has it "on the beam root clamp"; T-0400 found that nothing draws it. `HOME` cannot work without it, so it comes before the order point.

## Context

- `lanes/elec/findings/T-0400.md` (the lugs' table and Proposed next tasks); ICD-02 sections 2 and 8 (`W11`); ADR-0016 Amendment 4 for how the lift's and the X home switches were done
- `cad/parts/beam_root.py`, `cad/parts/pick_head.py`; T-0408 moves the beam and the rail when the belt is tightened, so the seat follows what it draws
- `demo/components.json` `y-home-switch`; first `grep` the lanes' findings for the reach's homing, in case a place was already decided and never drawn

## Acceptance criteria

- [ ] The switch's place, its trip point against the reach's zero and its overtravel are stated with tolerances, and still hold wherever the beam stands after tightening.
- [ ] The seat is drawn in a print that exists, with fixings from the register; the lugs have room for two turns of tape and the wires a way to the chain.
- [ ] A check fails if the switch is not pressed at home, is pressed past its limit, or meets the head, the belt or the shell elsewhere in the travel.
- [ ] The blueprint shows it in place; ICD-01 and ICD-02 agree; `cad`, `demo`, `sim twin` and `board` are green.
- [ ] Finding written with evidence tags, Impacts (elec, fw, docs, bom), Proposed next tasks and Judgment calls (do not number calls yourself).

If it is too much for one session, place it here and leave the drawing as a `cad` task.

Created by R-20261224-1021-reviewer (2026-12-24) from review of T-0400 (#512).
