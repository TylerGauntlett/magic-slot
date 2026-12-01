# ADR-0001: Storage and retrieval concept

Status: Accepted (G0, 2026-12-01)
Lanes affected: all
Needs human approval: yes (G0)

## Context

"Retrieve any specific card" conflicts with "store thousands of cards compactly".

## Options

| Option | For | Against |
| --- | --- | --- |
| A. Sort into category bins | Simple, dense | Cannot retrieve a named card |
| B. One slot per card | Instant access | Furniture-sized at thousands of cards |
| C. Ordered stacks, one top-pick suction picker | Dense, one mechanism for intake and retrieval | Retrieval is sequential digging |
| D. Ordered stacks, roller feeder per pocket | Faster per card | A motor and tuned feeder per pocket |

## Decision

C, as described in `docs/ARCHITECTURE.md` (spec v0.3). D is the fallback if bench data shows C is too slow or unreliable.

## Consequences

Retrieval speed depends on seconds per move, pocket depth and placement policy; these are measured in B-002 and simulated in T-0019. The catalog must be an ordered, logged model of every pocket.
