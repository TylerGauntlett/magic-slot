---
id: T-0278
title: Run the overhang scan over every printed piece and write the supports table the print plan needs
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/qa/overhang_scan.py, lanes/qa/supports.md, human/bench/B-006-base-joint.md, lanes/qa/findings/T-0273.md, lanes/qa/findings/T-0278.md]
claimed_by: R-20261222-0658-worker-T-0278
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

## Amendment (synthesizer R-20261213-0914-synth, 2026-12-13)

T-0255 (merged, #329) made the wall-end leaf 1.8 mm thick and takes its stiffness k at the lever's tip, 51.05 mm over the floor (ICD-01 section 6). B-006 steps 3.8 and 3.9 are written for a 2.0 mm fin pushed at 53.2 mm.

- [ ] B-006 steps 3.8 and 3.9, their Record rows and TH-J2k follow the 1.8 mm leaf: where to push (51.05 mm), the new k band (0.184 to 0.342 N/mm `[calculated, mech T-0255]`: read it from `python3 lanes/mech/section_check.py`, not from this text) and the gauge. The page says the leaf's clearance to the cap's wall is read at the lever's contact height (mech states the point in T-0287; review computed the free end bends about 0.6 mm more).

## Amendment (R-20261214-1504-synth, 2026-12-14)

- **From T-0252 (#339, merged):** the top rail is now cut per column and has seams. B-006 should read the step at a top-rail seam (≤ 0.2 mm `[assumed]`) as it does for the track rail, and whether the snap on the frame's rib holds both ends up under the lids; the frame's print shrink over 214.6 mm (≤ 0.23 % `[assumed]`) can be read off the first frame print. Add the rows where B-006's parts allow it (say which part of B-006), without making Part A need anything bought.

## Amendment (R-20261222-0510-synth, 2026-12-22)

- **From T-0254 (#359, merged):** B-006 Part B's striker leaf changed (1.8 mm thick at 69.5, not the 2 mm, 57 mm fin the page describes in its questions table and steps 3.6 to 3.9); Part A is unchanged and nothing is printed yet.
- [ ] B-006 Part B's rows and TH-J2k describe the leaf as drawn; the page says Part A's two prints did not change.
