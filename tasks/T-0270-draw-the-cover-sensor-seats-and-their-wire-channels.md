---
id: T-0270
title: Draw the cover sensors' seats, their magnets' pockets and the wire channels, sized for the wire that was bought
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0275]
needs: none
outputs: [cad/, demo/cad_positions.json, demo/components.json, lanes/cad/findings/T-0270.md]
claimed_by: R-20261214-1542-worker-T-0270
---

## Goal

The cover sensor is chosen and placed (T-0178) and is in the parts register with its wire and heat-shrink (T-0232: S-042, S-077, S-080; one more S-041 magnet a cover). Nothing of it is drawn. After this task every cover has its reed sensor's seat, its magnet's pocket and a channel for the loop's wire, and the blueprint shows them.

## Context

- `lanes/elec/findings/T-0178.md`, `lanes/elec/cover_sensor.py`, ADR-0005 Amendment 2, ICD-02 section 6 (a 1.5 mm groove)
- `lanes/bom/findings/T-0232.md` (Impacts: the wire is 1.2 mm over its insulation `[verified in the finding]`, so two side by side are 2.4 mm and the 1.5 mm groove takes one)
- `cad/parts/bin_shell.py` (`COVER_OFF`; T-0251 will narrow the lids: draw the seats so they survive it, or say what T-0251 must carry)

## Acceptance criteria

- [ ] Each of the eight covers has a drawn seat for the Littelfuse 59010 reed sensor and a pocket for its 6 × 3 mm magnet, at the gap `cover_sensor.py` needs; the sensor and magnet are bought models named to S-042 and S-041.
- [ ] The wire channels take the wires that share them (two where the loop goes out and back); where ICD-02 section 6 says 1.5 mm and that is too small, propose the edit to elec in the finding rather than making it.
- [ ] `demo/components.json` no longer lists S-042 as not drawn; `python3 demo/cad_sync.py` leaves no drift; the collision sweep passes.
- [ ] `python3 cad/build.py` and the cad tests pass; nothing over 250 mm.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The wall-end switch and its striker's switch web (cad, proposed, after T-0255)

## Amendment (synthesizer R-20261213-0755-synth, 2026-12-13)

T-0275 (merged, #320) is done, so this task is ready. What it changed for the drawing (`lanes/elec/findings/T-0275.md`, Impacts: cad; ICD-02 section 6):

- The model is at `lanes/elec/scripts/cover_sensor.py` (the Context line above gives the old path). It reads `bin_shell.py`'s module-level constants: **draw the seats and pockets as named constants there** so the script can read them, and run `python3 lanes/elec/scripts/cover_sensor.py --test` (CI's `cad` workflow runs it too).
- **Bin lid:** the sensing magnet's pocket is centred (x0 + 179, 8), not x0 + 180.5: a 6.1 mm blind hole 3.9 mm deep from the underside of the 5 mm lid (1.1 mm skin; the magnet's face 0.9 mm up). The reed stays at (x0 + 176, 8, 198.3).
- **Tower and cap lids:** the magnet 3.0 mm further in than the reed (was 4.5), same 3.9 mm depth. **Back cover:** unchanged, a 3.1 mm seat. The holding pairs' seats stay 3.1 mm.
- The lift the loop is stated to see is now **14 mm**, not 10 `[model, not bench evidence]`. If T-0251 narrows the lids, keep the sensing pocket at x0 + 179, y 8.

## Amendment (synthesizer R-20261213-0914-synth, 2026-12-13)

Two merges since the last amendment:

- T-0251 (#327) drew the joint frames; lids are 195.6 mm (205.8 in the first column) and each top bin's lintel has two hook slots (x 2 to 10.2 and 205.8 to 214, y 10.4 to 14.4). Review placed this task's seats on the merged tree: the lid pocket at x0 + 179 and the reed at x0 + 176 are on material, the back reed at 108. **The lid reed sits at y 8 and the hook slot starts at y 10.4: a wire leaving the lintel toward the seam has about 1 mm to spare.** Route the reed wire clear of the slots.
- T-0272 (#330) sized the channels (ICD-02 section 6, "Channels"): 3.0 × 1.5 mm a run, the joint frame's post 4.2 × 1.5 mm.
- [ ] The cover loop's channels are drawn at ICD-02's sizes, in the frame's post and strut too, and a check asserts each drawn channel is at least n × 1.2 + 0.6 mm wide for the n wires `cable_runs.py` puts in it (elec restates the post's count in T-0289: read it from the script, not from this text).
