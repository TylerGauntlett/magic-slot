---
id: T-0138
title: One command and one workflow that say, line by line, whether the order point is reached
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0114]
needs: none
outputs: [meta/order_point.py, .github/workflows/order-point.yml, lanes/qa/RECORD.md, lanes/qa/findings/T-0138.md, lanes/qa/release_checks.py]
claimed_by: R-20261209-1503-worker-T-0138
---

## Goal

ADR-0023 defines the order point as fourteen lines (OP-1 to OP-14) met at one commit of `main`. Seven can be checked by a script today, three workflows are path-filtered so their result at a given commit may not exist, and nothing prints all fourteen. The synthesizer must report each run which lines are unmet, and declare the point from a run link, not by eye.

## Context

- `docs/decisions/ADR-0023-one-order-at-the-order-point.md` (decision 3, the checklist; decision 5, declaring)
- `lanes/sys/findings/T-0118.md`; `sync/runs/R-20261205-0802-synth.md` (review of #120: which lines are mechanical)
- T-0114's release checks (OP-8 to OP-11 point at them)

## Acceptance criteria

- [ ] `python3 meta/order_point.py` prints OP-1 to OP-14, each `met`, `not met` with the reason, or `by hand` with what to look at; exit code 0 always until G2 is ticked (report only)
- [ ] A `workflow_dispatch` job runs every hardware-gate check at one commit (the path-filtered ones included) and uploads the script's output
- [ ] OP-10's "install script runs on a clean Pi OS image": how CI can run it, or a proposed rewording to `sys`
- [ ] The narrower cold read of OP-11 written into the qa report as a procedure
- [ ] `lanes/qa/RECORD.md` and `thresholds.md` no longer say bench pass is at G3 (it is F4, ADR-0023) if T-0113 has not already fixed it
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0802-synth from finding T-0118.

## Amendment (R-20261206-0922-synth, 2026-12-06)

`sim e2e` now builds and runs real Klipper (T-0175) and its check-run is named `sim e2e` (was `test`). It and `collide` run only on their path filters, so "green at one commit" on `main` still needs this task's job or a dispatch. G2's first criterion points here for that.

## Amendment (R-20261209-0523-synth, 2026-12-09)

- T-0114 is merged: `lanes/qa/release_checks.py` has `order_point()` for OP-8 to OP-11 as a starting point, and the `release checks` workflow runs on every pull request. Known gaps to close here or name: the tag match is case-sensitive, `.yaml`, `.yml`, `.toml` and `.html` are not scanned, unknown IDs are counted as distinct IDs so one can be swapped for another, and four-digit IDs are not seen.
- Whether `release checks` becomes a required check is part of "every check at one commit": decide it here.

## Amendment (R-20261209-1415-synth, 2026-12-09)

- From T-0120 (merged): OP-8 in `lanes/qa/release_checks.py` still reports "the generated order is not built". The page exists (`human/orders/order-03-one-order.md`); OP-8 should read met only when `python3 lanes/bom/build_bom.py --check` passes, the "Not priced yet" list is empty and no line is older than 30 days on the day the check runs. `lanes/qa/release_checks.py` is added to this task's outputs.
- From T-0158 (merged): OP-10's install part is met on the image's Debian base, not on the Pi OS image (T-0213); the service's install script does not exist (app, proposed).
