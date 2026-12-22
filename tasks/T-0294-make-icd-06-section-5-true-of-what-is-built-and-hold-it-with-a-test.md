---
id: T-0294
title: Make ICD-06 section 5 true of what is built, say how the installed release is known, and hold its paths and pins with a test
lane: vision
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-06-vision.md, docs/interfaces/README.md, software/recognition/test_icd06.py, lanes/vision/findings/T-0294.md]
claimed_by: R-20261222-1700-worker-T-0294
---

## Goal

ICD-06 section 5 can be frozen: every sentence is either true of `install.sh` as merged or marked not built, and a test fails when the section and the install part.

## Context

- `lanes/vision/findings/T-0258.md`, `lanes/fw/findings/T-0256.md` (merged the same run: the install keeps a newer index unless `CARD_CATALOG_INDEX=pinned`, reads `bulk_updated_at`, and swaps by a ready marker and two renames; ICD-06's row on a re-run was left open for it, and its `install.sh` line citations are now stale).
- Review of T-0258 (`sync/runs/R-20261213-1623-synth.md`): line 206 still says the index lives in a workflow artifact; line 3 says sections 2 to 5 agree with the code though no service code reads the index or the guide; nothing says how the service learns the installed release (`index.json` has no tag; it can be derived from `bulk_file`); the service may stage anywhere under `~/card-catalog/` though the install removes `.staging-index` and `.staging-guide`; exit codes 2 and 3 are stated too narrowly; "replaces any pair that is not the pin" holds only when the pin can be had; `fw` and `docs` are missing from the consumer lanes.

## Acceptance criteria

- [ ] Each point above is corrected in section 5, and the row on a re-run states T-0256's rule (newer kept, `=pinned`, `bulk_updated_at` named as a field the Pi reads).
- [ ] Service duties that no code carries out yet are marked "not built" with the app task or proposal that owns them.
- [ ] A test reads section 5's paths, pin names and exit codes and fails when `release/firmware/install.sh` or `versions.env` differ; the section cites functions or steps, not line numbers.
- [ ] `docs/interfaces/README.md` says whether ICD-06 is still ready to freeze, and why.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The service reading the index (app, proposed); `release/guide/SETUP.md` (T-0267).

Created by R-20261213-1623-synth (2026-12-13).

## Amendment (R-20261214-1504-synth, 2026-12-14)

- **From T-0262 (#343, merged):** release `guide-20261213` exists, so section 5's "No guide archive is published yet" is out of date. Name the release and say it is not pinned by the install until T-0299; do not wait for T-0299.
