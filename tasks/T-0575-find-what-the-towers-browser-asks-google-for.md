---
id: T-0575
title: Find out what the tower's browser asks www.google.com for at its start, and switch it off
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0521]
needs: none
outputs: [release/software/screen.py, lanes/app/findings/T-0575.md]
claimed_by: R-20270101-1351-worker-T-0575
---

## Goal

The machine needs no internet, and its screen should ask nobody for anything. In T-0529's run the browser that `screen.py` starts asked for `www.google.com` twice at its start, although background networking is off. After this task it does not, or the
finding says what it is and why it stays.

## Context

- `lanes/qa/findings/T-0529.md`, Impacts (`app`); that was Playwright's Chromium on x86-64, not the Pi's package
- `release/software/screen.py`, the browser's flags and preferences; `lanes/app/findings/T-0521.md`; the install test's section 5b (`test-install.sh`), which starts the packaged browser in CI

## Acceptance criteria

- [ ] The finding names the request (what part of the browser makes it) for the packaged Chromium that CI installs, or says it does not happen there.
- [ ] If it happens: a flag or preference stops it, and a check in CI fails when the browser asks for any name but the machine's own. The app still opens without a network.
- [ ] `fw-pi-install`, `board` and `release checks` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Making the browser smaller. The phone's browser.

Created by R-20261230-2046-reviewer (2026-12-30) from T-0529's review (#805).
