---
id: T-0387
title: Make OP-10 read the service's own install, so the order point cannot pass with the service switched off
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0354]
needs: none
outputs: [lanes/qa/release_checks.py, meta/order_point.py, .github/workflows/order-point.yml, lanes/qa/findings/T-0387.md]
claimed_by: R-20261224-0127-worker-T-0387
---

## Goal

OP-10 reads "met" only when the service's install passes on the Pi OS image and the installed program can run the real machine.

## Context

- `lanes/app/findings/T-0354.md` (Impacts: qa, sys); `lanes/qa/release_checks.py`, the block "OP-10": it asks only that `release/software/install*.sh`
  exists, which is true since T-0354, and that `fw-board` and `fw-pi-install` are green.
- `software/service/hardware.py` (`MISSING_ON_A_PI`: while it names anything, the unit is installed switched off);
  `.github/workflows/service-install.yml` (jobs `service install on arm64 Debian 13` and `… on the Pi OS image`).
- `meta/order_point.py` (its table of workflows) and `order-point.yml` (its list to dispatch) do not name `service-install.yml`.

## Acceptance criteria

- [ ] OP-10 is `not met` while `MISSING_ON_A_PI` names anything, and its reason names the parts; it is read without importing the service's libraries.
- [ ] OP-10 is `not met` unless `service-install.yml` is green at the commit, with its job on the Pi OS image.
- [ ] `order-point.yml` dispatches `service-install.yml` and `order_point.py` reads its run; the self-tests of both scripts plant each failure and see it.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The adapters themselves; OP-10's wording in ADR-0023 (T-0220).

Created by R-20261223-2145-reviewer (2026-12-23) from review of T-0354 (#476).
