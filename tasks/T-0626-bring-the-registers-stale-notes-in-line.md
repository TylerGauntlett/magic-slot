---
id: T-0626
title: Bring three stale notes of the parts register in line with the design (the 18 AWG rolls' spare, the cable ties' slots, the magnets' named fallback)
lane: bom
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0602]
needs: none
outputs: [release/bom/bom.csv, human/orders/order-03-one-order.md, lanes/bom/RECORD.md, lanes/bom/findings/T-0626.md]
claimed_by:
---

## Goal

The register (`release/bom/bom.csv`) is what Tyler orders from, and its notes say why each quantity is enough. Three notes no longer say what the design says. After this task each does, so that the one order
is read against true reasons. No quantity, price, seller or part changes unless the corrected sum shows a quantity is short; then the finding says so and the row changes with it.

## Context

- `lanes/bom/INBOX.md`, the lines "from T-0602", "from T-0514" (proposed) and the line on S-076; read only those
- S-066 and S-067 (18 AWG silicone wire, red and black, 3 m each): their notes say "about 3 m" of runs. Since T-0602 `lanes/elec/scripts/cable_runs.py` adds up every 18 AWG piece and holds each colour to
  one roll; take the sum from the script's output or ICD-02 section 8, and say what is left over (`lanes/elec/findings/T-0602.md`)
- S-076 (cable ties): its note names the tee's old 3 x 12 mm deck slots (T-0183); `grep -n "3 x 12" release/bom/bom.csv`, and the tee's present hold in `lanes/cad/findings/T-0563.md` (grep for "slot")
- S-041 (the cover magnets, Apex): T-0514 kept them at Apex and proposed West3D's 6 x 3 mm N52 disc as the named fallback in the row's note (`lanes/bom/findings/T-0514.md`, "Proposed next tasks")
- `python3 lanes/bom/build_bom.py` writes the order page anew; `bom` (CI) holds page and register together. `elec cables` fails if a register row ICD-02 names is dropped: drop none
- A fallback's price or stock is `[verified: <url>, <date>]` by lookup or left out; do not recall one. If the seller's page cannot be reached from the session, name the fallback without a price and say so

## Acceptance criteria

- [ ] S-066's and S-067's notes give the 18 AWG sum as `cable_runs.py` computes it (by reference or with `[derived: …]`), and what the roll leaves as spare; the finding shows the script's line.
- [ ] S-076's note names where the ties at the tee go as the tee is drawn today, and its count of ties still adds up (the finding shows the sum; the quantity changes only if the pack no longer covers it).
- [ ] S-041's note names the fallback, or the finding says in one sentence why it should not.
- [ ] The order page is rebuilt, `python3 lanes/bom/build_bom.py --changes <base>` shows no added, dropped or swapped line and no changed total (or the finding names the one that changed and why), and
      `lanes/bom/RECORD.md` agrees with the page.
- [ ] `bom`, `elec cables` and what else starts are green. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Re-reading prices (OP-8's dates hold until 2027-01-25; the whole list is read once more before the order). Any guide, bench page or printed piece: this task is not in the chain before the guide pin (T-0571).

Created by R-20270102-1346-synthesizer (2027-01-02) from the review note of T-0602 (#903) and bom's inbox.
