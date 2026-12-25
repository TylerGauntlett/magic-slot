---
id: T-0250
title: Make the trigger-path checker see what review got past it, say what it cannot see, and audit which workflows are required
lane: sys
phase: F1
status: review
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/sys/check_trigger_paths.py, lanes/sys/findings/T-0250.md, lanes/sys/findings/T-0199.md, .github/workflows/board.yml, .github/workflows/bom.yml, .github/workflows/cad.yml, meta/bookkeep.py, meta/test_lock.py, meta/PROTOCOL.md]
claimed_by: R-20261225-1724-worker-T-0250
---

## Goal

A green `board` check means what T-0199's finding says it means, within limits that are written down, and the repository's required checks are listed against the workflows a pull request can need.

## Context

- `lanes/sys/findings/T-0199.md` and its review (`sync/runs/R-20261210-2205-synth.md`). The checker catches a literal path in Python, a glob on a folder, a subprocess script path and a `grep` on a `run:` line. **It misses:** a file name held in a variable or an f-string; `.iterdir()` over a folder (`expand()`, about line 118); dotted imports such as `from lanes.bom import build_bom` (about lines 219 to 221 keep only the first segment) and relative imports; a `cd` on an earlier line of a `run:` block and `working-directory:` (about line 332); `python3 -c` inline code; and `paths-ignore`, which makes it treat the workflow as unfiltered (`filters()`, about line 414).
- `board.yml` now runs `pip install pyyaml==6.0.3`: the required `board` check needs PyPI on every pull request (a recorded judgment call). Decide whether to keep it.
- The digest's watch list: `sim pi parity` and `sim e2e` run only on their path filters and are not required checks. Branch rules can be read with `gh api repos/TylerGauntlett/magic-slot/rulesets` and `…/rules/branches/main`; changing them is Tyler's (C-212), so report, do not change.
- qa's proposal to run the checker inside `order-point.yml` is separate (qa's file).

## Acceptance criteria

- [x] The checker catches dotted and relative imports, `working-directory:`, a `cd` on an earlier line of the same `run:` block, `.iterdir()` and `paths-ignore`; its self-test has a case for each and all pass.
- [x] What it still cannot see (variables, f-strings, `python3 -c`, anything else found) is listed in the script's docstring and the finding; T-0199's finding's closing claim is corrected by a dated note.
- [x] The finding has a table: each workflow that can run on a pull request, whether its check is required on `main`, and for each that is not, the reason or a recommendation for Tyler (listed for `human/REVIEW.md`).
- [x] `python3 lanes/sys/check_trigger_paths.py` passes on `main`'s workflows; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing repository settings.
- Rewriting any workflow beyond a `paths` line the improved checker shows is missing.

Created by R-20261210-2205-synth (2026-12-10).

## Amendment (R-20261214-1504-synth, 2026-12-14)

- **From T-0266 (#345, merged):** `build_bom.py --check` now reads `human/bench/B-001*.md` and `B-002*.md`, but the `bom` workflow's path filter lacks `human/bench/**`, so an edit to a bench page can break the check unseen. Add the path (it is a `paths` line the checker should show missing; if it does not, that is one more thing it cannot see).
- **Seen by this run:** `meta/bookkeep.py since` returns the run's own claim commit on a synthesizer branch (its subject starts `Synthesizer run`), so `human-input` and `build_bom.py --changes $(bookkeep.py since)` compare against nothing. Match merged runs only (a subject ending `(#N)`), with a test.

## Amendment (R-20261223-1042-reviewer, 2026-12-23)

- [x] From T-0173 (#448): `board` fails when a workflow with a `pull_request` trigger is not named in "Checks that must be green"
      (`meta/PROTOCOL.md`); a test shows it. The finding's required-check table starts from that section.

Amended by R-20261223-1241-synthesizer (2026-12-23): `bookkeep.py since` and `human-input --diff` also fail on a shallow clone (the previous synthesizer's merge is outside it, so `since` falls back to the run's own claim commit and says "no human input"). Make them deepen the clone or stop with a message; a wrong "none" must not be possible.
