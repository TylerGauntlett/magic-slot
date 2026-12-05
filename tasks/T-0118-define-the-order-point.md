---
id: T-0118
title: Define the order point: what "integration tested and plans final" is checked by, and re-plan the phases around one order
lane: sys
phase: F1
status: claimed
priority: 1
model: fable
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0023-one-order-at-the-order-point.md, meta/PHASES.md, lanes/sys/RECORD.md, lanes/sys/findings/T-0118.md]
claimed_by: R-20261205-0754-worker
---

## Goal

Tyler approved the O-001 parts list on 2026-12-04 and said he will place **no order until all parts are fully integration tested and the plans are final**, so that parts can still be swapped. The phases were written for the opposite order of events: G3 rests on bench results that need bought parts, and the bench orders were meant to arrive during F1 and F2. Decide, as an ADR, what the "order point" is and how it is checked, and bring `meta/PHASES.md` into line so no gate waits on something that cannot happen before it.

## Context

- Tyler's words: `human/orders/order-01-bench.md` ("Tyler's approval") and `sync/runs/R-20261204-2310-human-assist.md`, `R-20261204-2314-human-assist.md`. He also said: do not show an order as "awaiting approval"
- `meta/PHASES.md` (F2 to F4 exit criteria; "Physical-world loop"), `human/GATES.md`, `meta/PROTOCOL.md` (synthesizer step 5)
- `lanes/sim/RECORD.md` (the hardware gate: a named set of CI checks green at one commit; today it "gates G2 and the machine order, not O-001 or O-002", which no longer fits)
- `lanes/qa/RECORD.md` decision 3 and `lanes/qa/thresholds.md` (every threshold is `[assumed]` until a bench test)
- `lanes/bom/RECORD.md` (staged orders), tasks T-0086, T-0102, T-0119, T-0120
- The synthesizer's working reading, call C-122 in `human/REVIEW.md`: the order point is G2 ticked, the sim report's hardware gate green at one commit, CAD v1 of every printed part passing CI, every part of the machine and the bench tests in the register with a price read within 30 days, and the three guides drafted for every part. Confirm it or replace it
- Bench work that needs nothing bought still runs at any time: B-003, B-004, B-005
- `lanes/sys/LANE.md`, `lanes/sys/INBOX.md`

## Acceptance criteria

- [ ] ADR-0023 defines the order point as a checklist where every line names the CI check, file or gate that shows it; it says who declares it reached (the synthesizer, in `human/REVIEW.md`) and that only Tyler places the order
- [ ] It says what "integration tested" means before any part exists (simulation is evidence for logic and geometry, never for contact) and names plainly what stays unproven when he orders
- [ ] `meta/PHASES.md` is amended so that no agent gate needs a result that only bought parts can give before the order point; bench tests with bought parts (B-001, B-002) are placed after it; the wording "approved by Tyler there" in the physical-world loop matches his decision
- [ ] It says what happens to a part the bench then fails (a second, smaller order; who proposes it) so "one order" is honest
- [ ] The sim, qa and bom reports' statements that disagree are listed in the finding as proposals to those lanes, not edited
- [ ] `lanes/sys/RECORD.md` carries the change; it stays at Proposed
- [ ] No gate is ticked and no order is marked placed or approved
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Ticking any gate; editing `human/GATES.md` ticks or `human/orders/`.
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0041-synth from Tyler's decision recorded on 2026-12-04.

## Amended by R-20261205-0156-synth (2026-12-05)

Tyler said more about integration on 2026-12-05 (`human/REVIEW.md` section 0, override O-4): "This is a integration
env that shows the real dimensions of the pieces and the functionality", of the demo. Read with his 2026-12-04
words ("fully integration tested and plans finalized"), the order point should include **the blueprint showing
every part at its real size and doing its real job, with the collision sweep green** (T-0081, part of G2 by
ADR-0021 decision 6). Say so in ADR-0023 or say why not. ADR-0021 is merged and accepted; build on its freeze rule.
