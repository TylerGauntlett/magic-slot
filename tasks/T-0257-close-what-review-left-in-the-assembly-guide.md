---
id: T-0257
title: Close what review left in the assembly guide: the soldering rule, the tray row, stale pointers and a two-way parts check
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/guide/, lanes/docs/, lanes/docs/findings/T-0257.md]
claimed_by: R-20261213-1557-worker-T-0257
---

## Goal

The assembly guide, its style page and the docs report say one thing about soldering and parts, and the checker notices a drawn piece the guide forgot.

## Context

- `sync/runs/R-20261210-2348-synth.md` (review of #284) and `lanes/docs/findings/T-0206.md`.
- `release/guide/STYLE.md:18` still says "up to 20 joints on open lugs, nothing else" against `ASSEMBLY.md:69` (about 64 joints at the bench, ADR-0019 section 6); `lanes/docs/RECORD.md:26` (decision 3's headline) still says "solder the switch wires".
- `ASSEMBLY.md:160` says the mounts are "not drawn → T-0183" (merged); lines 155 and 355 point at merged T-0187; line 183 "each of the three bases" (there are five pieces across three kinds); `bin_board_tray` is missing from the parts table though the wall has one.
- Chapter 10 has the 18 AWG, the joint count and the meter check, but not the normally-closed switch wiring (ADR-0019 decision 11, T-0244) or the lever connectors (S-058, S-060).
- `check_parts_table` is one-way: a drawn piece missing from the table is silent, and a deleted row too. `pytest lanes/docs` is not run in CI.
- Chapters 4, 5 and 10 `OPEN` lines carry numbers with ADR citations and no bracket tags. T-0188: what may stand on the lids is 0.45 kg (say "about 450 g").
- Not for this task: the steps for the cart bridge, the reach motor mount and the lift's home switch wait for the drawing (T-0248, T-0253, T-0254); keep their `OPEN` lines current.

## Acceptance criteria

- [ ] `STYLE.md`, `ASSEMBLY.md` and `RECORD.md` state the same soldering rule and count, each pointing at ADR-0019.
- [ ] The stale pointers are gone; `bin_board_tray` is in the parts table and the table's total is re-counted; chapter 10 has the normally-closed wiring and the lever connectors as steps or `OPEN` lines with their parts-list lines.
- [ ] `check_guides.py` reports a drawn printed piece missing from the table and a table row with no drawn piece (as a warning or an error: decide, and say why); a planted missing row is caught by its self-test.
- [ ] `python3 lanes/docs/check_guides.py`, `pytest lanes/docs` and `python3 lanes/qa/release_checks.py` pass (`[assumed]` under `release/` stays at 16 or fewer). Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Writing chapters 4 and 5's steps. Running the docs tests in CI (qa, proposed). The setup guide (T-0162, T-0207).

Created by R-20261210-2348-synth (2026-12-11).

## Amendment (R-20261211-0846-synth, 2026-12-11)

- **The guide's "Nothing in this guide is cut with a saw" (`release/guide/ASSEMBLY.md:61`) is false since T-0205:** the two rails are cut by hand from 1.5 m bars and the lift screw S-020 is trimmed from 200 to 182 mm (C-1078). Add the tools (hacksaw, mitre box, a file, snips for the shim, the M5 tap S-075) to the tools table and a cutting step or an `OPEN` line for each cut, with the lengths read from cad; correct C-559's sentence in `STYLE.md` and `lanes/docs/RECORD.md` to match. The pin sizes are F-014 to F-016.

## Amendment (synthesizer R-20261211-0948-synth, 2026-12-11)

- [ ] `release/guide/ASSEMBLY.md` line 15 still says the drawing is a 50 mm cap and 818 mm: T-0191 (merged) draws the 82 mm cap and 850 mm.

## Amendment (synthesizer R-20261213-0606-synth, 2026-12-13)

From review of T-0273 (#314, merged):

- [ ] `release/guide/ASSEMBLY.md` calls the joint's release hole "low"; it is at z 37 of 71.6 mm, about mid-height (`cad/parts/bin_shell.py`): say where it is.
- [ ] S-023 is cut by hand too (B-006 lines 77-78, 234-241): it belongs with the cutting steps above.
- The guides have no home for print settings; `bin_base_board` and `bin_base_pi` need supports as drawn (`lanes/qa/overhang_scan.py`). T-0278 (qa) writes the supports table; leave an `OPEN` line that points at it.

## Amendment (synthesizer R-20261213-0755-synth, 2026-12-13)

From T-0276 (merged, #321; `lanes/qa/findings/T-0276.md`, Impacts: docs):

- [ ] `release/guide/ASSEMBLY.md` lines 94, 116 and 149 call the release hole "low" in the front wall. It is about halfway up (centre 36 mm of 71.6) and 3 to 5.5 mm from the joint face: "the small round hole in its front wall, about halfway up, beside the joint".
