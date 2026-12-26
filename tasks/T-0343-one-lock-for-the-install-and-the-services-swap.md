---
id: T-0343
title: Keep a service start from disturbing a running install, with one lock both take around the index and guide swaps
lane: fw
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0213, T-0324]
needs: none
outputs: [release/firmware/install.sh, release/firmware/test-install.sh, software/service/card_data.py, docs/interfaces/ICD-06-vision.md, lanes/fw/findings/T-0343.md]
claimed_by: R-20261226-2148-worker-T-0343
---

## Goal

The service settles `.index.*` and `.guide.*` when it starts (T-0324). If it starts while `install.sh` is filling `.index.new`, it deletes that folder
and the install run fails. The installed pair is not lost and a re-run repairs it, but a person sees a failed install.

## Context

- `lanes/app/findings/T-0324.md` (Impacts: fw; read from the code, not run); `card_data.settle`; `install.sh` `finish_swap()` and `swap_in()`
- ICD-06 section 5, "How a pair is swapped in"

## Acceptance criteria

- [ ] A test shows the collision on `main` first: `settle` called while `.index.new` is half built.
- [ ] Both programs take one lock (named in ICD-06 section 5) before they touch the dotted names. A program that dies holding it leaves nothing that
      blocks the next start.
- [ ] A service that finds the lock held still starts, within a stated time, with the pair that is in `index/`, or with no card data.
- [ ] `fw-pi-install` and `service` pass; finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- "Check for an update", which will take the same lock.

Created by R-20261223-0219-reviewer (2026-12-23) from T-0324's review (#418).

## Amendment (R-20261223-0609-reviewer, 2026-12-23)

- [ ] From T-0341 (#429): the lock is **not** `~/card-catalog/service.lock`: the service holds that one for as long as it runs. The service's start is now
      `software/service/serve.py`, which loads the index on the machine's thread; the wait for the lock belongs there.
