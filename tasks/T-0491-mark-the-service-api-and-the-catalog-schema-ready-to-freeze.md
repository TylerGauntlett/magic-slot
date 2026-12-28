---
id: T-0491
title: Mark the service API (ICD-04) and the catalog schema (ICD-05) ready to freeze, and settle the one field proposed before the freeze
lane: app
phase: F1
status: review
priority: 2
model: opus
depends_on: [T-0425]
needs: none
outputs: [docs/interfaces/ICD-04-service-api.md, docs/interfaces/ICD-05-catalog-schema.md, docs/interfaces/README.md, software/app/openapi.yaml, software/app/web/app.js, software/service/jobs.py, software/service/pickplace.py, lanes/app/findings/T-0491.md]
claimed_by: R-20261228-0701-worker-T-0491
---

## Goal

Gate G2 freezes all six interface documents in one commit. Four are marked "Draft, ready to freeze" by their owners. ICD-04 and ICD-05
are `app`'s and are the two left: every path of ICD-04 has a route since T-0454, its words in 2c are the app's since T-0463, and the
two changes wanted in ICD-03 before the freeze are merged (T-0483, T-0489). After this task the only thing between the project and G2
is the synthesizer's freeze commit and the `order point` workflow at that commit.

## Context

- `docs/interfaces/README.md`: "How they freeze" (the owner marks its file when its table of open rows is empty) and the status column, rows ICD-04 and ICD-05; what Frozen covers (names, shapes, frames, pin tables) and how a frozen document changes afterwards
- `lanes/app/findings/T-0220.md`, `T-0261.md`: the last count of ICD-04's open rows; `lanes/app/findings/T-0454.md` (the sections ICD-05 gained: 3.14, 3.15)
- `lanes/app/findings/T-0463.md`, "Proposed next tasks": `Job` says what a calibration measured (`what`, with `column` and `level`)
- `sync/reviews` are gone; the notes' points are in `sync/DIGEST.md`, "Next gate"
- Open app tasks that may still touch the two documents: T-0431, T-0447, T-0451, T-0487

## Acceptance criteria

- [x] The finding has one table per document: every row of a frozen type (a path, a method, a field, a code, a table, a column, a value of an enumeration) that is still open, undecided, or stated otherwise in the code (`openapi.yaml`, `serve.py`, the schema the service creates). Both tables are empty when the task ends, or the task says which row stays open and why the mark must wait.
- [x] The proposed field is decided here, before the freeze: either `Job` carries what a calibration measured, added in this pull request to ICD-04, `openapi.yaml`, the service and the app's use of it, or the finding says why the app's working it out stands. It is a judgment call either way.
- [x] For each of T-0431, T-0447, T-0451 and T-0487 the finding says whether it changes a row of a frozen type. One that does is either done in that part here, or named in the README's status cell as the one change expected after the mark; one that changes only behaviour or a sentence is said to be so.
- [x] `ident_log.image_ref` (never written since T-0454) and any other name nothing reads or writes is either taken out or kept with its reason, so nothing dead is frozen without being said.
- [x] The status column of `docs/interfaces/README.md` reads "Draft, **ready to freeze**" for both, with the task and the date, as the four others do; each document's change log has its line.
- [ ] `service`, `sim e2e` and `board` pass on the pull request.
- [x] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Setting any document to Frozen (the synthesizer does that at G2, all six in one commit).
- The app's screens for the photo, "Write off" and the dim time (proposed in T-0454's finding; they use routes that exist).

Created by R-20261228-0458-synthesizer (2026-12-28) from the review notes of T-0454 (#666) and T-0463 (#671), and `docs/interfaces/README.md`, "How they freeze".
