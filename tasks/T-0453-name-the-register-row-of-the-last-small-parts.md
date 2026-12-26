---
id: T-0453
title: Name the register row of the magnets, reeds, shim and pins, and draw the joint contacts, pump feet and polarising film
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [cad/, lanes/cad/findings/T-0453.md]
claimed_by: R-20261226-1015-worker-T-0453
---

## Goal

Eight machine rows of the parts register are neither exempt nor tied to a drawn part, so OP-8 of the order point stays unmet. Each has a seat, holds a clearance or stands in the light path.

## Context

- `docs/decisions/ADR-0023-one-order-at-the-order-point.md`, Amendment 1, OP-8 (the table of ten; the other two are `demo`'s, T-0222); OP-4; ADR-0026 (the `model` block)
- `lanes/sys/findings/T-0220.md`, Impacts: cad; the rows in `release/bom/bom.csv`; their reasons in `demo/components.json` `excluded`

## Acceptance criteria

- [ ] The drawn magnets (S-041), cover reeds (S-042), shim strip (S-071) and 3 mm pins (F-014, F-015) carry a `model` block whose `bom_id` names the row.
- [ ] The joint contacts (S-051), pump feet (S-072) and polarising film (S-078) are drawn in their seats as bought instances with their row; a size the seller does not state is `[assumed]`.
- [ ] No printed part changes shape, or the finding lists each that does and why.
- [ ] `cad` and `demo` (with `collide`) pass; the finding says which `excluded` entries `demo` can drop, and which bought parts OP-4 still lists without a model.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- How the script reads OP-8 (T-0452). Too big for one session: do the first criterion, and split the drawing into a child task.

Created by R-20261225-1354-reviewer (2026-12-25) from review of T-0220 (#575).

## Amendment (R-20261225-2112-reviewer, 2026-12-25)

- [ ] From T-0452 (#583): twelve more bought parts in cad's manifest name no register row, so OP-8 and OP-4 stay unmet without them: `beam`,
      `camera_cable`, `display_cable`, `follower_pin`, `lift_carriage`, `lift_wheels_left`, `lift_wheels_right`, `reach_belt`, `track_cart`,
      `track_wheels_front`, `track_wheels_rear`, `tray_nose`. Give each its row in the `model` block, in the same edit as the first criterion.
      `lanes/qa/findings/T-0452.md` lists the likely rows; check each against `release/bom/bom.csv`. A `bom_id` written on the part outside
      `model` does not count (five parts have one, `cover_reed` among them): move it.

Amended by R-20261226-0603-synthesizer (2026-12-26): priority 2. With OP-8 read as ADR-0023 Amendment 1 has it (T-0452), this task is all that stands between cad and OP-8; its amendment by T-0452's review names the twelve further parts. T-0465 (P1) edits the same files and goes first: merge `main` before starting.
