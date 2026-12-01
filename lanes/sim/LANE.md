# Lane `sim` — Simulation and integration testing

## Scope

A digital twin of the whole machine that runs inside an agent session and in CI, so every lane's output
can be integration-tested together without hardware: CAD assembly checks, simulated motion controller,
simulated machine state with injected faults, synthetic camera, and the real service and planner on top.

## Key questions for F1

- Which tools run headless in an agent session (no Docker daemon there) and which only in CI?
- What can simulation prove, and what can only a bench test prove?
- How do bench results flow back to make the twin more truthful?

## Working agreements

- Read `INBOX.md` before starting any task in this lane.
- The twin implements the ICDs, nothing else. If a lane needs behaviour the ICD does not describe, the ICD changes first.
- Simulation never substitutes for a bench test on contact physics (suction, friction, card curl, print tolerances).
  It narrows what the bench must test and replays what the bench measured.
