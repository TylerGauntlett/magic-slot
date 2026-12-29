---
id: T-0505
title: Read the magnets' grade from one place in the three scripts that use it, and the covers' weights from the drawing
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0459]
needs: none
outputs: [lanes/cad/magnet_pull.py, lanes/mech/cover_check.py, lanes/elec/scripts/cover_sensor.py, lanes/elec/scripts/magnet_grades.py, lanes/cad/findings/T-0505.md]
claimed_by: R-20261229-1704-worker-T-0505
---

## Goal

The magnets' grade (N48, S-041) is typed three times: `GRADE` in elec's `cover_sensor.py`, `BR` in cad's `magnet_pull.py` and `BR` in mech's `cover_check.py`. Changing cad's alone changes no result, because the scale to the seller's pull takes it out again (T-0459). `magnet_pull.py` also types the covers' weights, and its cap lid is 76 g where the drawn one is 109 g. Give the grade one home and the weights one source.

## Context

- `lanes/elec/findings/T-0459.md`: "A trap for whoever repeats this", Impacts (`cad`, `mech`), and the table
- `lanes/elec/scripts/magnet_grades.py`, `pull_model()`: how a pull is carried to another remanence, and what it has to work round today
- `lanes/cad/magnet_pull.py` (`BR`, `SELLER_PULL_N`, `COVERS`); `lanes/mech/cover_check.py` (`BR`, `PULL_STEEL_N`, the 8.6 N assert); `cad/parts/bin_shell.py`, `cover_masses_g`
- Who reads them: `grep -rn 'magnet_pull\|cover_check' --include=*.py --include=*.yml .`. Some of these run without build123d, so the weights may have to stay typed with a test that holds them to the drawing

## Acceptance criteria

- [ ] The grade and its remanence are stated in one file; the other two read it. Changing that one value changes the reed fields and the pulls together, and a test shows it.
- [ ] The covers' weights come from the drawing, or stay typed with a test in `cad` that fails when a typed weight leaves the drawn one by more than a stated tolerance.
- [ ] With the grade at N48, every check that read these files still passes; the finding lists each figure that moved (the cap lid's force at least) and where it is quoted (ADR-0018, ICD-01, the demo, `lanes/qa/thresholds.md`). A quoted figure outside this task's outputs is proposed, not edited.
- [ ] `cad`, `demo`, `elec cables` and `board` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing the grade or the seller, and `release/bom/bom.csv`. Loosening a limit.

Created by R-20261228-1803-reviewer (2026-12-28) from review of T-0459 (#704).
