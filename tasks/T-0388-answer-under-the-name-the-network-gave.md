---
id: T-0388
title: Answer under the name the network gave the machine, when it had to add a number to it
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0354]
needs: none
outputs: [software/service/api.py, docs/interfaces/ICD-04-service-api.md, release/software/README.md, release/software/test-install.sh, lanes/app/findings/T-0388.md]
claimed_by: R-20261227-1236-worker-T-0388
---

## Goal

A machine that the network's name service announces as `card-catalog-2.local` can be opened at that address, as at its own name.

## Context

- `lanes/app/findings/T-0354.md` ("The host name"): the name service adds `-2` for a second machine of the same name, and sometimes for a single one that
  conflicts with itself. The service then answers 403 `wrong_address`, so a sound machine looks broken at the address the guide gives.
- `software/service/api.py` (`own_names`, `HOME_ENDINGS`); ICD-04 section 1, "Whose requests", and T-0352's finding for what the check protects against.

## Acceptance criteria

- [ ] `<host name>-<number>` with the endings `own_names` allows is answered; `<host name>-x.local`, `<host name>-2.<anything else>` and other names still get 403.
      Tests show each.
- [ ] The finding says why this does not weaken the rule against a stranger's name, or chooses another way and says why.
- [ ] ICD-04 "Whose requests", `release/software/README.md` ("Two machines with one host name") and `test-install.sh` section 4 say the same.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Telling two machines on one network apart in the app.

Created by R-20261223-2145-reviewer (2026-12-23) from review of T-0354 (#476).
