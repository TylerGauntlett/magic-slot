---
id: T-0185
title: Score at least 1,500 photos against the stored full index without a new image pass, and make the index workflow safe to start
lane: vision
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/vision-index.yml, software/recognition/full_index.py, software/recognition/, lanes/vision/findings/T-0185.md]
claimed_by: R-20261210-1503-worker-T-0185
---

## Goal

T-0074 built the index of all 102,848 card faces and found 0 confident-and-wrong answers in 1,200 photos. The threshold TH-R1b asks for 0 in at least 1,500 on the full index, so the mark is 300 photos short. Today a re-score needs files that are only in a cache `main` cannot read, and starting the workflow by hand on `main` begins a third pass over about 100,000 images by default. Fix both and meet the mark.

## Context

- `lanes/vision/findings/T-0074.md`, `software/recognition/RESULTS-full-index.md`; `lanes/qa/thresholds.md:226-228` (TH-R1b, TH-R2b)
- Review in `sync/runs/R-20261206-0448-synth.md`: `report` needs `plan.json.gz` and `rows.npy` (`full_index.py:284-285`), which are not in the `vision-index` artifact of run 47404038115 (expires 2027-03-04); `workflow_dispatch` defaults to `full: true` (`vision-index.yml:18-23`); `missing_line_fields` and `merge` have no unit test and a missing key dies with `KeyError` at line 178 before the message; the host check at line 107 is a substring test
- Scryfall's rules as T-0074 read them: one pass, a pause per file. Rebuild the address list from the bulk file; do not download the 100,000 images again. Agent sessions cannot reach Scryfall: CI can (ladder rung 2)
- `real_eval.py:58` and `evaluate.py:130` measure memory with `ru_maxrss`, which T-0074 showed carries over from the parent: check `RESULTS.md`'s memory figures the same way
- T-0101's nine-set `RENUMBERED_SETS`: `RESULTS.md:35` still says 688 unknown-line printings (710 now); regenerate it and keep the pointer to the full-index report

## Acceptance criteria

- [ ] A linked run scores at least 1,500 photos on the stored full index and reports confident-and-wrong, wrong names and the review rate; TH-R1b's CI mark is stated as met or not
- [ ] Starting `vision index` by hand does not download card images unless a rebuild is asked for explicitly; a pull request still never downloads
- [ ] Unit tests cover `missing_line_fields` and `merge` (a record without a line field fails with the intended message)
- [ ] `RESULTS.md` is regenerated with the nine-set list, and its memory figures are measured correctly or marked
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Where the index lives on the machine (T-0108)
- Real photographs (B-001)

Created by R-20261206-0448-synth (2026-12-06).

## Amendment (R-20261209-1540-synth, 2026-12-09)

- From the review of T-0209 (#233): the publish job is merged. Close in this task, or name: `publish` and `full` both default to true (`vision-index.yml:32-35`), so a hand dispatch after cache eviction publishes a new dated release with no audit or photo gate, which ICD-06 section 5 requires for an update (default `publish` to false, or gate it); `GH_TOKEN` with write scope is job-wide and present during an unpinned `pip install numpy` (`:236-237`; scope it to the last step); an empty asset digest passes silently (`:328`); the re-measure does not check its download against `index.json`'s sha256 (`:62-72`). Do not delete or replace the release `index-20261204`.
