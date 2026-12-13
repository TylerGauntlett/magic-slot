---
id: T-0252
title: Cut the top rail into 543 + 216 mm pieces on the frames' ribs and take the cap's two sockets away
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0251]
needs: none
outputs: [cad/, demo/cad_positions.json, lanes/mech/cover_check.py, lanes/cad/findings/T-0252.md]
claimed_by: R-20261213-1621-worker-T-0252
---

## Goal

The top rail grows with the wall as the track rail does (T-0187): one 543 mm piece for the starter and 216 mm per added column, each seam held on a frame's rib (ADR-0027 section 2, O-3 and O-5). Second of T-0188's children.

## Context

- `lanes/cad/findings/T-0188.md`, "Proposed next tasks" item 2; `track_rail_pieces()` is the pattern.
- `lid_load_kg()`'s rail span becomes 216 mm: the rear-edge limit rises; the quoted 0.45 kg is the lift's figure and stays unless the arithmetic says otherwise.
- The checks that assume two sockets: verify() part 3, `test_the_rails_stand_in_sockets_that_fail_when_broken`, the corridor's socket cut-outs.
- If T-0251 left the last frame against the cap to this task, do it here.

## Acceptance criteria

- [ ] `top_rail_pieces()` gives 543 + 216 mm pieces for two, three and four columns; the frame's rib sits in the top slot 12 mm past each seam; the cap's two sockets are gone and the checks for them rewritten and shown to fail when broken.
- [ ] `retriever_envelope.py` and the collision sweep show the roller follower crossing every seam; the step at a seam is stated with its tag.
- [ ] `cover_check.py` prints the lid figures on the 216 mm span and still asserts the quoted load.
- [ ] `python3 cad/build.py`, `pytest cad/tests`, `python3 lanes/mech/cover_check.py`, `python3 demo/cad_sync.py`, the demo page tests and the collision sweep pass; no printed part over 250 mm.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The end cap at 82 mm (T-0191); building the assembly as starter plus add-on (T-0192).

Created by R-20261210-2348-synth (2026-12-11).

## Amendment (synthesizer R-20261211-0948-synth, 2026-12-11)

T-0191 (merged) kept the cap's top-rail socket and moved it 32 mm in (`_rail_socket` with `end == "cap"`, `CAP_RAIL_GAP`); its ledge and front web now hang off the rear wall with nothing beneath, and ICD-01 line 209 says "no rail, no socket". This task removes that socket, `CAP_RAIL_GAP` and the offset; `RAIL_END_GAP = 6.0` at `bin_shell.py:148` is derived again, not a literal.

## Amendment (synthesizer R-20261213-0914-synth, 2026-12-13)

T-0251 (merged, #327) drew the frame's hook as a 3 mm tab in a slot through the lintel's top plate, with **zero nominal play backward** (the tab bears on the lintel's rear wall at y 14.4). Review: nothing else locates the frame in y today, but this task's rib in the top slot will, 227 mm away, and print shrink could make the two fight.

- [ ] One of the two features locates the frame in y and the other has stated play; a check holds it.
- Mind: the cap now carries only the last frame's right tab in free air and its own socket, as T-0251's finding says.
