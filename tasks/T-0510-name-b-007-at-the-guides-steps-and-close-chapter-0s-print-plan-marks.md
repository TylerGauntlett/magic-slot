---
id: T-0510
title: Name the first-build bench page at the nine guide steps it reads, and close chapter 0's two open marks on the print plan
lane: docs
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0503, T-0506]
needs: none
outputs: [release/guide/ASSEMBLY.md, release/guide/SETUP.md, lanes/docs/findings/T-0510.md]
claimed_by: R-20261229-1951-worker-T-0510
---

## Goal

Two things the guides do not yet say. B-007 (the first build's bench page) takes 23 readings at the guides' own steps, but no guide step names it, so a builder who follows only the guides never meets it.
And the assembly guide's chapter 0 still says the print plan does not exist; it does since T-0473. Both are worth closing before OP-11's cold read.

## Context

- `lanes/docs/INBOX.md`, the lines "from T-0481" (the nine steps: A-3.12, A-11.6, A-11.7, A-12.12, A-24.12, A-25.12, S-4.11, S-5.2, S-7.3) and "from T-0473" (chapter 0's two `OPEN`s)
- `human/bench/B-007-first-build.md` (which reading belongs to which step); `lanes/qa/findings/T-0481.md`, "where every first build statement went"
- `release/print/print-plan.md` and `cad/print_set.py`: take colours, plates, grams and hours from the plan **after T-0506** (before it, two bins are in the wrong colour and the black spool count is one short). Do not copy the figures in the inbox line.
- `STYLE.md` and the rule on assumed tags under `release/` (`[assumed: what; settled by …]`)

## Acceptance criteria

- [ ] Each of the nine steps ends by naming the B-007 step to read there. A step whose number has moved since T-0481 is found by its content, and the finding lists old and new.
- [ ] Tags under `release/guide/` that say "settled by the first build" name B-007 and its step where one exists.
- [ ] Chapter 0's two `OPEN` marks on the print plan are closed: it points at `release/print/print-plan.md` and says where the print files come from. Figures are read from the plan, or the chapter states none; `test_check_guides.py` or `print_set.py --check` holds whatever it states.
- [ ] No step is renumbered. `check_guides.py`, `release checks`, `bom` and `guide pages` pass.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Publishing or pinning the guide release (OP-10, the last change before the order point). The user manual (app's T-0498 and T-0500 edit it).

Created by R-20261229-0122-synthesizer (2026-12-29) from the reviews of T-0481 (#717) and T-0473 (#709).
