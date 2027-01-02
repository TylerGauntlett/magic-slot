---
id: T-0601
title: Let install.sh get past a git lock that a power cut or a stop left in Klipper's or Moonraker's folder
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0553]
needs: none
outputs: [release/firmware/install.sh, release/firmware/test-install.sh, release/guide/SETUP.md, lanes/fw/findings/T-0601.md]
claimed_by: R-20270102-0714-worker-T-0601
---

## Goal

Klipper asks git about its own folder at every start, and a git stopped in those milliseconds can leave `.git/index.lock` behind for good (T-0553: 1 of 2,000 stops in CI). On a real Pi a power cut can do the same. Nothing shows until a later release moves the pin: then `install.sh`'s `git checkout --force` ends with 128 and the person reads "a step stopped with status 128" `[read from the script, not run]`. After this task the install gets past such a leftover by itself, or says in one sentence what to do.

## Context

- `lanes/fw/findings/T-0553.md`; `checkout()` in `release/firmware/install.sh` (used for both folders); `edited_clone()`, `no_lock()` in `release/firmware/test-install.sh`
- `git status` passes over the lock in silence, so the check for local changes does not find it.
- A new stop or warning in `install.sh` needs its row in `SETUP.md` (`guide pages`).

## Acceptance criteria

- [ ] With a lock there and a git running in that folder, the install waits for it, with a limit; it never removes a lock a live process may hold.
- [ ] With a lock there and no git running, the install says so, removes it and goes on. The refusal of a folder with local changes (8a) stays as it is.
- [ ] `test-install.sh` has a case for each, at a moved pin, and each fails without the change.
- [ ] `fw-pi-install`, `guide pages` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guide pin and the card data's pin (T-0571). Other files a power cut can damage (T-0213, T-0348 did the calibration file).

Created by R-20270101-0303-reviewer (2027-01-01) from the review of T-0553 (#853). Holds nothing at the order point: a first install has no such lock.

Note (R-20270102-0304-synthesizer, 2027-01-02): priority 2, ahead of T-0603. This task edits `release/guide/SETUP.md`, so it is in the `depends_on` of T-0616 (the second cold read) and T-0571 (the guide pin) and should merge before either starts.
