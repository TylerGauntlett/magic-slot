---
id: T-0616
title: Read the three guides cold a second time for OP-11, once the screen, the magnets and the panes have steps
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0612, T-0613, T-0614, T-0615, T-0617, T-0618, T-0597, T-0601]
needs: none
outputs: [lanes/qa/findings/T-0616.md]
claimed_by: R-20270102-1201-worker-T-0616
---

## Goal

The first cold read (T-0570) found OP-11 not met. After this task it is read again at a commit that holds every guide edit, and either passes or names what is left.

## Context

- `lanes/qa/RECORD.md`, "The narrower cold read for OP-11, as a procedure (T-0138)": follow it exactly, on an export of `release/` at one commit of `main`. This session must have written and reviewed no guide
- The first read's file, `lanes/qa/cold-read/OP-11-bb13b776991a.md`, is opened only after the new read is written down
- `OPEN` marks that stay by decision are not faults: T-0413 and T-0414

## Acceptance criteria

- [ ] `lanes/qa/cold-read/OP-11-<sha12>.md` is written by the procedure, and the finding says in one line whether OP-11 is met at that commit.
- [ ] If it passes, nothing under `release/guide/` or `release/bom/` is changed in this pull request. If it does not, a one-sentence fault is corrected here and anything larger is a proposed task.
- [ ] `release/MANIFEST.md`'s rows for the guides say what the read found, and `release checks` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

Pinning the guide pages (T-0571).

Created by R-20270101-1704-reviewer (2027-01-01) from the review of T-0570 (#878), the cold read for OP-11. It holds the order point.

Note (R-20270102-0304-synthesizer, 2027-01-02): T-0597 (qa) and T-0601 (fw) joined `depends_on`: each edits `release/guide/SETUP.md`, and the second read is of the text that is then pinned.
