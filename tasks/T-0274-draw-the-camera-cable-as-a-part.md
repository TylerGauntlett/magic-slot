---
id: T-0274
title: Draw the photo station's camera cable as a swept part with a real bend limit, and check its route on the solid
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [cad/, demo/cad_positions.json, demo/components.json, docs/decisions/ADR-0013-camera-and-pi-placement.md, lanes/cad/findings/T-0274.md]
claimed_by: R-20261222-0603-worker-T-0274
---

## Goal

T-0269 (merged, #313) moved the camera's flat cable onto bay 1's floor top and down through `CAM_SLOT` at y 115 to 118, clear of the cart. Review found the route is a hand-written polyline, not a drawn body: the build-time check does not look at the solid, the collision sweep and the blueprint do not see the cable, and no bend limit is stated for a route with a 45° crease fold and a turn through a 3 mm slot. When this is done the cable is an instance like `display_cable`, and a wrong route fails the build.

## Context

- `lanes/cad/findings/T-0269.md`, `cad/parts/photo_station.py:401-428` (`cable_route()`, `cable_route_checks`), `cad/parts/bin_shell.py:1185`, `cad/tests/test_base_fit.py:176-204`
- ADR-0013 Amendment 2 (line 292 says the check "fails in every build": it does not; line 299 cites "ICD-02 section 5" for the 150 mm limit, `lanes/elec/scripts/pi_reach.py:40` says section 3)
- How `display_cable` is drawn and swept; `simulation/blueprint/collide.py` (`ACCEPTED` must not grow)
- ICD-06 section 1: the bay's inside is matte black for what the card mirrors; the pale cable lies on about 30 mm of the floor (vision inbox)
- T-0272 (elec) measures the same route's length; this task does not

## Acceptance criteria

- [ ] The camera cable is a drawn instance from the camera's socket to the floor's underside at `CAM_SLOT`, in the manifest and `demo/cad_positions.json`, with a `bom_id`.
- [ ] Its minimum bend radius (or the maker's folding rule for the flat cable) is looked up and tagged `[verified: <url>, <date>]`, or `[assumed]` with the bench row that settles it named; the route respects it, or the finding says where it cannot and what changes.
- [ ] The build-time check tests the solid (floor closed behind y 128, cable clear of `retriever_envelope.sweeps()`), so restoring T-0217's slot and groove fails `cad/build.py`, not only pytest. ADR-0013 line 292 then says what is true; line 299 cites the right ICD-02 section.
- [ ] ICD-06's change log has a line for T-0269's edit of section 1 (propose it to vision in the finding if the file is in another worker's hands).
- [ ] `cad / build`, `collide` (no new `ACCEPTED` line) and `python3 demo/cad_sync.py` (no drift) pass.
- [ ] If `bin_base_board` or `bin_base` changes, the finding says Tyler's B-006 prints would be stale.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The lens polariser's holder and the light strips' leads (cad inbox, proposed)
- Whether the cable is blackened or covered (vision decides; propose it)
- The cover sensors' seats (T-0270)

## Amendment (synthesizer R-20261213-0914-synth, 2026-12-13)

T-0272 (merged, #330) measured the cable and stated the route below `CAM_SLOT` in ICD-02 section 5: down, forward over the Pi, a 45° crease fold, across to the CSI socket at z −38; 165 to 182 mm of the 200 mm cable, limit 190 (`lanes/elec/scripts/pi_reach.py`, which reads `photo_station.cable_route()`).

- [ ] The cable is drawn along that whole route, under the floor too, and `pi_reach.py --test` passes on the drawn part.
- [ ] ICD-02 section 5 keeps "every bend at 4 mm radius or more" while the route needs two 45° crease folds (review of #330): state the fold as its own case with its own `[assumed]` limit until B-001 tries it, in the drawing's check and, through a line in elec's inbox, in ICD-02.
- [ ] ADR-0013's lines that say 150 mm and cite ICD-02 section 5 cite section 3 and 190 mm of 200; the `CAM_SLOT` comment in `bin_shell.py` that cites z −28 is corrected.
