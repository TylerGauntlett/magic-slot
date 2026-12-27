---
id: T-0398
title: Leave the feed tray's empty bay alone when recovery finds that tray out, and write T-0377's two corrections into ICD-05
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0377]
needs: none
outputs: [software/service/pickplace.py, software/service/test_pickplace.py, software/service/STATE_MACHINE.md, docs/interfaces/ICD-05-data-model.md, lanes/app/findings/T-0398.md]
claimed_by: R-20261227-1608-worker-T-0398
---

## Goal

After a power cut with the feed tray out, recovery does not take the bay's floor for the height of the pile. T-0377 did this for the tray a card goes to, not for the one it came from.

## Context

- `lanes/app/findings/T-0377.md`, "Found on the way" and "Proposed next tasks"; `software/service/pickplace.py` (`_recover`, `_not_found`, `_tray_in`)
- `software/service/STATE_MACHINE.md` section 7 (what recovery touches); ICD-05 sections 3.5 (the kept height) and 3.6 (recovery's table)

## Acceptance criteria

- [ ] Recovery reads the source tray's switch before it touches that tray. Out: it is not touched, no height is kept from it, and where the card may be is still settled or asked.
- [ ] Tests cut the power at each point of an intake cycle with the feed tray then out, and end with the catalog matching the twin.
- [ ] ICD-05 says that the retrieved tray's kept height rises with a card logged before the look (3.5), and that a tray that is out is neither touched nor doubted unless the
      card had been set down on it (3.6). `STATE_MACHINE.md` agrees.
- [ ] ICD-05 3.6's cause `resolved` also says that the first pocket was touched again and showed whether one card or two had come (T-0403, `STATE_MACHINE.md` section 5, rule 6).
- [ ] `service`, `sim e2e` and `sim pi parity` pass. Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The wait with a card held (T-0377); a tray pulled and pushed back between two reads of its switch.

Created by R-20261224-0412-reviewer (2026-12-24) from review of T-0377 (#494).
Amended by R-20261224-1219-reviewer (2026-12-24) from review of T-0403 (#513): the line on `resolved`.
