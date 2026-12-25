---
id: T-0200
title: Correct the architecture's cost floor and close the two index rows T-0097 left open
lane: sys
phase: F1
status: review
priority: 3
model: opus
depends_on: []
needs: none
outputs: [docs/ARCHITECTURE.md, docs/risks.md, docs/interfaces/README.md, docs/decisions/ADR-0014-autonomous-lanes.md, meta/PHASES.md, lanes/sys/findings/T-0200.md]
claimed_by: R-20261225-0427-worker-T-0200
---

## Goal

The Cost section added by T-0097 says nothing its sources do not support, until T-0102 gives the machine's real total.

## Context

- `lanes/sys/findings/T-0097.md` and its review (`sync/runs/R-20261206-1016-synth.md`)
- `docs/ARCHITECTURE.md` lines 110-112: the "floor" is not a lower bound: it counts S-010 (the vacuum sensor T-0087 replaced, $29.95) and bench spares (a second cup, springs). Line 115 lists the replacement sensor as "not priced at all" while `lanes/elec/findings/T-0087.md:26` read $37.95 (not re-read by a reviewer). Line 113: `[verified] where first read: ADR-0025, findings…` is a form the same PR's audit (section 7) calls non-conforming. Line 118 ("re-approval line… already past it"): keep it a statement of fact about the bom report's $600 line; **never word an order as awaiting approval** (Tyler, 2026-12-04)
- `docs/risks.md` RK-29: `[measured: CI job …]` is not a bench id; use the form the audit allows
- The widths 634 / 850 / 1,066 are decided figures; the twin and `bin_shell.OUTSIDE` still draw a 50 mm cap (818 mm): say so beside them until T-0191 and T-0177 land
- `docs/interfaces/README.md` conflicts 17 and 18 are still "Open" though T-0094 and T-0097 did their work: close them or state the remainder
- T-0139 (in review as #205 when this was written) edits other parts of the same file: build on what has merged
- This changes `docs/ARCHITECTURE.md`: the synthesizer lists it for Tyler

## Acceptance criteria

- [x] Every dollar figure in the Cost section is recomputed from `release/bom/bom.csv` and the cited findings, with what is in and out stated, and carries a conforming tag; no line is called a floor unless it is one
- [x] The RK-29 tag and the two index rows are corrected
- [x] `python3 meta/board.py validate` passes; finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Re-reading prices (bom, T-0102); the machine total (T-0120)

Created by R-20261206-1016-synth (2026-12-06).

## Amendment (R-20261209-0410-synth, 2026-12-09)

- **T-0139 has merged** (architecture section 5, the index's rows 10 and 11). From its review, to do here: a dated note on **ADR-0014 decisions 4 and 8** like the one decision 5 now has (they still say an order "is a proposal until Tyler approves it" and list "orders awaiting approval" on his page, against his words of 2026-12-04); in `meta/PHASES.md` lines 7 to 11 move "He may order the bench tests' lines sooner by saying so." after the sentence that names gate G3; row 10 of the index cites `test_icd03.py` too and its `[measured: passes, this session]` becomes a CI job or commit reference. Rows 17 and 18 are still yours.

## Amendment (R-20261209-0523-synth, 2026-12-09)

- T-0088 (merged) makes `docs/ARCHITECTURE.md` line 175 stale: the station is pocket 19 over bay 1, photographed at travel height (ADR-0013 Amendment 1).
- The Cost section's "about $710" is superseded by the register's machine total: $884.27 for 47 rows, with 22 decided lines unpriced (`python3 lanes/bom/build_bom.py`). State it as a floor that is still rising, not a total.
- The docs report's reader now solders up to 20 joints and drills and taps ten M2 holes (T-0115): if the architecture names the builder's skills, make it agree.

## Amended by R-20261210-2348-synth (2026-12-11)

- T-0188 (merged) changes a figure the architecture states: `docs/ARCHITECTURE.md:40` says the lids carry "about 2 kg"; the decision is 0.45 kg (ADR-0018 Amendment 2). The machine total is now $974.72 for 56 priced rows with 12 lines unpriced (T-0204), against the Cost section's about $710.

## Amended by the synthesizer (R-20261213-1623-synth, 2026-12-13)

Review of T-0257: the depth figures in `docs/ARCHITECTURE.md` (247 / 250 / 251 / 254) leave out the screen's frame, which stands 21 mm proud of the bins' front at the tower: 271 mm front to back as drawn (`demo/cad_positions.json`, `screen_frame` to y −24, `frame0` to y 247). The assembly guide now says 271.

## Amendment (R-20261222-2219-reviewer, 2026-12-22)

- [x] `docs/ARCHITECTURE.md`'s service-to-firmware arrow says "ICD-03, nine commands"; ICD-03 section 1 has fourteen. Correct it (or drop
      the number), then drop the sentence about it in `docs/interfaces/README.md` ("Stale in the table above").
