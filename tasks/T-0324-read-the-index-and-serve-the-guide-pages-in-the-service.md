---
id: T-0324
title: Read the installed recognition index and serve the guide pages in the service, as ICD-06 section 5 says
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0295]
needs: none
outputs: [software/service/, software/app/openapi.yaml, docs/interfaces/ICD-04-service-api.md, docs/interfaces/ICD-06-vision.md, lanes/app/findings/T-0324.md]
claimed_by: R-20261223-0109-worker-T-0324
---

## Goal

The service finds the index the firmware install put on the Pi, checks it, says which release it is, and runs without
recognition when there is none. Until this exists nothing on a Pi can identify a card.

## Context

- ICD-06 section 5, "What the service must do" (the first four duties), "Folders on the Pi", "How a pair is swapped in" and
  "Which release is installed": the contract, held to the install by `software/recognition/test_icd06.py`.
- `release/firmware/install.sh` step 6, `finish_swap()`: the rule for a swap that was cut off. The service does the same.
- `lanes/vision/findings/T-0294.md`, `lanes/vision/findings/T-0258.md`; `software/service/station.py` (T-0295) takes the
  `recog.Index` this task loads. ICD-04 `Status.version.index` and the help link, by section.

## Acceptance criteria

- [ ] At start the service settles a cut-off swap, then opens `index/index.npz` and `index/index.json` by path and checks
      `sha256`, `format` and `hash_version`; tests use a stand-in index in a temporary home, with every kill point's leftovers.
- [ ] With no index, or one that fails a check, the service starts, says there is no card data, and refuses jobs that read
      cards with a named reason (ICD-04, `openapi.yaml` and `STATE_MACHINE.md` in step); retrievals still work.
- [ ] `version.index` is the tag worked out from `bulk_file`, read each time the index is loaded; empty with no index.
- [ ] The guide pages are served from `guide/`; with no `guide/index.html` the answer says they are not installed.
- [ ] ICD-06 section 5's four rows read `Built: ` with the function that does each, and `test_icd06.py` passes.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- "Check for an update" (the fifth duty): propose it as its own task. Index format 2. Pinning the guide release (T-0299).
- If no HTTP server exists yet in `software/service/`, build the function that finds the pages and leave its route to the task
  that builds the server; say so in the finding.

Created by R-20261222-1814-reviewer (2026-12-22) from the proposals of T-0258 and T-0294.
