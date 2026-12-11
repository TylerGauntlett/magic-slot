---
id: T-0191
title: Draw the 82 mm end cap with the rack stub and striker, and the tower base with the jack and no track motor seat
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0187, T-0190, T-0180]
needs: none
outputs: [cad/, demo/cad_positions.json, lanes/cad/findings/T-0191.md]
claimed_by: R-20261211-0757-worker-T-0191
---

## Goal

Both ends of the wall are drawn as decided. Piece 4 of T-0167's decomposition.

## Context

- `docs/decisions/ADR-0027-*.md` with Amendment 1; ICD-01 sections 2, 3 and 6; `lanes/mech/findings/T-0166.md`; `lanes/cad/findings/T-0167.md` (the decomposition this task is one piece of, and the rack curb already drawn in `cad/parts/_rack.py`)
- `tasks/T-0167-*.md`: its three amendments still apply (keep-outs in the trough, the 12 mm reserve along every joint wall, the X home channel at x −117 to −111, y 153 to 177, the beam tube loop R 12.5)
- The wall stays the drawn 3 × 2 until T-0192 regroups it; the blueprint must keep building. Run `python3 demo/cad_sync.py` and the browser page tests (`npm ci --prefix demo`, `DEMO_BROWSER_REQUIRED=1 python3 -m pytest demo/tests`) before pushing
- The cap reads `P.ENCLOSURE_ENDCAP_MM`, which is 50 in the twin and must be 82 (ADR-0027 Amendment 1): T-0177 (sim) owns the twin's change; if it has not merged, propose the one-line change in your finding and draw from a local constant that a test compares with the ADR
- Rack stub of 22 teeth (68.9 mm) from `_rack.rack(teeth=22)`; the striker and wall-end switch as T-0180 (mech) places them; the jack in the tower base's left end wall (ICD-02 section 7, ADR-0019)

## Acceptance criteria

- [ ] End cap 82 mm with stub and striker and without rail sockets; tower base without the track motor's seat, with the jack, the fuse holder's place (ADR-0019) and room for the X home channel; in the manifest, each printed part ≤ 250 mm
- [ ] `python3 cad/build.py`, `pytest cad/tests`, the demo check and the collision sweep pass; `demo/cad_sync.py --check` matches
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- What stands in the bases (T-0183); regrouping the assembly (T-0192)

Created by R-20261206-0922-synth (2026-12-06).

## Amendment (R-20261209-0523-synth, 2026-12-09)

- From T-0187 (merged): the cap base loses its end saddle and stop, keeps x 0 to 12 clear at y 153 to 177, and gets a female joint face. `verify()` now asserts the cap carries no rail. See `lanes/cad/findings/T-0187.md`.

## Amended by R-20261211-0624-synth (2026-12-11)

- T-0190 (merged) holds the drawn 50 mm cap's conflict with the riding track motor as what-if 6 in `track_motor_mount.py`'s `verify()` and as four `cap_base` lines in `ACCEPTED` (`simulation/blueprint/collide.py`: the motor, its shaft, the pinion and the mount). The sweep fails on a listed conflict that stops happening: delete all four lines and the what-if in this pull request, and add `simulation/blueprint/collide.py` to what you touch.
- Run `python3 demo/cad_sync.py` after moving parts.
