---
id: T-0182
title: Draw the trays and the input/output bin as ADR-0016 Amendment 4 now places them: lip, magnet seats, hidden switch, grub-screw nose
lane: cad
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [cad/parts/, cad/assembly.py, cad/tests/, demo/, lanes/cad/findings/T-0182.md, simulation/blueprint/collide.py]
claimed_by: R-20261209-1616-worker-T-0182
---

## Goal

T-0165 re-placed the four items of Amendment 4 that failed review, in a section check only. Draw them so the build, the collision sweep and the blueprint show the tray Tyler will print: a 4 mm lip to z 67 with a magnet seat opened from the front and a boss for an M2 x 6 grub screw, the bin-face magnet seat, the input/output lintel solid to z 70, the switch pocket inside it with its window and plug, and the slotted Z home switch seat. Four points the reviewer found are settled only by drawing; settle them.

## Context

- `lanes/mech/findings/T-0165.md` (the cad impact line has every coordinate); ADR-0016 Amendment 4 as edited by T-0165; `lanes/mech/section_check.py` part 14
- Review of T-0165 in `sync/runs/R-20261206-0448-synth.md`: (1) the D2F lugs (`cad/bought/d2f.py:44`, 3.5 mm `[assumed]`) reach y 14.55, 1.45 mm from the lintel back and about 0.9 mm from the slope, and the wire route up to z 70 is not drawn; (2) the nose's x place is not fixed: the lever tip is at x centre + 31.15 and a 4.6 mm plug hole there passes the window edge at + 32.35; (3) a 3 mm lever cannot rest on a plug face with a 4.6 mm hole at its tip; (4) at R 12.5 the beam tube loop's right leg is over the tip idler pin at (12.5, 24.5): say the pin is flush or move one
- A PR that moves a cad part must run `python3 demo/cad_sync.py`; `demo/build.py` 183-185 and 1118-1120 still draw six tray springs and a pop: remove them here so the page tells the truth; never commit PNGs
- The machine is 251 mm deep over the lips (254 lip to post): the lip is on the tray, not the bin, so no printed part exceeds 250 mm; show that in the build's size check

## Acceptance criteria

- [x] The tray, the input/output bin and the Z home seat build as drawn in T-0165's finding, or the finding says what had to move and `section_check.py` part 14 is changed in the same PR
- [x] The four review points above are each closed by geometry or by a stated reason, with a row in a check that can fail
- [x] `cad/build.py`, `pytest cad/tests`, the collision sweep and the demo's page tests pass; the blueprint shows a lip, no spring and no pop
- [x] No printed part over 250 mm; the three M2 x 6 grub screws and any new bought part are named for bom
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The twin's `tray_release` and the `TRAY_RELEASE` macro (sim and fw, proposed)
- The starter and add-on column (T-0167); work on what is on `main` and say what T-0167 must carry over

Created by R-20261206-0448-synth (2026-12-06).

## Amendment (R-20261209-1642-synth, 2026-12-09)

- **From T-0135 (merged):** the collision sweep lists the three concept tray switches (`tray-switch-28`, `-29`, `-30`) as accepted conflicts with a held card, owned by this task. When they leave `demo/components.json` or move, delete the three `held card` lines of `ACCEPTED` in `simulation/blueprint/collide.py` in the same pull request, or the `collide` job fails and says which line (that is what happened to T-0135 itself when T-0134 removed the springs). This applies to a run already in progress: merge `main` before release.
