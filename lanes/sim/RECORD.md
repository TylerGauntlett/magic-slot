# Lane report — `sim`

Status: Draft
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

## Summary

_Three to five sentences: what this lane delivers, how far it has got, and the one thing Tyler should look at first._

## Headline decisions

### 1. What is simulated, and with which tools

_Not yet decided. Starting proposal in `docs/decisions/ADR-0007-simulation-stack.md`._

### 2. What simulation is trusted to prove, and what still needs a bench test

_Not yet decided._

### 3. The integration test suite that must pass before hardware is ordered or built

_Not yet decided._

## Free to change without re-approval

_List the incremental detail agents may keep refining._

## Would need re-approval

_List what counts as changing a headline decision above._

## Supporting ADRs and findings

- `docs/decisions/ADR-0007-simulation-stack.md`

## What is proven, and how

_Each claim the lane relies on, with how it was shown: test, CI job, simulation run, verified source, or bench result._

## Judgment calls

_Choices made on Tyler's behalf that he may want to override: what was chosen, the alternative, the cost to switch._

## Waiting on the physical world

_Bench requests and orders this lane needs, and the `[assumed]` values it is using until then._
