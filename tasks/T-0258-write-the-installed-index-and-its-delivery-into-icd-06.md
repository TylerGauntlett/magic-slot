---
id: T-0258
title: Write where the installed index and guide pages live, and how they arrive, into ICD-06 section 5
lane: vision
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-06-*.md, docs/interfaces/README.md, lanes/vision/findings/T-0258.md]
claimed_by: R-20261213-1605-worker-T-0258
---

## Goal

ICD-06 describes the index delivery that is built (T-0212), so the service and the install agree on paths before the document freezes at G2.

## Context

- `lanes/fw/findings/T-0212.md`: the firmware install places a pinned index release (`INDEX_TAG` and two SHA256s in `release/firmware/versions.env`) in `~/card-catalog/index/`, keeps one earlier pair in `previous/`, takes files offered in `~/card-catalog/incoming/`, and serves guide pages from `~/card-catalog/guide/` once pinned. Exit codes 2 and 3.
- ICD-06 section 5, "Delivered at setup" (line 177), still says the software install takes the newest release.
- ICD-06 is marked ready by vision in the freeze plan (`docs/interfaces/README.md`): after this edit, say there whether it is still ready.
- T-0256 decides what a re-run does over an index newer than the pin: write the rule it leaves, or name it as open.
- T-0237 also edits ICD-06 (section 1a, the field figure): merge `main` before you push.

## Acceptance criteria

- [ ] Section 5 states the paths, the pin, the checksums, the one-step-back rule and the offline route as built, each pointing at the file that implements it; nothing in ICD-06 says "newest release".
- [ ] The finding says what the service must do to honour it (read the index from the path, never fetch at install, handle a missing guide folder) and proposes the app task.
- [ ] `python3 meta/board.py validate` and any ICD-06 reader in the tests pass. Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing `install.sh` (T-0256). The service's code (app).

Created by R-20261210-2348-synth (2026-12-11).
