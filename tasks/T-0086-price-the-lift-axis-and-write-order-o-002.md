---
id: T-0086
title: Price the lift axis and motors and write order proposal O-002
lane: bom
phase: F1
status: claimed
priority: 1
depends_on: [T-0077]
needs: none
outputs: [lanes/bom/build_bom.py, release/bom/bom.csv, human/orders/order-02-lift-axis.md, lanes/bom/findings/T-0086.md]
claimed_by: R-20261205-0239-worker
---

## Goal

O-001 covers B-001 and B-002 stage 1 only. B-002 stage 2 (the lift rig) needs the screw, rail, motor, fasteners and gantry parts, five of which have no register row because their pages could not be read from a session. Price them, through a GitHub Actions job where a session is refused (PROTOCOL ladder, rung 2), and write O-002 as a proposal.

## Context

- `lanes/bom/findings/T-0022.md` ("Not read today"; proposed next task 1)
- `lanes/bom/findings/T-0077.md` (ADR-0016's rail, column and screw sizes, once merged)
- `human/orders/order-01-bench.md` (format), `human/bench/B-002-pick-rig.md` stage 2
- `docs/decisions/ADR-0016-bin-module-mechanics.md`
- `lanes/bom/LANE.md`, `lanes/bom/INBOX.md`

## Acceptance criteria

- [ ] S-020, S-023, S-026 and F-001 have register rows with link, price, stock and `date_verified`, or the finding names the stocked substitute chosen and what it changes
- [ ] S-024's stock is re-checked (the page said Unavailable on 2026-12-04)
- [ ] `human/orders/order-02-lift-axis.md` states the total, is marked PROPOSAL, and says what it unblocks; one line for it is proposed for `human/REVIEW.md` section 3 in the finding
- [ ] `python3 lanes/bom/build_bom.py --check` runs in a workflow on changes to the register
- [ ] Nothing is marked approved
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1503-synth from the findings merged on 2026-12-04 (T-0020, T-0022, T-0023, T-0031, T-0033, T-0075).

## Added by R-20261204-1757-synth

- Mark S-001, S-028 and S-029 as owned in `lanes/bom/build_bom.py` (Tyler owns a Pi 4 kit; recorded in `human/REVIEW.md` on 2026-12-04) so the register and O-001 agree.
- Add a CI step that runs `python3 lanes/bom/build_bom.py --check`; nothing runs it today.

## Amended by R-20261204-1903-synth (2026-12-04)

From T-0090: add register rows for S-020, S-023, S-026 and F-001 (B-002 stage 2 names them) and retire S-019; O-001 has no 5 V lead for the bench light strip (B-001 assumes a phone charger and a cut USB cable); S-035 is probably not needed; stage 1 assumes Tyler owns a soldering iron and a multimeter: say so in the order. From T-0103 (conflict 7): the blueprint draws 8 springs S-016 (register: 2), 2 gantry kits S-024 (1) and 7 switches (2), and there are no rows for motors, mast, screw, rails, belts, pulleys, idlers, chain, lights regulator, USB cable or beam. **Any new register row needs an entry or a named exclusion in `demo/components.json`, or the `demo` check goes red**: add it in the same pull request (the one place this task may edit `demo/`).

## Amended by R-20261205-0041-synth (2026-12-05)

**Tyler places one order, at the end** (2026-12-04, `human/orders/order-01-bench.md`): "I will not order until all parts have been fully integration tested and plans finalized", and he does not want an order shown as awaiting approval. So write `human/orders/order-02-lift-axis.md` as a **parts list**, status "PARTS LIST — not ordered; Tyler orders once, at the order point", not as a proposal asking for approval, and propose no "approve" line for `human/REVIEW.md`. The finding instead lists every register line added, dropped or swapped and the new totals, which is what `human/REVIEW.md` section 3 now shows. The criterion "is marked PROPOSAL" is replaced by this. Marking S-001, S-028 and S-029 as owned has moved to T-0119. T-0120 folds O-001 and O-002 into the one order.

## Amended by R-20261205-0156-synth (2026-12-05)

T-0077 is merged (`lanes/bom/findings/T-0077.md`); this task is now ready and **G1 waits on it alone**: G1 ticks
when B-002 stage 2's table cites only register rows. From that finding:
- **Swap S-011 to SMC TU0425** (Motion, $11.47 for 20 m; 10 mm rated bend radius) and demote the Zoro 1PBR3 tube
  (15.9 mm rated radius against ADR-0016's 15 mm loop, and "Not Rated for Vacuum"). Call C-126.
- Write the reserved rows: S-036 and S-037 (2020 V-slot bars 1.5 m, Printed Solid, end-of-life), S-038 (T8×8
  4-start screw 200 mm, ServoCity at RobotShop), S-039 (cable chain 10 × 10, R18), S-040 (17HS19-2004S1; or keep
  B-002's S-026 and leave S-040 free), S-015 at quantity 5. Re-read each price on the day; next free ID is S-041.
- F-001 (tee nuts and screws) has no in-stock US source yet; find one, or the nearest and what it changes.
- Look for a US source that cuts 2020 V-slot to length or sells 800 and 250 mm pieces (removes two hand cuts and an
  end-of-life bar; `docs` has not agreed to cutting aluminium, T-0115).
- A new register row needs an entry or exclusion in `demo/components.json`, or the `demo` check goes red.
- The order file is a parts list; nothing in it is shown as awaiting approval (`meta/PROTOCOL.md` step 5).
