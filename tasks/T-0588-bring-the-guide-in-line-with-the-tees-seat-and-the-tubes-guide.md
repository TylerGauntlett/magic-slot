---
id: T-0588
title: Bring the assembly guide in line with the tee's seat on the board deck and the air tube's guide at the head
lane: docs
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0558, T-0581, T-0586, T-0587, T-0600]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0588.md]
claimed_by:
---

## Goal

T-0558 changed two printed pieces and the guide still describes the old ones. Step 14.8 cannot be done as written: it leads the cup switch's wires up through a slot in the mount plate that is gone. After this task the steps say what the pieces ask for.

## Context

- `lanes/cad/findings/T-0558.md`, Impacts (`docs`), "How the push depends on the free length" and "What had to change with it"; T-0586's finding, which may have changed the head again: read it first
- `release/guide/ASSEMBLY.md` steps 4.2, 14.8, 16.3 and 16.7, the parts table at the start (`bin_deck_board`) and the tie counts of chapters 4, 14 and 16; `cad/parts/bin_shell.py` `tee_seat()`, `tee_ties()`; `cad/parts/pick_head.py` `tube_guide()`, `PAIR_WAY`

## Acceptance criteria

- [ ] Step 4.2 and the parts table: the tee stands in its seat, third mouth up, one tie over each arm through four slots, both ties in their grooves under the deck; picture, check and "If not" follow.
- [ ] Step 14.8 leads `W13`'s wires out at the cage's rear, round the head and up through the guide, clear of the home switch of step 14.9.
- [ ] Steps 16.3 and 16.7 (or a new step at the end of the chapter's order that renumbers nothing): the tube pressed from above into the guide's clip (no tie there, T-0586), its free length set the way T-0586's finding says, the loop's fixed side left and moving side right, `W13` along the tube. A check says how the builder sees that the plunger still falls by itself.
- [ ] Step 16.4's free length above the chain's lift end: about 530 mm for the tube and 570 mm for `W13`, not 450 for both (`lanes/elec/findings/T-0587.md`, Impacts), read again from `cable_runs.py` if the head has changed since.
- [ ] Every tie, part and tool count of the changed chapters is right, and the number of S-076 the register's row counts agrees or is routed to bom.
- [ ] `guide pages`, `release checks`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The pieces themselves; the tube's cut length (T-0587 writes it).

Created by R-20261231-0807-reviewer (2026-12-31) from the review of T-0558 (#823). T-0570 (the cold read) waits for it.

Note from R-20261231-2321-reviewer (2027-01-01): step 16.4's criterion comes from the review of T-0587 (#849), which also put the new cuts (tube 2.1 m, `W13` 2,150 mm) into step 16.3 and the cutting table.

Note from R-20270101-0058-reviewer (2027-01-01): waits for T-0600 (cad), which may change the fitting, the clip and the tube's free length that steps 14.8, 16.3 and 16.7 describe. Read its finding first; if it draws nothing, the criteria stand as written.
