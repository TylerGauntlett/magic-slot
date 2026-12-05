---
id: T-0111
title: Test the blueprint page in CI and correct the inventory's evidence tags
lane: demo
phase: F1
status: todo
priority: 1
depends_on: []
needs: none
outputs: [demo/tests/, demo/preview.py, demo/components.json, .github/workflows/demo.yml, lanes/demo/findings/T-0111.md]
claimed_by:
---

## Goal

The page that is the project's blueprint is checked by hand: the 11 tests that prove `--check` bites and a page load run in no workflow. Put them in the `demo` workflow, and make the inventory's evidence tags mean what CLAUDE.md says they mean.

## Context

- `lanes/demo/findings/T-0103.md` (proposed next tasks 1 and 3)
- Review of #79 found: 31 entries lead with `[verified`, 48 with `[assumed]` (the finding and report say 34 and 45); only 16 cite a URL; about 15 `[verified: …]` tags cite `release/bom/bom.csv` or an ADR, which is second-hand; the two GT2 pulleys are `[verified]` from a different Adafruit part
- `demo/preview.py` loads three.js from a CDN and fails in a session with a misleading `shellMode` error; `--three-dir` with a local `three@0.128.0` works
- Web lookups: search first and fetch only URLs the search returned or that are in the repo; where a seller blocks sessions, use a GitHub Actions job (PROTOCOL ladder, rung 2)
- `lanes/demo/LANE.md`, `lanes/demo/INBOX.md`

## Acceptance criteria

- [ ] The `demo` workflow runs `pytest demo/tests` and a headless page load that fails on any console error and checks that one click identifies a part
- [ ] `demo/preview.py` works without network access (a vendored or installed three.js) or fails with a message that says why
- [ ] Every `[verified]` tag in `components.json` cites a URL and a date for that exact part; anything else is `[assumed]` or cites the register row's own tag; a test enforces the form
- [ ] The counts in `lanes/demo/RECORD.md` match the file
- [ ] At least ten of the `[assumed]` envelopes are looked up, or the finding names the seller that could not be reached and the route tried
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1903-synth from the findings merged on 2026-12-04.

## Amended by R-20261205-0041-synth (2026-12-05)

From T-0082: show `stats.time_by` (where the machine's time goes) on the blueprint panel, and bring `demo/README.md` up to date (it still lists distance-based move times as to do, in two places).
