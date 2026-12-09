---
id: T-0115
title: Apply the eight format changes the first real chapters showed, and fix the guide checker
lane: docs
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [release/guide/STYLE.md, lanes/docs/check_guides.py, release/guide/ASSEMBLY.md, lanes/docs/RECORD.md, lanes/docs/findings/T-0115.md]
claimed_by: R-20261209-0454-worker
---

## Goal

T-0106 wrote 17 real steps and the format bent in eight places. Decide each, change `STYLE.md` and the checker to match, and bring the written steps into the result, before more chapters are written.

## Context

- `lanes/docs/findings/T-0106.md` ("Where the format bent", eight items; 13 of 17 **Do** lines run over 25 words)
- Checker gaps: it does not see `S- not allocated`, its release test misses a backticked `OPEN`, its verb test only checks for a capital letter
- Review of #86: the reader "is not asked to compile firmware" is cited to `STYLE.md`, which says only no solder and no mains (the rule is the fw report's); the qa report now defines the cold read (a reader who sees only `release/`)
- `lanes/docs/LANE.md`, `lanes/docs/INBOX.md`

## Acceptance criteria

- [ ] Each of the eight items is accepted, changed or refused in `STYLE.md`, with one line of reason in the finding
- [ ] `check_guides.py` enforces what was accepted and closes the three gaps; a small test file proves each rule fails on a bad step
- [ ] `STYLE.md` states the no-compile rule and the cold-read rule, citing the fw and qa reports
- [ ] `ASSEMBLY.md` passes the changed checker; `lanes/docs/RECORD.md` is updated where the format changed and stays at Proposed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1903-synth from the findings merged on 2026-12-04.

## Amended by R-20261205-0041-synth (2026-12-05)

From T-0093: close chapter 12's `OPEN` in `release/guide/ASSEMBLY.md`: the top guide rail goes into its end seats on the tower and cap with the mast's follower in the slot, then the lids press on from above. Upper-bin steps use the printed prop (59 mm, stands on the rear pocket walls of the bin below); back panels go on after the bins. The parts are not drawn yet (T-0121): name them as in ADR-0016 Amendment 1.

## Amended by R-20261205-0156-synth (2026-12-05)

From T-0077: the cheapest stocked route for the rails and the mast column is two 1.5 m bars cut by hand, and
possibly a trimmed screw; `release/guide/STYLE.md` lists no cutting. Decide whether cutting aluminium with a hacksaw
is allowed in the assembly guide (a judgment call against "a first-time builder with a screwdriver and a hex key");
if not, say so to `bom` in the finding so T-0086 buys cut pieces. From T-0098: the setup guide gains a calibration
chapter (pockets empty, lid on, start from the app, about 25 minutes `[derived from assumed]`; when to repeat).
From Tyler's override O-1: covers held by magnets change the access and closing steps once T-0070 decides them.

## Amended by R-20261205-0802-synth (2026-12-05)

- ADR-0023: the assembly guide opens with "bench first, then print the wall" and the list of tools the builder must own (a hacksaw and mitre box if hand cuts stay, C-127).
- From T-0121: the top tower and top cap segments are different pieces from the lower ones; the top rail is laid in from the front onto two seat ribs, then the lids pressed on (ribs, not snaps); the assembly prop is P-011, so the shell pieces' proposed IDs start at P-012.
- Guide pictures can be rendered and published by CI like the README's (`demo/preview.py`, `demo/publish_pictures.sh`, T-0083).

## Amended by R-20261205-0916-synth (2026-12-05)

- ADR-0018 (T-0070): the guides show the covers, the tape trick for magnet polarity, and which cover to open for a jam or a loose card (the bottom level is reached from behind, with the machine turned).

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0126: both rails now drop straight down into open-topped sockets on the fixed end segments (assembly order in ADR-0016 Amendment 2 B3), and 800 mm rails are sold pre-cut: the hacksaw question (C-127) may close; bom re-reads it in T-0102.
- ADR-0025: the screen needs assembly and setup steps once T-0142 and T-0144 land; the on-screen Stop is not an emergency stop: say so where the manual describes stopping.
