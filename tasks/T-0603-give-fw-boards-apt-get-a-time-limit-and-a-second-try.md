---
id: T-0603
title: Give fw-board's apt-get a time limit and a second try, so a package mirror that hangs does not cancel the order point's check
lane: fw
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/fw-board.yml, lanes/fw/findings/T-0603.md]
claimed_by: R-20270102-1031-worker-T-0603
---

## Goal

`fw-board` was cancelled at its 15 min twice within three hours, both times with the step "Arm toolchain" printing nothing until the end: run 53064857337 on `main` (2027-01-01, 00:52 to 01:07 UTC) and run 53079733420 on #853 (03:04 to 03:19). The re-run of the second was green; the job normally takes about 2 min. `fw-board` is among the workflows that must be green at the commit the order point is read at. After this task a mirror that hangs costs a minute or two and a second try, not the run.

## Context

- The step in `.github/workflows/fw-board.yml`: `apt-get update`, then `apt-get install` of three pinned versions. The log shows no output of either (`-qq`), so which of the two hung is not known.
- `release/firmware/install.sh` has apt options of its own for the Pi; `fw-pi-install.yml`, `service-install.yml`, `service-moonraker.yml` and `bench-pages.yml` call apt too. Look at whether any of them was cancelled the same way before touching them.

## Acceptance criteria

- [ ] The step says which call it is in, each call has a time limit, and a call that runs into it is tried again. All tries together stay well inside the job's limit.
- [ ] A version the runner's apt no longer offers still fails at once with the message it has today, not after retries.
- [ ] Shown to work once with a stand-in that hangs (in the finding, from one CI run), since a real hang cannot be ordered.
- [ ] The finding says whether the other workflows' apt calls have the same gap, and proposes or makes the same change there.
- [ ] `fw-board` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The pinned versions and the firmware itself.

Created by R-20270101-0303-reviewer (2027-01-01) from the checks of T-0553 (#853).
