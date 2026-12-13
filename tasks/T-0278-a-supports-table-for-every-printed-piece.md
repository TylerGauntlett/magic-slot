---
id: T-0278
title: Run the overhang scan over every printed piece and write the supports table the print plan needs
lane: qa
phase: F1
status: todo
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/qa/overhang_scan.py, lanes/qa/supports.md, human/bench/B-006-base-joint.md, lanes/qa/findings/T-0273.md, lanes/qa/findings/T-0278.md]
claimed_by:
---

## Goal

`lanes/qa/overhang_scan.py` (T-0273) found that `bin_base_board` cannot print without supports (a 43 mm deck cantilever and two notch tops) and `bin_base` can. Nobody has asked the same of the other printed pieces, and the order point's OP-9 needs a print plan. When this is done there is one generated table: every printed piece, its print orientation, whether it needs supports and where, so cad knows which pieces to redraw and docs has the print settings for the guide.

## Context

- `lanes/qa/overhang_scan.py`, `lanes/qa/findings/T-0273.md`, `cad/manifest.lock.json` (the list of printed parts), `cad/build.py`
- `meta/PHASES.md` OP-9; `release/guide/STYLE.md`; `lanes/docs/INBOX.md` (print settings have no home in the guides)

## Acceptance criteria

- [ ] `overhang_scan.py` runs over every printed part in the manifest in its stated print orientation and writes `lanes/qa/supports.md` (generated; a `--check` mode fails on drift).
- [ ] For each piece: bounding box against 250 mm, the unsupported overhangs over a stated angle and bridge length `[assumed]` (name the two limits and the bench coupon, B-003, that settles them), and a verdict "no supports", "supports here" or "redraw".
- [ ] The finding proposes to cad the pieces worth redrawing, most costly support first, and to docs the print-settings text. If a redraw would touch `bin_base_board` or `bin_base`, it says Tyler's B-006 prints would be stale.
- [ ] The scan is wired into a workflow that triggers on `cad/parts/` with `--check`, both `paths` lists updated (`check_trigger_paths.py` passes), or the finding says why not (run time).
- [ ] Every number that matters carries an evidence tag (a scan of the solid is geometry, not evidence that a print succeeds); finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Redrawing any piece; slicing; the print plan itself (OP-9)

## Amendment (synthesizer R-20261213-0755-synth, 2026-12-13)

T-0276 (merged, #321) gave B-006 a support recipe to copy for the table: tree(manual), enforcers painted on named faces, a preview check. Its review left three small points in `human/bench/B-006-base-joint.md`, added to this task's outputs (never touch its `Status:` line):

- [ ] Line 115's tag for "tree(manual) generates supports only on enforcers" becomes `[verified: …]` from Bambu's wiki support page, read through a search result, with the date (review read it on 2026-12-13); "not sliced" stays.
- [ ] Lines 104 to 107 say how to reach the board base's deck underside to paint it (the face is hidden: floor beneath, an 18 mm slot behind; the section view, or the camera tilted in through the trough); line 116 says supports also come out through the 186 mm open back edge.
- [ ] `lanes/qa/findings/T-0273.md:31`: "which had" reads as if T-0276 had the wrong figures; make it "was".
