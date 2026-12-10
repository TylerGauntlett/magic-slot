---
id: T-0206
title: Bring the assembly guide, the docs report and the guide checker in line with this week's merges
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/guide/ASSEMBLY.md, release/guide/STYLE.md, lanes/docs/check_guides.py, lanes/docs/test_check_guides.py, lanes/docs/RECORD.md, lanes/docs/findings/T-0206.md]
claimed_by: R-20261210-2324-worker-T-0206
---

## Goal

Three merges of 2026-12-09 left the guide and its checker behind: the base joint replaced the bow-tie keys (T-0187), the delivery form was decided (T-0116) and review of T-0115 found checker gaps. Fix all three so the guide is true to the drawing and the checker catches what it claims.

## Context

- `lanes/cad/findings/T-0187.md`: pins, snap latch released with a 2 mm hex key, contact seat, leaf; `bin_key` is gone. `ASSEMBLY.md` lines 29, 53, 86-89 and `STYLE.md` 69-72 still list eight `bin_key` and the key step
- `lanes/docs/findings/T-0115.md`, `lanes/docs/findings/T-0116.md`; reviews in `sync/runs/R-20261209-0523-synth.md`
- `lanes/qa/release_checks.py` counts `[assumed]` tags under `release/`: lower its baseline if you remove one, never raise it

## Acceptance criteria

- [ ] `ASSEMBLY.md` and `STYLE.md` describe the base joint as drawn (no `bin_key`); "51 shell pieces" at line 22 agrees with the guide's own table.
- [ ] `check_guides.py --release` fails on `[derived from assumed` as it does on `[assumed`; step references are checked for every number in a list, and a free-form "Repeat 7.1-7.4" is caught or the style forbids it and the checker says so; the backticked-`OPEN` test isolates that form. A test for each.
- [ ] A check that every part ID in a guide (`S-`, `F-`, `P-`) is a register row or an ADR-0012 number, or a sentence in the finding saying why `release_checks.py` already covers it.
- [ ] `lanes/docs/RECORD.md`: the judgment-call table's last row no longer says delivery is undecided; Summary, "Free to change", "Would need re-approval" and "Supporting ADRs and findings" name decision 4 and findings T-0115 and T-0116; the stumble-log example uses `A-7.3`.
- [ ] `python3 lanes/docs/check_guides.py`, `pytest lanes/docs` and `python3 lanes/qa/release_checks.py` pass.
- [ ] Evidence tags. Finding with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Rewriting chapters 1, 2, 6, 7 and 11 for the column build (after T-0188 and T-0192). Building the pages (demo).

## Amended by R-20261210-1827-synth (2026-12-10)

- T-0183 (merged): `release/guide/ASSEMBLY.md` lines 36 and 89 still say 3 × `bin_base`; the starter is now `bin_base_pi`, `bin_base_board`, one `bin_board_tray` and a `bin_shell_cam` for the first bin (one fewer `bin_shell`). Take the parts list from `cad`'s manifest.
- T-0194 (merged): the wiring wording: every power wire 18 AWG; solder at the bench only, about 64 joints; a meter check at the jack before the board is connected (ADR-0019 decisions 8 and 9).

## Amended by R-20261210-2205-synth (2026-12-10)

- T-0198 (merged): the Z home switch is set under **column 0's top-level lid, from the open side**, the band's 1.9 mm judged by a 1.0 + 0.9 mm feeler stack; then the slotted stop tab in the well is set with the same feeler (ADR-0016 Amendment 4 D4, ICD-01 section 4). See `lanes/mech/findings/T-0198.md`.
- T-0203 (merged; ADR-0016 Amendment 3 C6): a drop of retaining compound on each idler pin before the bearings go on; the reach motor goes on its mount before the mount goes on the root block; the mast's lower end goes into the foot's socket with an M5 into its end bore. The bridge and mount are not drawn yet (T-0248): write the steps from the ADR and mark the pictures as to come. See `lanes/mech/findings/T-0203.md`.
