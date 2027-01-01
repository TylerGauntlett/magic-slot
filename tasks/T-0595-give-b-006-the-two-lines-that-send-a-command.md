---
id: T-0595
title: Give B-006 the two lines that send Klipper a command and read its answer, and take "console" out
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0546]
needs: none
outputs: [human/bench/B-006-base-joint.md, software/service/moonraker_live/pick_rig.py, lanes/qa/findings/T-0595.md]
claimed_by: R-20270101-2330-worker-T-0595
---

## Goal

B-006 tells a person to run commands "in the console", and this machine has none. A mistyped command is also answered `ok` while nothing happens. After this task the page says where each command is typed and how
Klipper's answer is read, as B-002 does since T-0546.

## Context

- `human/bench/B-002-pick-rig.md`, "How to send Klipper a command" (`gc`, `said`); `lanes/sim/findings/T-0546.md`, "What was wrong on B-002" and Impacts
- `human/bench/B-006-base-joint.md`: `grep -n console` (steps 4.3, 4.4, 4.10, 4.12)
- `software/service/moonraker_live/pick_rig.py` `slip_on_purpose`: takes step 4.12's commands out of the page by its "Do:" and "Check:" bullets, in CI (`bench pages`)

## Acceptance criteria

- [ ] Before its first command B-006 gives `gc` and `said`, word for word B-002's, and says that a mistyped command is answered `ok`. No "console" is left on the page.
- [ ] Steps 4.3, 4.10 and 4.12 are run from the page in `bench pages` with the page's own two lines, and held to what the board did. Step 4.4's script is named as not written (`fw`), if it still is not.
- [ ] A planted typo in one of B-006's commands turns `bench pages` red, and the job stays inside its 40 minutes.
- [ ] No pass mark changes. `board`, `bench pages` green. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- T-0574's edits of the same page (parts B and C). The 1,000-pass script.

Created by R-20261231-1907-reviewer (2026-12-31) from the review of T-0546 (#839).
