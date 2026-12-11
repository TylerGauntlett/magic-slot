---
id: T-0202
title: Read the rail's and carriage's holes through CI, and correct the reach drive's fixings, tags and print note
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [cad/, demo/cad_positions.json, lanes/cad/findings/T-0202.md]
claimed_by: R-20261211-0031-worker-T-0202
---

## Goal

T-0168 drew the reach guide and drive and merged with nine small defects found on review. This task closes the ones that are cad's, so the reach assembly can be built from the drawing: the screws are the right length for holes that were read, no bolt head stands in the bins' way, and the part numbers do not collide.

## Context

- `lanes/cad/findings/T-0168.md`; `sync/runs/R-20261209-0410-synth.md` (the review's defect list)
- `cad/bought/mgn7.py`, `cad/bought/gt2_16t.py`, `cad/parts/beam_root.py`, `cad/parts/pick_head.py` (lines 81, 82, 140), `cad/retriever_envelope.py`
- ADR-0016 Amendment 3; ADR-0026 (bought parts drawn as they are); ADR-0012's ID table as T-0139 left it
- The maker's or seller's drawing of the LDO / HIWIN MGN7H rail and carriage: search first, and if the session cannot read the page, fetch it in a GitHub Actions job (ladder rung 2; T-0159 read the control board's drawing this way)
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] The rail's counterbore (diameter and depth) and the carriage's hole pattern, thread and thread depth are read from a drawing and tagged `[verified: url, date]`, or, if no page can be reached even through CI, stay `[assumed]` with the route tried written down
- [ ] The rail screw length (M2 × 5 today, 0.38 mm margin on an assumed counterbore) and the pick head's carriage screws (M2 × 6 through a 3 mm plate) are checked against what was read and corrected in the drawing if they bottom out or stand proud; `pick_head.py`'s hole pattern is no longer `[assumed]` or says why it still is
- [ ] The pulley's tag in `gt2_16t.py` carries a URL and date or is `[assumed]`; `test_bought.py` rejects a `[verified:` tag with no URL
- [ ] The root block's two M3 plate bolts sit in counterbores so no head stands forward of y 196; a check fails if a head would enter the bins' back plane (y 194) at any lift height
- [ ] A test asserts that envelopes that ride together are compared against each other's drawn parts: the root block against the lift plate, and the lift plate against the cart plate at the lowest pick (if this one fails, record the interference for mech's T-0203; do not redesign the plates here)
- [ ] The root block's print note names an orientation that prints the saddle hook without an unsupported 6 mm overhang, or says supports are needed; the stale comment above `MESH` is corrected
- [ ] One printed-part number each: the mast cap and the root block have numbers that do not collide with the docs lane's shell pieces (P-012 is claimed twice today, P-026 may be); the allocation is written in `lanes/cad/RECORD.md` and proposed to sys for ADR-0012
- [ ] `cad/build.py`, `pytest cad/tests`, the collision sweep, `python3 demo/cad_sync.py` and the page tests (with a browser) pass; every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Where the tip idler sits and how it is held, the three out-of-date points of Amendment 3, the cart plate's shape (mech, T-0203)
- The reach motor's mount (after T-0203 says where the plate's side is free)
- Bill of materials rows (bom, T-0102)

Created by R-20261209-0410-synth (2026-12-09).

## Amendment (R-20261209-0523-synth, 2026-12-09)

- From T-0187's review: `_base_joint` compares the tongue to `SEAM_TONGUE` itself, so changing the constant passes: assert the literal 12 mm. `cad/assembly.py` about lines 487 to 489 rebinds `sa` inside the inner loop, so a base compared with a track rail loses its leaf zones for every later comparison: use local copies. Add the mutation test T-0187 proposed for the base-joint checks.
- Size the Adafruit 5467 seat (17 × 7 mm `[assumed]`) from the maker's drawing and give it a retainer.
- `lanes/cad/RECORD.md:175` still says bases are tied by two bow-tie keys per seam.

## Amendment (R-20261209-1540-synth, 2026-12-09)

- From T-0134 (merged): `cad/assembly.py` gives the bought models of the reach rail and carriage, idlers, pulley, follower bearings and screen `bom_id: None` (14 models in all by T-0138's count); set S-045, S-053, S-052, S-054, S-043 so OP-4 can count them. `tray_eject_spring` placeholder rows still name S-016 though the tray springs are gone: remove them or say when (T-0182).

## Amended by R-20261210-2205-synth (2026-12-10)

- T-0203 (merged; ADR-0016 Amendment 3 C6) adds two printed parts with no ID yet: the reach motor mount and the cart bridge (drawn by T-0248). When you settle the P-012 clash, leave the next two `P-` IDs free for them or assign them here and say so in your finding.
