---
id: T-0581
title: Settle how the cover loop's 28 AWG wire goes into a lever connector, and take its way round the deck wall into cable_runs.py
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0573]
needs: none
outputs: [docs/decisions/ADR-0019-wiring-and-protection.md, docs/interfaces/ICD-02-electrical.md, lanes/elec/scripts/cable_runs.py, release/guide/ASSEMBLY.md, human/bench/B-002-pick-rig.md, lanes/elec/findings/T-0581.md]
claimed_by: R-20261231-0405-worker-T-0581
---

## Goal

Two wires of the cover loop, `W15` left and right, go into lever connectors in assembly step 6.11. ADR-0019 decision 3 has every lead under 24 AWG folded once, and shows the arithmetic for 26 AWG only. A 28 AWG wire folded once is about
0.18 mm², under the connector's 0.2 mm². After this task the ADR, the guide and the pull test say the same thing about it, and the script that computes the loop's lengths takes the way the guide takes.

## Context

- `lanes/docs/findings/T-0573.md`: Evidence (rows "Pi base and board base", "Straight across the floor", "28 AWG") and Impacts, `elec`
- ADR-0019 decision 3, "Joins"; B-002 step 36 (c), which tries S-030's or S-035's wire and not S-077's
- `release/guide/ASSEMBLY.md` step 6.11 (fold in half; in three only if it slips out) and step 6.2; the table in step 2.11 (BL and Return along the front of the deck wall, round its three posts)
- `cable_runs.py` (BL and BR, `BASE_SPARE`) and ICD-02 section 6, rows "Wire" and "The base's two wires on the plug's lead"

## Acceptance criteria

- [ ] ADR-0019 decision 3 says how a 28 AWG wire goes into a 221-412, with the area worked out from S-077's strands; step 6.11 says that from the start and not only under "If not".
- [ ] B-002 step 36 (c) tries S-077's own wire that way.
- [ ] `cable_runs.py` takes BL and Return round the deck wall's posts in the Pi base and the board base, from `cad`'s constants; ICD-02 section 6 says so. The cut lengths hold, or the guides' tables, ICD-02 and S-077's row change with them.
- [ ] `elec cables`, `guide pages`, `bom`, `release checks` and `board` pass.
- [ ] Evidence tags; finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- A groove in the deck wall's front face (`cad`'s inbox). Other wires' joins.

Created by R-20261231-0225-reviewer (2026-12-31) from the review of T-0573 (#811).
