# ADR-0017: The demo is the project's blueprint — geometry-true and proven in CI, not physically simulated

Status: Accepted (Tyler, 2026-12-04: "the demo should be a clear blueprint to all sub lanes on the direction and
outcome of the project")
Lanes affected: all; `demo` owns the demo (ADR-0022; `sim` until 2026-12-04), `cad` supplies its geometry.

## Context

The 3D demo (`demo/`, ADR-0014) has become the contract between lanes: it is at the top of the README and every
session is told to fit it. Today it is an illustration: `demo/template.html` draws boxes from the twin's parameters
while the real parts live in `cad/`, the replay uses a flat 12 s per move, three steps are drawn but not simulated,
and nothing checks that the motion it shows is physically possible. One impossibility (an arm retracting into a
47 mm corridor) reached the demo and was caught only because a lane did the arithmetic by hand (ADR-0016).

Tyler asked whether it should become a Blender render with everything in a physics engine.

## Decision

1. **The demo is the blueprint.** It states the direction and the outcome for every lane: what the machine looks
   like, what it does step by step, the numbers lanes share, and how settled each part is. A lane's headline
   decision is not done until the blueprint shows it.
2. **Fidelity means geometric and kinematic truth, enforced by CI.** In order:
   1. *Real parts.* `cad/` exports each part as a mesh plus an assembly manifest; the demo loads those and stops
      drawing parts by hand. A part not yet drawn appears as a marked placeholder, never as a plausible fake (T-0079, T-0080).
   2. *No collisions.* CI sweeps the retriever's real geometry through every recorded move and fails on interference (T-0081).
   3. *Real times.* Move times come from distance, speed and acceleration in the firmware configuration (T-0082).
   4. *Nothing drawn-only.* Every step in the replay is a twin command (T-0063).
   5. *Visible contract changes.* A pull request that changes the blueprint gets before/after pictures and a diff
      of the shared numbers; CI regenerates the README pictures (T-0083).
3. **The blueprint says how sure it is.** Every part and shared number is shown as one of *concept* (assumed),
   *designed* (drawn in `cad/` and passing its checks) or *proven* (bench-measured), and each lane has a panel
   stating its deliverable and the numbers it owns and consumes (T-0084).
4. **No physics engine for the contract.** Rigid-body engines do not model what is uncertain here (suction on a
   card, separating one card from a stack, card-on-card friction, curl, print tolerance) and would give a convincing
   picture that proves nothing. Those stay with the bench tests (`CLAUDE.md`: simulation is not evidence for contact
   physics). Collision checking with a geometry library is allowed and wanted; dynamics are not.
5. **No Blender for the contract.** A photoreal render is presentation. It may be added later for the README and
   the user guide, rendered in CI from the same meshes; it is not a task now.

## Consequences

- `cad` gains an export step and an assembly manifest that other lanes depend on; a part's position is stated once.
- The demo can fail CI for reasons outside the pull request's lane (a collision). That is the point: the failing
  check names the parts and the move, and the lanes involved settle it.
- Until T-0080 lands, the demo still mixes hand-drawn geometry with twin parameters; it says so on the page.
