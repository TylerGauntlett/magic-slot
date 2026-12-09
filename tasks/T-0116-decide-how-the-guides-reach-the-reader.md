---
id: T-0116
title: Decide how the guides reach the reader
lane: docs
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [lanes/docs/RECORD.md, release/guide/STYLE.md, lanes/docs/findings/T-0116.md]
claimed_by: R-20261209-0504-worker
---

## Goal

The docs report leaves open whether a builder reads the guides as Markdown on GitHub, as a printable file, or inside the app. Pictures are about to be rendered (after T-0080), and their size and form depend on the answer. Decide, as a headline decision in the lane report.

## Context

- `lanes/docs/RECORD.md`, `lanes/docs/findings/T-0038.md` (proposed next task 1)
- R11 in `docs/REQUIREMENTS.md` (the novice builder); the app is a web app with no screen on the machine (ADR-0022)
- Every `release/` asset must be reproducible from source in this repo
- `lanes/docs/LANE.md`, `lanes/docs/INBOX.md`

## Acceptance criteria

- [ ] One delivery form chosen for each guide, with the alternative and the cost to switch, recorded as a judgment call
- [ ] `STYLE.md` says what that means for picture size and format, page breaks and links, so lane `demo` can render to it
- [ ] If a build step is needed (for example a printable file), the finding names the tool and proposes the CI task; nothing is built here
- [ ] Also propose the stumble-log form (keyed by step number) the first build will use
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1903-synth from the findings merged on 2026-12-04.
