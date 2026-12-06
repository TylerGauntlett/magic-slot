# ADR-0022: A dedicated `demo` lane owns the blueprint, at the top of the queue

Status: Accepted (Tyler, 2026-12-04: "the demo high fidelity lane is one of the most important early as it aligns all
other lanes. Move this to the top of the worker queue to be picked up next.")
Lanes affected: `demo` (new), `sim`, `cad`; all lanes read the blueprint.
Tier: headline (process)

## Context

ADR-0017 made the demo the blueprint and gave it to `sim`, which runs one worker at a time and also owns the twin,
the simulated controller and camera and the end-to-end suite, so the blueprint work would land "over several runs".
The blueprint also showed only the printed shell and the retriever's motion. Tyler wants it to show the full build —
motors, belts, the screen, the power adapter and the rest — so each lane can see how its pieces fit with the others.

## Decision

1. **New lane `demo`** owns `demo/` and `simulation/blueprint/`. `sim` keeps the twin. Because the run lock is one
   worker per lane, blueprint work now runs alongside `sim` instead of queueing behind it.
2. **Priority 0** is added to the board: the top of the queue, picked before priority 1. It is Tyler's "pick this up
   next"; agents do not assign it themselves.
3. **Moved to `demo`**: T-0080 (P0), T-0081 (P0), T-0083 (P1). **New**: T-0103 (P0), every part of the full build in
   the blueprint. **Raised**: sim's T-0082 to P1. cad's T-0079 and T-0068 (which T-0080 and T-0081 wait on) stay P1: they are already
   next in `cad`, and a P0 there would put them ahead of T-0103 in an unnamed pick.
4. **Stay in `sim`**: T-0063 and T-0084, already in flight when this was decided.
5. **Screen.** *Superseded on 2026-12-05 by [ADR-0025](ADR-0025-screen-on-the-machine.md): Tyler asked for a screen
   on the machine (override O-2, requirement R14). The text below is kept as the record of what was decided then.*
   The architecture has no screen on the machine: the companion app is a web app served by the Pi and
   used from a phone or browser (`docs/ARCHITECTURE.md`). The blueprint shows that as it is rather than inventing a
   display. Adding a screen to the machine would be a requirements change for Tyler.

## Consequences

- `demo` and `sim` both touch `demo/build.py` and `demo/template.html` while T-0084 and T-0063 are open; whichever
  merges second rebases.
- A finishing run that fires workers in `lock.py capacity` order now reaches priority-0 work first.
