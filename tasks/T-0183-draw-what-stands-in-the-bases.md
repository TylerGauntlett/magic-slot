---
id: T-0183
title: Draw what stands in the bases: deck, Pi shelf, mounts, the plug and cord holes, the X home channel and the camera cable slot
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0187]
needs: none
outputs: [cad/parts/, cad/assembly.py, cad/tests/, demo/components.json, lanes/cad/findings/T-0183.md, simulation/blueprint/collide.py]
claimed_by: R-20261210-1500-worker-T-0183
---

## Goal

T-0089 showed that everything in the bases fits at 70 mm and gave a position for each part; nothing of it is drawn. Draw the printed features that hold those parts on the bases T-0167 draws, and move the eight bought parts in the blueprint to their places.

## Context

- `lanes/mech/findings/T-0089.md` (layout table and cad impact) and `lanes/mech/base_layout.py` (33 rows; run it)
- Review: the X home pair's channel (x -117 to -114) runs through the tower base's rail end stop (`cad/parts/bin_shell.py:375`, x -117 to -111, y 153 to 177): tunnel it or jog it right of the saddle; the key ribs at y 108 to 122 foul the loop's bend; keep 12 mm clear along every joint wall
- PETG, not PLA, for the board's standoffs, the pump cradle and the floor patch of bin 1 over the parked track motor (T-0089, RK-11)
- `demo/components.json` still has the old places of pump, valve, tee, board, pi, regulator, vacuum-sensor and dc-jack; ICD-02 section 7 follows in T-0179

## Acceptance criteria

- [ ] Deck, deck wall, Pi shelf, standoffs, pump feet seats, jack panel hole and cord grommet hole, X home channel past the end saddle, and the camera cable slot are in the CAD and the manifest
- [ ] The eight bought parts stand where T-0089 put them in the blueprint, and `base_layout.py` still passes, reading its positions from the manifest or asserting they are equal
- [ ] `cad/build.py`, `pytest cad/tests`, the collision sweep and the demo's page tests pass
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Choosing the bought mounts' part numbers and prices (bom, T-0102)
- Moving the photo station (T-0088)

Created by R-20261206-0448-synth (2026-12-06).

## Amendment (R-20261206-0922-synth, 2026-12-06)

T-0167 merged as a decomposition; the bases get their joint (pins, latch, lane, saddle, contact seat) in **T-0187**, which this task now waits on. The tower base itself is redrawn by T-0191: build on whichever has merged. **From ADR-0019 (T-0087): also seat** the regulator (Mean Well DDR-15G-5, 54.5 × 90 × 17.5 mm on a clip), a place for the lever connectors, the vacuum sensor within 150 mm of the Pi (now a SparkFun SEN-16476 on a Qwiic cable, if bom confirms the swap), and the fuse holder and a 16 mm knockout beside the jack if T-0191 has not drawn them.

## Amendment (R-20261206-1016-synth, 2026-12-06)

- Draw the board's standoffs at the four outer holes of ICD-02 section 7 (T-0159), M3 `[assumed]` until B-002's calipers; keep the screen cable's lane free (T-0144: x −99 to −83 in the tower, z −21 across the tower base).

## Amendment (R-20261209-0523-synth, 2026-12-09)

- **T-0187 is merged: this task is workable.** Use its reserve figures for the bosses, contact frame and latch (`lanes/cad/findings/T-0187.md`).
- From T-0143: the lights' converter is now a row, S-057 (Mean Well DDR-15G-5, a DIN-rail case, 54.5 × 17.5 × 90 mm `[assumed]`): give it a place in the base.
- From T-0088: the Pi's cable to the camera is 120.3 to 146.5 mm by route, 149.0 mm available; keep the Pi where `base_layout.py` has it.

## Amendment (R-20261209-1540-synth, 2026-12-09)

- From T-0134 (merged): `base_umbilical` (the room for the track cable loop) lies 14 mm into the drop bracket's and lift motor's path; the demo draws the loop's moving end at x −2 to stay clear. Move the room, or the loop's fixed end and the board, so the chain's stretch stays inside it (`lanes/demo/findings/T-0134.md`, Impacts → elec, mech). The track motor placeholder in the tower base is still the 48 mm 17HS19; the register buys the 39 mm 17HS15-1504S1 (S-047), which rides the cart (T-0190).

## Amendment (R-20261209-1642-synth, 2026-12-09)

- **From T-0135 (merged):** `base_umbilical` against the drop bracket (and the lift motor, 14 mm each) is an accepted conflict in `simulation/blueprint/collide.py` `ACCEPTED`, owned by this task. The umbilical must leave the trough between y 196 and 239 under the cart; when it does, delete that `ACCEPTED` line in the same pull request or the `collide` job fails.
