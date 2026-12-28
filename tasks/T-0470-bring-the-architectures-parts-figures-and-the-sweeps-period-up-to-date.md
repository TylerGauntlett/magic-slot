---
id: T-0470
title: Bring the architecture's parts figures and the lock sweep's stated period up to what is true, and hold the first to the register
lane: sys
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [docs/ARCHITECTURE.md, .github/workflows/lock-sweep.yml, meta/lock.py, lanes/sys/findings/T-0470.md]
claimed_by: R-20261228-1832-worker-T-0470
---

## Goal

Two statements in sys' files are behind what was built. `docs/ARCHITECTURE.md` (lines 17 and 118 on 2026-12-26) gives the machine's parts as $1,310.84 over 89 rows; the register prints 91 rows and a newer total after T-0284. And the lock sweep's comments say it runs every 30 minutes; GitHub runs it about every 6.5 hours (T-0457), which `meta/PROTOCOL.md` already says. Correct both, and make the first one unable to go stale silently.

## Context

- `docs/ARCHITECTURE.md`, `grep -n '1,310\|89 rows'`; the figures' source is `python3 lanes/bom/build_bom.py` (its "machine" total and row count); T-0200's finding for how the Cost section was last restated (C-1998 to C-2000)
- `.github/workflows/lock-sweep.yml` and `meta/lock.py`, the comments that give the sweep's period; ADR-0028; `lanes/sys/findings/T-0457.md` for the measured gap
- Review note T-0457's proposal: start the sweep on pushes to `main` too (only the `orphaned` label is late today). Decide it; cheapest to reverse wins
- A change to `docs/ARCHITECTURE.md` is listed in `human/REVIEW.md` section 6 by the next synthesizer: say in the finding what changed, in one line Tyler can read

## Acceptance criteria

- [ ] `docs/ARCHITECTURE.md` gives the register's machine total and row count as `build_bom.py` prints them, with the date, or points at the register without restating a figure.
- [ ] A check that already runs on pull requests (`board` or `bom`) fails when the architecture's figure and the register differ, or the finding says why a pointer needs none.
- [ ] The sweep's period is stated the same way in `lock-sweep.yml`, `meta/lock.py`, ADR-0028 (a dated note, not a rewrite) and `meta/PROTOCOL.md`.
- [ ] The finding decides whether the sweep also starts on pushes to `main`, and does it if so; `board` and `lock`'s own tests pass.
- [ ] From T-0321 (#606, C-2118): `meta/PROTOCOL.md`, "Worker session", says in one sentence that a pull request which moves `home_overtravel.py`, `cover_sensor.py` or `section_check.py` edits the figures on `human/bench/B-002-pick-rig.md` and `lanes/qa/thresholds.md` itself (check 7 of `release checks` names the page and both figures). Added by R-20261226-1734-synthesizer.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Any other section of the architecture. The lock's rules (stale times, adoption).

Created by R-20261226-0603-synthesizer (2026-12-26): review notes T-0284 and T-0457; sys held one ready task (C-2106).

## Amendment (R-20261226-1403-reviewer, 2026-12-26)

- [ ] From T-0469 (#613): the same section's "Left out, with no price settled" is no longer true. The filament is in the machine total (S-086, five
      spools of PLA; S-087, one of PETG) and the cord grommet is not a part (a printed bung, T-0412). Drop the paragraph or restate it from
      `lanes/bom/RECORD.md`, and correct the seller count beside it (27).

Amended by R-20261227-0530-synthesizer (2026-12-27), from the review notes of T-0329 (#623) and T-0350 (#634):

- [ ] From T-0329: OP-10's line in ADR-0023 Amendment 1 (a dated note, not a rewrite) and `release/MANIFEST.md` say what `meta/order_point.py` now asks: the pinned guide release is what `release/guide/` builds (`lanes/fw/guide_pin.py`).
- The machine figure moved again with S-088 (T-0350); take the register's as it prints on the day.

Amended by R-20261227-1518-reviewer (2026-12-27), from T-0393 (#657):

- [ ] From T-0393: ADR-0027 section 4's row on the track chain's loop gets a dated note with the figures as drawn: fixed mouth at x 416 (was 425), bend R24.6 (was 26.5), moving mouth 61 mm from the mast
      (`cad/parts/_loops.py`; `lanes/mech/section_check.py` reads them from there).
