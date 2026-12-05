---
id: T-0062
title: Plan whole decks with copy choice on a realistic collection
lane: app
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [software/planner_sim/, lanes/app/findings/T-0062.md]
claimed_by: R-20261205-1826-worker-app
---

## Goal

T-0019 assumed every card unique. Real collections hold several copies of common cards, so a deck pull can choose which copy to take. Extend the retrieval simulation with copy choice and station visits (ADR-0013), on a realistic collection and real decklists, and report the first-pull time. This is the cheap half of retiring RK-13.

## Context

- `lanes/app/findings/T-0019.md`, `software/planner_sim/`, `docs/risks.md` RK-13
- `lanes/elec/findings/T-0053.md` (verify-at-station move about 7 s)
- `lanes/app/LANE.md`, `lanes/app/INBOX.md`

## Acceptance criteria

- [ ] Copy choice and station visits implemented and tested
- [ ] First-pull and repeat-pull times reported for at least three real decklists, across 12, 20 and 30 s per move
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0545-synth from the findings merged on 2026-12-04.

## Added by R-20261204-1503-synth

From T-0023 (conflict 9): the twin reserves two scratch pockets on the top level; ADR-0016 asks for one per level so a dig never crosses levels. Measure the cost of cross-level digs and recommend the roles. From T-0075: read `service_inflight` with `placement` for the truth during a job.

## Added by R-20261204-1757-synth

- Treat the printing of a `name_only` card as unknown when choosing copies (`lanes/vision/findings/T-0073.md`).
- Prefer the feed tray's level when choosing where to file: the bottom level costs about 5.5 s more per card on assumed speeds. The twin's data favours one scratch pocket per level (a three-card dig in 84 s against 125 s); see `lanes/sim/findings/T-0063.md`.

## Amended by R-20261204-1903-synth (2026-12-04)

From T-0090: on the twin's assumed speeds, 100 cards in 30 min (TH-T1) is met only if filing fills the top level first (35.3 min spread evenly); 18 s per card is now a mean, not a per-card limit. Make top-level-first the filing order, or show another order that meets TH-T1.

## Amended by R-20261205-0041-synth (2026-12-05)

From T-0082: the flat seconds-per-move bracket is gone. Price every planned move with `simulation/twin/movetime.py: card_move_s` (import it; do not copy its numbers) in `software/planner_sim/experiments.py` and the deck planner, and report times on it instead of "12, 20 and 30 s per move". Choose the scratch pocket on the source pocket's own level: on the twin one scratch pocket per level cuts a first pull from 22.0 h to 18.0 h and the level changes from 4,103 to 129 (`simulation/twin/TIMES.md`). Re-run `relocate` order too; T-0082 did not. Filing at 85 % full now reads 32 min top level only, 41 min bottom only, all `[assumed]`.

## Amended by R-20261205-0802-synth (2026-12-05)

- From T-0092: reprice `STATE_MACHINE.md` section 6 with `movetime.card_move_s` and the station's photo time (it still uses 12 s a move); let the soak harness keep two empty trusted pockets; remove "ICD-03 will fix them" near line 83. The finding's sentence that a 0.65 mm margin "clears place error (0.75 mm)" is wrong as written (the margin is vertical, against 0.05 mm touch noise).
