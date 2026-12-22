---
id: T-0218
title: Clear the demo's stale conflict text and point the track motor's wire and model at the motor the register buys
lane: demo
phase: F1
status: todo
priority: 3
model: opus
depends_on: []
needs: none
outputs: [demo/components.json, demo/blueprint.json, demo/tests/, lanes/demo/RECORD.md, lanes/demo/findings/T-0218.md]
claimed_by:
---

## Goal

Review of T-0134 (#236) found words on the page that its own changes made false. Correct them so the page's Conflicts list says only what is true.

## Context

- `sync/runs/R-20261209-1540-synth.md` (review of #236)
- `lanes/demo/findings/T-0134.md`, `release/bom/bom.csv`

## Acceptance criteria

- [ ] `demo/components.json` `known_conflicts[3]` no longer names the deleted `tray-spring-28-1` or says "8 springs… 7 switches (2 in S-015)… motors, rails… no BOM row"
- [ ] `w-track-motor` is `bom_id` S-047 and cites S-047's page; `track-motor`'s size tag and model are the 39 mm 17HS15-1504S1 with `[verified: <url>, <date>]`, or the known conflict stays and says exactly what differs
- [ ] The notes on `y-home-switch` and `tray-switch-*` no longer say "No BOM row"
- [ ] The click card shows each shaft's stated direction of rotation, or the finding says why not
- [ ] A page test fails if a `known_conflicts` entry names a component that does not exist
- [ ] `demo/build.py --check` and the page tests with a browser pass
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Seating the track motor on the cart (cad, T-0190)
- Anything another lane owns: propose it in the finding.

Created by R-20261209-1540-synth from the review of T-0134 (#236).

## Amendment (R-20261209-1642-synth, 2026-12-09)

- **From T-0135's review (#239):** `demo/blueprint.json` `not_machine_parts` (line 73) still names `retriever_envelope`, which cad's manifest contradicts since T-0112. T-0135 was asked to settle it and could not (the file was outside its outputs). Remove the entry, or keep it and say in the finding why; a page test should hold whichever you choose.

## Amendment (R-20261209-2207-synth, 2026-12-09)

- **From T-0182 (#242, merged):** the demo's Z home switch still hangs on `envelope:lift plate`; point it at `envelope:z home switch` (the new cradle; rotation about y by 90°, lever up). `demo/template.html` line 660 still labels an op `tray_release`; nothing records it now, drop the label → `lanes/cad/findings/T-0182.md`.
- **From T-0177 (#250):** the tray switches are `tray-switch-10` to `-12` now; check no stale text names 28 to 30.

## Amended by R-20261210-1827-synth (2026-12-10)

- T-0183 (merged) added four parts with no label in `demo/blueprint.json`: `bin_base_pi`, `bin_base_board`, `bin_board_tray`, `bin_shell_cam`. Label them. `demo/build.py --check` reports one misfit, `cart-plate` (Y by 0.95 mm): say in the finding whose it is.

## Amended by R-20261210-2348-synth (2026-12-11)

- From T-0204 (merged): five drawn wires in `demo/components.json` still name S-035 (22 AWG, now bench only). Point them at S-066, S-067 (18 AWG red and black) and S-068 (24 AWG) by what each wire is in ICD-02 section 8; ten new rows were added to the page's exclusions and need no shape.
- From T-0206 (merged): the guide's render list changed: A-1.1 and A-1.2 are new content, A-1.4 is gone, A-6.1's reason changed.

## Amended by R-20261214-1535-reviewer (2026-12-14)

- From T-0254 (merged, #359; the part of its criterion 2 it could not reach): place the Z home switch from cad's cradle, `beam_root.z_home_switch()` (case b + 7.6 to 14.1, hinge at the rear, y 193.8; A at y 179.85), and draw its lever **pressed in every frame**, since it rides the ceiling at travel height (T-0228). This needs a `moved_by` that is always on, or none with the pressed angle. Also correct the tray switches' notes: the lever stands free at rest and never rests on the plug → `lanes/cad/findings/T-0254.md`, Impacts: demo.
- [ ] The page's Z home switch sits where `beam_root.z_home_switch()` puts it, lever pressed in every frame; the tray switches' notes say the lever is free at rest
