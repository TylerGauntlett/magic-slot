# Digest

Rewritten by the synthesizer every run. Last update: 2026-12-01 (G0 recorded).

## Where we are

Phase **F1 Discover**. G0 is ticked. Next gate: **G1** (lane concepts + bench parts order).

## What is settled

- Baseline concept: stacked-pocket wall, one suction picker (ADR-0001, accepted).
- **MVP is the 3 × 2 wall**, not a single block: modularity must be proven by the first build.
- Minutes-per-card retrieval is acceptable for the MVP.
- No budget ceiling; prefer reasonably cheap parts.
- The repo is agent-owned: the synthesizer merges passing PRs. Gates and purchases still need Tyler's say-so.

## What is in motion

- 14 tasks are ready across all lanes (see `BOARD.md`). Nothing designed in detail, bought or printed yet.

## Waiting on Tyler

- Nothing.

## Cross-lane watch list

- Every dimension, speed and cost in `docs/ARCHITECTURE.md` is `[assumed]` until verified (T-0001) or measured.
- Multi-block alignment (joints, track continuity across blocks, column stacking) is now an MVP concern for `mech` and `cad`, not a later one.
- Each lane has an architecture record (`lanes/<lane>/RECORD.md`) that Tyler must approve before the lane is complete; incremental decisions proceed without him. Records are drafted by T-0030 to T-0039 and proposed at G1.
- New `sim` lane builds a digital twin for integration testing (ADR-0007, T-0040 to T-0046). No Docker daemon in agent sessions: container-based tools run in CI only. SolidCraft is a CAD/assembly candidate to be evaluated in T-0012.
