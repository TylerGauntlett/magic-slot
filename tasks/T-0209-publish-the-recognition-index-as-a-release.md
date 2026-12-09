---
id: T-0209
title: Publish the recognition index as a GitHub Release before the artifact expires
lane: vision
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/vision-index.yml, lanes/vision/findings/T-0209.md]
claimed_by: R-20261209-1444-worker-T-0209
---

## Goal

ICD-06 section 5 (T-0108) decides the index's durable home: a GitHub Release tagged `index-YYYYMMDD`. Today the repository has no release and the index exists only in the `vision-index` workflow artifact (10,823,815 bytes), which expires on 2027-03-04. Make the workflow publish it. Priority 1: the only copy has an end date.

## Context

- `docs/interfaces/ICD-06-vision.md` section 5; `lanes/vision/findings/T-0108.md`; `lanes/vision/findings/T-0074.md` (how the index is built in CI)
- T-0185 (vision, ready) is about the same workflow's safety: do not undo it; if it has merged, build on it
- Agent sessions cannot reach Scryfall; CI can (ladder rung 2)

## Acceptance criteria

- [ ] A workflow job publishes the built index as a release asset under the tag form ICD-06 section 5 names, with its checksum and the build's card count in the release notes; it runs on dispatch and from the existing build, with only the permission it needs.
- [ ] One release exists on the repository, made by that job, and its asset's checksum equals the artifact's (read both through `gh api`).
- [ ] The previous release is kept (ICD-06: one step back); nothing deletes releases.
- [ ] Evidence tags. Finding with Impacts (fw T-0158 and app fetch from this URL), Proposed next tasks and Judgment calls.

## Out of scope

- The monthly refresh and its held-out test, format 2, the Pi-side fetch (proposed in vision's inbox).
