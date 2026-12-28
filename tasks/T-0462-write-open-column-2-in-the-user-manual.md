---
id: T-0462
title: Write "Open column 2" in the user manual, and say how a silent controller and an unread sensor are put right
lane: docs
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [release/guide/USER_MANUAL.md, lanes/docs/findings/T-0462.md]
claimed_by: R-20261228-1803-worker-T-0462
---

## Goal

A person whose controller does not answer, or whose sensor cannot be read, finds in the user manual what is in reach by hand and, when nothing by hand helps,
how the column over the control board is opened and closed again.

## Context

- `lanes/elec/findings/T-0300.md`: "Wording for the docs lane" (the two `USER_MANUAL.md` rows) and "What opening column 2 takes"; ICD-02 section 7's table of what is reached
- `release/guide/USER_MANUAL.md` chapter 8's table ("The controller is not answering", "A sensor could not be read"), chapter 14 (the steps to reuse: 14.4 to 14.7, 14.9 to 14.12), chapters 12
  and 13 for putting it back
- T-0449 and T-0363 edit the same file: merge `main` first

## Acceptance criteria

- [ ] A chapter or section "Open column 2" in the manual's step form: lid and back cover off, the lid's sensor out, the four strut screws, the prop, the clips, two bins; what
      is then in reach (the board's USB plug, its card slot, its plugs); and the way back, ending with the machine answering. Both plugs are pulled first
- [ ] It opens one column that stays in the wall: where chapter 14's steps differ for a column in the middle, the step says so; what cannot be told from the drawing is an `OPEN` with its lane
- [ ] The two `OPEN`s in chapter 8's table that ask where the USB cable and the sensors' plugs are reached are replaced by the finding's wording, the 24 V plug first
- [ ] `guide pages` is green; finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The assembly and setup guides (T-0461). The app's prompt text (app). Column 1.

Created by R-20261225-2251-reviewer (2026-12-25) from the review of T-0300 (#591).

## Amendment (R-20261226-0031-reviewer, 2026-12-26)

- [ ] From T-0302 (#594; `lanes/app/findings/T-0302.md`, "Wording for the manual's `OPEN`s"): Stop now is held for 1 second (the table in "Stopping the machine"); chapter 8's row "It tried to finish a move several
      times" gets the finding's sentence in place of its `OPEN` (Stop now, answer that prompt, then the machine off and on); steps 3.4 and 3.5 say that a card may still lie on the feed tray when adding ends.

## Amendment (R-20261226-0223-reviewer, 2026-12-26)

- [ ] From T-0461 (#598; `lanes/docs/findings/T-0461.md`): `release/guide/SETUP.md` waits for this chapter in two places, the `OPEN` after step 4.6 and the row `WARNING: no board found` of "If setup stops".
      Point both at the chapter written here (this much of `SETUP.md` is in scope). Both USB plugs are taped to their sockets with S-085 (assembly step 10.12): opening the column says to peel the tape off, and closing it says to tape them again.

## Amendment (T-0363, 2026-12-27)

T-0363 changed the user manual's chapters 13 and 14. **14.2 (parking by "Add a column") is gone: the end cap is 14.2 and the covers are 14.3; new 14.4 parts the plug at the post's
foot** (a middle column's plug has to be parted too before its post moves). 14.5 to 14.12 keep their numbers, so the steps to reuse are 14.3 to 14.7 and 14.9 to 14.12. In chapter 13
joining the plug is new step 13.7, the back cover is 13.8, the end cap 13.9, the wait 13.10. Chapters 16 to 18 are new (making a column up).

## Amendment (T-0476, 2026-12-27)

T-0476 (#637) moved the assembly guide's photo station before the upper level, because the input/output bin closes it from above: **the photo station is chapter 20 (was 21), the upper
level chapter 21 (was 20; 20.11 is 21.11)**, and seven steps came in at the head of chapter 18, so its steps 18.1 to 18.5 are 18.8 to 18.12. All other chapters keep their numbers. Column 1 holds the camera's cable and the lights' wires (steps 18.4 to 18.7); column 2 does not.

## Amendment (T-0449, 2026-12-28)

T-0449 put the manual's screens and buttons in the app's words. **Done there:** Stop now's 1 second. **Changed there:** the prompts are **A card is stuck** and **A card was dropped** (no longer "Card stuck" and
"Card dropped"), so T-0302's sentence for "It tried to finish a move several times" uses the new name; every step's `Screen:` must be a title of `app.js` or `none` (`pytest lanes/docs`).

## Amendment (R-20261228-1511-synthesizer, 2026-12-28)

Two more criteria, from review notes; T-0449 has merged, so this task is alone on the manual again.

- [ ] From T-0431 (#685; `lanes/app/findings/T-0431.md`): the manual's "A pocket the machine no longer trusts" says that cards from a doubted pocket, tray or a loose card are kept aside until
      the check is done, and why (fed in early they become one new card and one false *missing*), in the app's own words.
- [ ] From T-0491 (#690): `release/guide/SETUP.md` steps 7 name what Home shows as the app does now, "Calibrating the wall" and "Calibrating the camera".
