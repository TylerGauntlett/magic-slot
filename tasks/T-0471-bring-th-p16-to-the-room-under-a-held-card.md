---
id: T-0471
title: Bring the bench mark for a hanging card (TH-P16) to the room ICD-01 leaves under a held card
lane: qa
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/qa/thresholds.md, human/bench/B-002-pick-rig.md, lanes/qa/held_card_hang.py, lanes/qa/release_checks.py, lanes/qa/findings/T-0471.md]
claimed_by: R-20261226-1215-worker-T-0471
---

## Goal

Two lanes state different numbers for the same gap. `lanes/qa/thresholds.md` TH-P16 passes a held card whose lowest point hangs up to 1.5 mm below the cup's lip plane (B-002 step 38). Since T-0247, ICD-01 section 4 budgets the lift tower standing lower than column 0 and takes the rest from the room under a held card: in its worst case only 1.07 mm fits, with 0.07 mm left (C-2067). A card that passes the bench at 1.4 mm could then drag in the built machine. Make the bench mark and the budget agree, without loosening either to pass.

## Context

- `lanes/qa/thresholds.md`, row TH-P16 and section 9 (who writes a verdict); `human/bench/B-002-pick-rig.md` step 38 and its Record line (read `Status:` first: `requested`, so the page may change)
- `lanes/mech/lift_tolerance.py`, "TOWER LOW" and `CARD_CURL_NEEDED_MM`; ICD-01 section 4; `lanes/mech/findings/T-0247.md`, the margins (0.03 mm of lever overtravel, 0.07 mm under a held card, on `[assumed]` terms)
- Review note T-0460: with the tower high, 0.12 mm is left over the reach drive; B-003 decides whether the worst case is ever met
- Every figure here is `[assumed]` or computed from assumed until B-002 and B-003 measure; simulation is not evidence for card curl

## Acceptance criteria

- [x] The finding states both numbers with their sources and says which cases each covers (tower level with column 0, tower low, tower high).
- [x] TH-P16 is one of: a single mark that holds in ICD-01's worst case; or two marks (pass, and "pass only if the tower stands within x of column 0") with what the builder then measures. The choice is a judgment call with its cost to switch.
- [x] B-002 step 38 and its Record line follow the mark; `release checks` and the bench page's checks pass.
- [x] If the honest mark cannot be met by a curled card at all, the finding says so and proposes the mech or cad task (more room, or a limit on `dz_max`), without changing `lift_tolerance.py` here.
- [x] mech's and fw's inboxes get the result. Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing ICD-01, `lift_tolerance.py` or the firmware's `dz_max`. The first-build bench page (still a proposal).

Created by R-20261226-0603-synthesizer (2026-12-26): review note T-0247, a contradiction between mech's budget and qa's mark (protocol step 4; C-2106).
