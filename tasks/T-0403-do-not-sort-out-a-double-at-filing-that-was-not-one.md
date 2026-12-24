---
id: T-0403
title: Do not sort out a double at filing that was not one, so that a touch read one card high cannot put a card in the catalog twice
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0389]
needs: none
outputs: [software/service/pickplace.py, software/service/test_pickplace.py, software/service/STATE_MACHINE.md, simulation/e2e/, lanes/app/findings/T-0403.md]
claimed_by: R-20261224-0856-worker-T-0403
---

## Goal

When one card is filed and the touch reads one card high, `Machine.intake` takes it for a double and moves the top card to the second pocket through the camera. If there was only one card,
the catalog then holds it twice and both pockets are marked verified: a wrong catalog that nobody is told of. `transfer` has a check for this (`source_denies_double`); `intake` has none.

## Context

- `lanes/sim/findings/T-0389.md`, "Fault 2" (how often, by touch noise); `software/service/pickplace.py` `intake`, `_resolve_top`, `_confirm_double`
- `STATE_MACHINE.md` section 5 (rules for doubt) and wherever `_resolve_top` is used besides filing; `lanes/qa/thresholds.md` TH-H2

## Acceptance criteria

- [ ] After the top card has left it, the first pocket is touched again. As high as before the filing means one card: its row moves to the second pocket and no new card appears.
      One card higher means a true double, as now. Anything else leaves both pockets in doubt.
- [ ] A test plants a reading one card high with no double, at filing and at every other caller of `_resolve_top`; each fails on today's code or the finding says why that caller is safe.
- [ ] A power cut between the second card's move and the new touch ends with the catalog right or a pocket in doubt, never silently wrong.
- [ ] The finding repeats T-0389's count of silently wrong pockets at 0.030, 0.040 and 0.050 mm of touch noise and says what is left; the time the extra touch costs is stated.
- [ ] `service`, `sim e2e` and `sim pi parity` pass. Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Three-sample touches (TH-H2's condition between 0.030 and 0.050 mm); an extra card on the retrieved tray (T-0402).

Created by R-20261224-0639-reviewer (2026-12-24) from review of T-0389 (#495).
