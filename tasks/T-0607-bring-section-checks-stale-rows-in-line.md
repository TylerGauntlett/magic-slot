---
id: T-0607
title: Bring section_check.py's stale rows in line: the air tube's length from cable_runs.py, and no `ok` beside "does NOT fit"
lane: mech
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0587, T-0592]
needs: none
outputs: [lanes/mech/section_check.py, lanes/mech/findings/T-0607.md]
claimed_by: R-20270102-1031-worker-T-0607
---

## Goal

Three reviews left small untruths in `lanes/mech/section_check.py` for "the next mech task that opens the file", and mech has no such task. None changes a decision; each can mislead a reader of the check's output. After this task the file's printed rows say what is true today.

## Context

- `sync/reviews` notes of T-0587 and T-0592 (folded into `lanes/mech/RECORD.md`'s status note of 2027-01-01): block 10 still adds up the air tube by an old formula against "ADR-0002 allows 2.0 m"; the count that holds is `lanes/elec/scripts/cable_runs.py` (`tube_run()`, `head_tube()`), cut 2.1 m since T-0587 (ICD-02 section 4).
- Older rows on parts that were turned down print `ok` beside "does NOT fit" (`grep -n "does NOT fit" lanes/mech/section_check.py`). T-0592 gave accepted-but-over rows the word `OVER`; rows that record a rejected alternative need a word of their own.
- mech's inbox, from an earlier merge: the post row with the channel and the pocket (2.14 against 2.0).
- Read the file by block (`grep -n "^# [0-9]"`), not whole: it is long.

## Acceptance criteria

- [ ] Block 10 takes the tube's length from `cable_runs.py` (or is removed with a pointer to it), so one count of the tube exists; it names 2.1 m and T-0587.
- [ ] A row that records a rejected alternative no longer prints `ok`: it prints a word that says the alternative was turned down, and turns red when the alternative would fit after all. `OVER` rows (T-0592) are unchanged.
- [ ] The post row from mech's inbox (2.14 against 2.0) is either corrected or its inbox line answered in the finding.
- [ ] No limit, accepted value or verdict changes; `cad` (which runs the file), `board` and what else starts pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The tooth itself (C-2679: it stays until B-006 step 4.12). `rack_root_fe.py` in CI.

Created by R-20270101-0640-synthesizer (2027-01-01) from the review notes of T-0587 and T-0592. It holds nothing at the order point.
