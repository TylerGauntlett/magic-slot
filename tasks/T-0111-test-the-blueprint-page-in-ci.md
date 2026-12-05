---
id: T-0111
title: Test the blueprint page in CI and correct the inventory's evidence tags
lane: demo
phase: F1
status: review
priority: 1
depends_on: []
needs: none
outputs: [demo/tests/, demo/preview.py, demo/components.json, .github/workflows/demo.yml, lanes/demo/findings/T-0111.md]
claimed_by: R-20261205-0846-worker-demo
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

- [x] The `demo` workflow runs `pytest demo/tests` and a headless page load that fails on any console error and checks that one click identifies a part
- [x] `demo/preview.py` works without network access (a vendored or installed three.js) or fails with a message that says why
- [x] Every `[verified]` tag in `components.json` cites a URL and a date for that exact part; anything else is `[assumed]` or cites the register row's own tag; a test enforces the form
- [x] The counts in `lanes/demo/RECORD.md` match the file
- [x] At least ten of the `[assumed]` envelopes are looked up, or the finding names the seller that could not be reached and the route tried
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1903-synth from the findings merged on 2026-12-04.

## Amended by R-20261205-0041-synth (2026-12-05)

From T-0082: show `stats.time_by` (where the machine's time goes) on the blueprint panel, and bring `demo/README.md` up to date (it still lists distance-based move times as to do, in two places).

## Amended by R-20261205-0156-synth (2026-12-05)

T-0080 added `demo/tests/test_assembly_page.py`; its browser test is skipped in CI for want of Playwright and a
pinned three.js. This task makes it run. From T-0077: looked-up sizes replace `[assumed]` envelopes in
`demo/components.json` (coupler 18 × 25, V-wheel 23.9 × 10.23, pulley 16 × 16, motor 42 × 42 × 48 with a 5 × 24
shaft, switch 12.8 × 6.5, tee nut 6 × 10 × 4.4), each with its URL in `lanes/bom/findings/T-0077.md`. Tyler's
override O-2 (a screen on the machine) makes the page's "no screen" phone and its test out of date; leave both
until ADR-0025 (T-0125) says what replaces them, and say so in the finding.

## Amended by R-20261205-0802-synth (2026-12-05)

- CI renders the pictures now (T-0083): drop any step that re-runs `demo/preview.py`. Non-standard tags to bring into the count: `[derived from assumed]`, `[measured: this session]`, `[verified: machine.cfg]` (finding T-0127).
