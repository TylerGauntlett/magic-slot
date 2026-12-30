---
id: T-0525
title: Put the held cart's three open questions into B-002 and B-007, and say what TH-F12 asks at four columns
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0522]
needs: none
outputs: [human/bench/B-002-pick-rig.md, human/bench/B-007-first-build.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0525.md]
claimed_by: R-20261230-1517-worker-T-0525
---

## Goal

Four merges of 2026-12-29 each left one line for a bench page in qa's inbox and none has a task. After this task B-002's held-cart row and B-007 step 3.4 carry them, and the 20 minutes of TH-F12 say which
wall they are for: since T-0516 a first calibration takes about 16 min at three columns and passes 20 at four.

## Context

- `lanes/qa/INBOX.md`, the lines "from T-0486", "from T-0493", "from T-0494" (the text to use), and the findings they point at: read only "Impacts on other lanes" of each
- `lanes/sim/findings/T-0516.md`: the calibration's time by number of columns (grep "minutes"); `lanes/qa/thresholds.md` row TH-F12 and section 9
- B-002's held-cart row and B-007 steps 3.2 and 3.4: find them with `grep -n`, do not read the pages whole
- T-0522 is merged and already says in TH-F12 and B-007 step 3.2 that the 20 minutes are for up to three columns, about 16 expected: criterion 4 then only asks whether that wording is enough; T-0523 (app) words the calibration's time for the app and the manual, not for the bench

## Acceptance criteria

- [ ] B-002's held-cart row says how to check that a card picked with the cart 1.25 mm off hangs 1.25 mm off the cup and the pile is not dragged (T-0493), with a record cell and what each outcome changes.
- [ ] The same row says that its result settles `_TRACK.look_every` (5, `[assumed]`) as well as `HOME_EVERY` (T-0494), naming both files where the values live.
- [ ] B-007 step 3.4 has the one line from T-0486: after `track_slips` went up or a `HOME` failed on X, pull the 24 V plug and push the cart by hand one column each way. No new mark.
- [ ] TH-F12 states the wall it is for. Either it stays 20 min for the three-column machine and names the time a fourth column adds, or it becomes a figure per column; the finding says which and why, and B-007 step 3.2 and `thresholds.md` agree.
- [ ] B-007 has a line at guide step 14.7 (T-0503): the thickness the calipers read on the strip that sets the beam square, and whether the strip still only just slides in front once the two screws are tight. It settles that step's `[assumed]` 0.35 to 0.45 mm.
- [ ] `release checks` check 7 and `bom` pass (both read the bench pages). Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The calibration's time in the app, ICD-04 and the user manual (T-0523). Changing `HOME_EVERY` or `look_every` (B-002 decides; T-0520 says whether `HOME_EVERY` may grow on the twin).

Created by R-20261229-1125-synthesizer (2026-12-29) from the review notes of T-0486, T-0493, T-0494 and T-0516.
The criterion on guide step 14.7 was added by R-20261229-1643-reviewer from review of T-0503 (#748).
