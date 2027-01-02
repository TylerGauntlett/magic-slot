---
id: T-0627
title: Read the three guides cold a third time for OP-11, once the bags and the meter's tips are in the text
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0616]
needs: none
outputs: [lanes/qa/findings/T-0627.md]
claimed_by: R-20270102-1802-worker-T-0627
---

## Goal

The second cold read (T-0616) found OP-11 not met: two household things were on no list. Both are corrected, so the text has changed since it was read. After this task the guides are read at a commit that holds the corrections, and OP-11 either passes or what is left is named.

## Context

- `lanes/qa/RECORD.md`, "The narrower cold read for OP-11, as a procedure (T-0138)": follow it on an export of `release/` at one commit of `main`. This session must have written and reviewed no guide; T-0616's session and its reviewer have
- The last reads' files, `lanes/qa/cold-read/OP-11-e8a77ebeaed0.md` and `OP-11-bb13b776991a.md`, are opened only after the new read is written down
- `OPEN` marks that stay by decision are not faults: T-0413 and T-0414
- The procedure asks for the whole text. T-0616 proposes a shorter form: every step changed since e8a77ebe plus the lists it leans on, citing that read for the rest. Whoever wants it changes the procedure in `lanes/qa/RECORD.md` first and records the call; without that the whole text is read

## Acceptance criteria

- [ ] `lanes/qa/cold-read/OP-11-<sha12>.md` is written by the procedure, and the finding says in one line whether OP-11 is met at that commit.
- [ ] If it passes, nothing under `release/guide/` or `release/bom/` is changed in this pull request. If it does not, a one-sentence fault is corrected here and anything larger is a proposed task, and the finding says what reads the corrected text.
- [ ] `release/MANIFEST.md`'s rows for the guides say what the read found, and `release checks` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

Pinning the guide pages (T-0571).

Created by R-20270102-1404-reviewer (2027-01-02) from the review of T-0616 (#915), the second cold read for OP-11. It holds the order point.
