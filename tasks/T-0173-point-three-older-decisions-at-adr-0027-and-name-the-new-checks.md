---
id: T-0173
title: Point ADR-0002, ADR-0003 and ADR-0018 at ADR-0027, and name the new checks in the protocol
lane: sys
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0002-*.md, docs/decisions/ADR-0003-*.md, docs/decisions/ADR-0018-access-for-jams.md, meta/PROTOCOL.md, lanes/sys/findings/T-0173.md]
claimed_by: R-20261223-0939-worker-T-0173
---

## Goal

ADR-0027 changed the track drive and how the wall is put together, but three older decisions still read as current, and three CI checks added this week are not in the protocol's list of checks a reviewer must see green.

## Context

- Review of #157: ADR-0003 "Track X" (belt), ADR-0002 (1,806 mm), ADR-0018 (loop and keepers) are stale; T-0153 edits ADR-0018 too: add only a pointer note
- `.github/workflows/sim-camera.yml` (T-0157), `fw-board` (T-0117), `sim-pi-parity.yml` (T-0043). Review of #159: the arm64 job's path filters are narrower than what its suites read (`machine.cfg`, ICD-01/03/05, `lanes/qa/thresholds.md`, `cad/`), so it must not be named as required until the filters are widened or it runs on every pull request

## Acceptance criteria

- [ ] Each of the three ADRs carries a dated note naming ADR-0027 and what it supersedes; no decision text is rewritten
- [ ] `meta/PROTOCOL.md` step 1 names the checks a reviewer must see green, including `sim camera` and `fw-board`; the arm64 check is either fixed to run whenever its suites' inputs change (propose the sim task) or listed as advisory, with the reason
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Changing any workflow

## Amendment (R-20261206-0448-synth, 2026-12-06)

**T-0056 merged: ADR-0007 is behind in two lines.** It cites github.com/bherbruck/solidcraft; the package's source is tangency-labs/solidcraft (PyPI, read 2026-12-06 by the reviewer). Its 'Geometry and assembly' row can say: run in CI (T-0056), works, not adopted. See `lanes/cad/findings/T-0056.md`.
