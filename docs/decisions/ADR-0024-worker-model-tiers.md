# ADR-0024: Workers run on two model tiers, Opus by default and Fable for the hard tasks

Status: Accepted (Tyler, 2026-12-04: "I am frequently hitting usage caps. Worker tasks should start using a mixture
of opus and fable to more efficiently completely work.")
Lanes affected: all (process)
Tier: headline (process)

## Context

Every worker ran on Fable. Fable is the stronger and costlier tier, and worker runs started failing with
"usage limit reached" (the 21:23 UTC run on 2026-12-04). Most tasks are bounded — a lookup, a test, a CI job, a
part drawn to a decided spec — and do not need the top tier.

## Decision

1. Each task may carry `model: opus` or `model: fable`. Absent means `opus`. `board.py validate` rejects other values.
2. Two scheduled tasks: `magic-slot worker` runs on Opus and picks with `--model opus`; `magic-slot worker fable`
   runs on Fable, less often, and picks with `--model fable`. Neither takes the other's tasks, so Fable is never spent
   on Opus work.
3. The synthesizer (still on Fable) sets `model: fable` only when a task:
   - drafts a lane's architecture record (ADR) or lane report, or changes a headline decision;
   - integrates three or more lanes (the blueprint/demo geometry, cross-lane reconciliation);
   - goes back to `rework` after an Opus run fell short on reasoning rather than on access or missing data.
   Everything else is `opus`. Aim for roughly one Fable task in four.
4. `lock.py capacity` names each lane's tier: `NEXT: fire worker for lanes: cad (fable), bom (opus)`. A finishing run
   fires `magic-slot worker` for an opus lane and `magic-slot worker fable` for a fable lane.

## Consequences

- Cheapest to reverse: set every task to `fable` (or point both scheduled tasks at one model) to go back.
- A Fable task waits for the Fable worker's schedule or a chain; if that queue starves the lane, the synthesizer may
  downgrade the task to `opus` and record it as a judgment call.
