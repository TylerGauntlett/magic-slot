---
id: T-0571
title: Publish the guide pages once more and pin them for the Pi, as the last change before the order point
lane: fw
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0570, T-0612, T-0613, T-0614, T-0615, T-0616, T-0627, T-0617, T-0618, T-0597, T-0601]
needs: none
outputs: [release/firmware/versions.env, lanes/fw/findings/T-0571.md]
claimed_by:
---

## Goal

OP-10 is the one line the order point's script still reads "not met": the pinned guide release `guide-20261226` differs from `release/guide/` in 4 of 4 pages. After this task the Pi installs today's guides, and the pin is the last change under `release/guide/` before the declaration.

## Context

- `.github/workflows/guide-pages.yml` (its head says how a release is published: never replaced; a tag that exists fails) and `release/firmware/versions.env` (`GUIDE_TAG`, `GUIDE_SHA256`; pinned in a pull request that `fw-pi-install` tests).
- `lanes/fw/findings/T-0329.md` for how the last pin was made. ADR-0023's dated note on OP-10's guide condition (T-0470).
- The card data's pin `INDEX_TAG` is looked at in the same change: if `vision-index.yml` has published a newer index by then (first due 2027-01-05), move it as T-0538 says, or say why not.
- Sessions cannot publish a release themselves: route through the workflow (ladder rung 2).

## Acceptance criteria

- [ ] A guide release built from a commit of `main` that holds every guide edit of T-0570 exists, and `GUIDE_TAG` and `GUIDE_SHA256` name it.
- [ ] `python3 meta/order_point.py` reads OP-10 "met" at the branch's head, or the finding says which other clause is open.
- [ ] `fw-pi-install`, `guide pages`, `release checks` and `board` pass.
- [ ] Finding with evidence tags, Impacts (the synthesizer: start the `order point` job at the merge commit), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

Editing a guide's text. The declaration and OP-14's list, which are the synthesizer's.

Created by R-20261230-1704-synthesizer (2026-12-30) from the order point reading at d5792308 (run 52798461354: 11 lines met, OP-10 not met for the guide pin only, OP-11 and OP-14 by hand).

Note from R-20270101-1704-reviewer (2027-01-01): T-0570's cold read found OP-11 not met, so T-0612 to T-0616 joined `depends_on`: the pin follows the last guide edit and the second read.

Note (R-20270102-0304-synthesizer, 2027-01-02): T-0597 (qa) and T-0601 (fw) joined `depends_on`. Each edits `release/guide/SETUP.md` (a `**First build:**` line for a new B-007 step; a row for a new stop or warning of `install.sh`), so merged after this task either would put `GUIDE_TAG` behind again.

Note from R-20270102-1404-reviewer (2027-01-02): T-0616's second cold read found OP-11 not met (two household things, corrected in its own pull request), so T-0627, the third read, joined `depends_on`.
