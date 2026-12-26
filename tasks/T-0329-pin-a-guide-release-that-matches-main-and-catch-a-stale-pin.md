---
id: T-0329
title: Pin a guide release built from today's guides, and make CI say when the pin falls behind release/guide
lane: fw
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0172, T-0301]
needs: none
outputs: [release/firmware/versions.env, .github/workflows/, lanes/fw/findings/T-0329.md]
claimed_by: R-20261226-1551-worker-T-0329
---

## Goal

T-0299 pinned `guide-20261213`, the newest guide release there was. The guides changed after it was built (T-0267, T-0278,
T-0296), so the setup page on the Pi lacks the one-minute wait in the board flash. Nothing notices a pin that falls behind.

## Context

- `lanes/fw/findings/T-0299.md` (Result, "Proposed next tasks"); `lanes/demo/findings/T-0262.md` (the `guide pages` workflow,
  how a dispatch from `main` publishes a release); `release/firmware/versions.env`, the `GUIDE_*` lines.
- After T-0172 and T-0301, which both edit `release/guide/`, so one release carries all of them.

## Acceptance criteria

- [ ] A guide release built from `release/guide/` as it stands on `main` exists, and `versions.env` pins its tag and SHA256;
      `fw-pi-install` installs it green. ICD-06 section 5 names the new tag.
- [ ] A check compares the pinned release with what `build_guide.py` makes from `release/guide/` and names what differs. It
      warns on an ordinary pull request and fails at the order point (`meta/order_point.py`), or the finding says why it is placed elsewhere.
- [ ] The check is shown failing on the old pin and passing on the new one.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Editing the guides (docs). Rendering their pictures (demo, proposed). Serving the pages (T-0324).

Created by R-20261222-2007-reviewer (2026-12-22) from T-0299's review.
