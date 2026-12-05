---
id: T-0096
title: Write down which document wins and what the G2 freeze covers (ADR-0021), and bring the interfaces index up to date
lane: sys
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0021-authority-order-and-freeze.md, docs/interfaces/README.md, docs/interfaces/ICD-03-motion.md, lanes/sys/RECORD.md, lanes/sys/findings/T-0096.md]
claimed_by: R-20261205-0133-worker
---

## Goal

The sys report proposes an order of authority (Tyler's decisions, then a bench measurement, then the ICD, then the owning lane's newest ADR, then everything else) and says the G2 freeze covers names, shapes, frames and pin tables but not assumed values. Today that lives only in a lane report. ADR-0017 calls the demo the blueprint, and the proposal deliberately leaves the twin and demo out of the order: reconcile the two in an ADR, then bring the index of conflicts up to date.

## Context

- `lanes/sys/RECORD.md` decision 2, `lanes/sys/findings/T-0030.md` (J-2, J-3)
- `docs/decisions/ADR-0017-demo-is-the-blueprint.md`
- `docs/interfaces/README.md` (the 14 conflicts)
- Findings T-0063, T-0066, T-0067, T-0073 under `lanes/*/findings/` (what each closed or opened)
- `lanes/sys/LANE.md`, `lanes/sys/INBOX.md`

## Acceptance criteria

- [ ] ADR-0021 states the order and the freeze rule, and says in one paragraph how it sits with ADR-0017 (what the blueprint is the authority for, and what it is not)
- [ ] `docs/interfaces/README.md`: conflict 14 closed; 1 and 3 closed on the twin side with what remains; 10 closed; new rows for the tray floor (9.0 against 4.8 mm), the lift tolerance (±2 mm against 1.9 and 2.0 mm), outside depth (244 against 247 mm) and ICD-06's `candidates` shape, each with an owner and the task that settles it (T-0094, T-0097)
- [ ] ICD-03's Verification section gives the real test counts and how they are obtained, so it cannot go stale silently
- [ ] `lanes/sys/RECORD.md`: the lines overtaken by T-0066 (the architecture is now v1; 28 risks) are corrected, and "about 4,000" in the re-approval threshold is a number; status stays Proposed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1757-synth from the findings merged on 2026-12-04 (T-0030, T-0066).

## Amended by R-20261204-1828-synth (2026-12-04)

From T-0072: conflicts 6 (homing in a closed bin) and 13 in `docs/interfaces/README.md` are closed by ADR-0020.

## Amended by R-20261204-1903-synth (2026-12-04)

From this run's merges, for the interfaces index and ADR-0021: conflicts 7 and 12 are closed on the qa side (T-0090); ICD-01 section 5's note and ICD-05 section 3.6 (0.15 mm missing) are stale; ICD-06, the index, the vision report and inbox still cite TH-R1 and TH-R2 by their old names. Say whether lane `demo`'s motion collision check (T-0081) is part of the G2 gate: the qa report names it, the sim report's gate list names only cad's static check. Mark ADR-0007 as decided by the sim report. Say in ADR-0021 which of `cad/assembly.py` and `demo/components.json` states a part's position (cad's manifest, per the demo report). The rule that only the synthesizer or a human-assist session writes a bench status `passed` (`thresholds.md` section 9) belongs in `meta/PROTOCOL.md`: add it.
