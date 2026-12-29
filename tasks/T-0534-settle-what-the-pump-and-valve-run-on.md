---
id: T-0534
title: Settle what the pump and the valve run on, or name a pair whose 24 V rating is published, before the one order
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0502]
needs: none
outputs: [docs/decisions/ADR-0002-pick-head.md, release/bom/bom.csv, lanes/elec/RECORD.md, lanes/mech/findings/T-0534.md]
claimed_by: R-20261229-1643-worker-T-0534
---

## Goal

ADR-0002 chose Opulo's 24 V pump and valve set. The set is no longer sold (404 on 2026-12-29); S-007 is now the maker's v4 pump and v4 valve, whose pages give no voltage, no port and no size. The wiring, the
board's outputs and the pump's seat all rest on 24 V, and B-002, which would measure it, comes after the order. After this task the order names a pump and a valve whose voltage is read, not assumed.

## Context

- `lanes/bom/findings/T-0502.md`: "Evidence" (what the two pages say and do not), "Impacts" and the first judgment call
- `docs/decisions/ADR-0002*.md`: the table row P1, "Decision", and the comparison pair P2 (5 to 6 V)
- `docs/interfaces/ICD-02-electrical.md` section 2 (E0 for the pump, 12 W; FAN0 for the valve, 5 W), W06 and W07: what a replacement must fit
- The maker's design is open hardware: look for the v4 parts' numbers (ASM-0083, PNU-0015) in its published bill of materials and board files. Search first; fetch only URLs a search returned or that are in the repository
- `human/bench/B-002-pick-rig.md` steps 1 and 3; T-0413 and T-0414 seat and pipe the pump after that measurement

## Acceptance criteria

- [ ] The voltage of both v4 parts and the valve's three ways are `[verified: <url>, <date>]` from the maker, or a pump and a valve with published 24 V ratings and a price replace them in ADR-0002 and the register.
- [ ] Current or power is read or bounded and held against E0 and FAN0 in ICD-02; what stays unknown is `[assumed]` and named in B-002.
- [ ] ADR-0002 says the set is gone and what stands in its place (an amendment), and every page that still names or prices the set follows: `lanes/elec/RECORD.md`'s part table, ADR-0012's row if it misleads, the
      assembly guide's parts lines, B-002's part row. B-002 has the labels read before the parts are powered.
- [ ] The blueprint still shows the right pump, or the finding says why its drawing stands.
- [ ] `bom`, `release checks`, `guide pages` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Drawing the pump's seat to size (T-0413). Asking the seller: if only the seller can say, choose the pair with a published rating. Ordering anything.

Created by R-20261229-1517-reviewer (2026-12-29) from T-0502's finding (#746).
