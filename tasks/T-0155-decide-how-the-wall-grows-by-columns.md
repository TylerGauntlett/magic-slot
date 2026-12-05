---
id: T-0155
title: Decide how the wall grows one 1 × 2 column at a time (R10, R12, R15, R16)
lane: sys
phase: F2
status: claimed
priority: 1
model: fable
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0027-wall-grows-by-columns.md, docs/ARCHITECTURE.md, lanes/sys/findings/T-0155.md]
claimed_by: R-20261205-1825-worker
---

## Goal

Tyler changed how the machine grows (override O-5, `docs/REQUIREMENTS.md` change log, 2026-12-05): the smallest
machine is a 2 × 2 starter whose base holds every component; capacity grows by 1 × 2 add-on columns joined at the
right-hand end; joining a column extends the rail by itself, inside the box; the machine detects how many columns
are connected and uses them. Decide, on paper, how the design meets that, so mech, cad, elec, fw, app, bom and demo
can each do their part.

## Context

- `docs/REQUIREMENTS.md` R10, R12, R15, R16 and the change-log line with Tyler's words; `human/REVIEW.md` section 0, O-5
- `docs/ARCHITECTURE.md` section 1 (base module, lift tower, end cap, track travel 649 mm)
- `docs/decisions/ADR-0015-*.md`, `ADR-0016-*.md` (outside size 818 mm, Amendment 2 top rail, rails 808 mm),
  `ADR-0003-*.md` (track drive: toothed belt), `ADR-0002-*.md` (tube and cable run, 1,806 mm for the 3 × 2 wall),
  `ADR-0013-*.md` (camera and Pi placement), `ADR-0025-*.md` (screen on the lift tower)
- Open base-fit question T-0089; `docs/decisions/ADR-0021-*.md` (Tyler's decisions rank first)

## Acceptance criteria

- [ ] ADR-0027 decides how the X drive and every wall-length rail extend when a column is joined, with no belt, rail
      or cable cut or re-routed by hand. A single fixed-length belt cannot do this, so compare at least two ways (for
      example a rack or belt segment per column with a pinion on the cart, or a motor riding the cart), each with its
      cost, accuracy across the joint and the cost to switch; bought parts `[verified: url, date]`
- [ ] It decides how the rail segments align across a joint (what locates them, tolerance at the seam) and what
      happens to the right-hand end cap and the cable/tube run as the wall grows
- [ ] It shows, with a part-by-part volume list, that every component fits in the base under the starter's two
      columns (R15), or says what moves and why; folds in or supersedes T-0089
- [ ] It decides how the machine detects the number of columns (R16), for example an end-of-wall switch found by
      homing, an ID line through the joint, or a measured travel, and what the software does with a new or removed
      column (catalog capacity, pocket map, an emptied column)
- [ ] Capacity per add-on column and of the starter, `[derived from assumed]`, and whether the 2 × 2 starter alone
      keeps the input/output bin and the lift tower
- [ ] ADR-0015 and ADR-0016 marked amended where this changes them; `docs/ARCHITECTURE.md` carries the change
- [ ] Finding proposes one task each for mech, cad (column joint, rail segment, end cap), elec (detection wiring),
      fw (homing and detection), app (capacity shown, new column), bom (rows) and demo (show a column being joined
      and the rail extending)
- [ ] Every number that matters carries an evidence tag; judgment calls listed with the alternative

## Out of scope

- Drawing parts, writing firmware or changing the parts lists: propose them.
- Growing upward (out of scope since O-5).

Created by human-assist R-20261205-1900 from Tyler's override O-5 of 2026-12-05.
