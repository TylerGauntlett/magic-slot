---
id: T-0613
title: Write the assembly steps that fit the machine's screen
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0570]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0613.md]
claimed_by: R-20270101-1838-worker-T-0613
---

## Goal

The assembly guide has no step for the screen (S-043), its frame, its flat cable (S-056) or its power lead, and the setup guide uses it. After this task a builder can fit it from the guide alone.

## Context

- `lanes/qa/cold-read/OP-11-bb13b776991a.md`, gap 1, and the `OPEN` at the start of chapter 18: it goes on before step 18.7, while a hand still reaches the Pi
- `lanes/cad/findings/T-0144.md` (frame, screws, the cable's way), `lanes/cad/findings/T-0197.md` (386 of 457 mm), `docs/interfaces/ICD-02-electrical.md` section 3 (the plug) and step 4.11 (the three pins kept free)
- The frame is screwed to the lower tower segment, which today is set down in step 18.11: settle the order so the cable can still be plugged in at the Pi
- Chapter 18 is full at 12 steps, so a chapter of its own and a renumbering are likely: every pointer to a moved step moves too, in the other guides, the bench pages, `cad/`, `lanes/elec/scripts/bins_out.py` and the app's texts
- Two sentences wait in docs' inbox and go in with this (C-2737): step 24.11, how the lead is folded; the silicone link's cut, kept to half a millimetre

## Acceptance criteria

- [ ] Steps in `STYLE.md`'s format fit the display in its frame, the frame on the tower, the flat cable and the power plug, each naming its parts by ID and its way round. The `OPEN` is gone.
- [ ] The parts table's row for `screen_frame` names its chapter, and each changed chapter's parts list equals the sum of its steps.
- [ ] No pointer to a renumbered step is left behind (`grep` for each, listed in the finding).
- [ ] `guide pages`, `release checks`, `bom`, `demo` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

The magnets and the panes (T-0614). Rendering pictures.

Created by R-20270101-1704-reviewer (2027-01-01) from the review of T-0570 (#878), the cold read for OP-11. It holds the order point.
