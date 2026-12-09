# Lane report — `bom`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20261209-0523-synth, 2026-12-09).** Merged: T-0102, T-0119, T-0143. The register is 58 rows with a `use` column; the machine has one total, **$884.27 for 47 rows, 22 decided lines unpriced** (T-0204, T-0205), past the report's about $600 line (decision 3 says so). `build_bom.py --changes <ref>` prints what changed in the parts lists; Tyler's Pi, card and supply are `required: owned`. The screen and its wiring are rows S-043, S-056 to S-059 and F-006 (renumbered at merge). Decisions 1 and 2 still describe staged buying: T-0205 rewrites them. Left: T-0120, T-0204, T-0205.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

> **Status note (T-0102, 2026-12-09). The machine total is $773.76, past this report's re-approval line of about
> $600, with 27 decided lines still unpriced** (decision 3). Each register row now says machine, bench only or owned;
> 13 rows added (S-041, S-044 to S-055); S-026 is one motor, not three; S-023's cut list follows ADR-0027. Decisions 1
> and 2 below still describe staged buying and approvals: stale since ADR-0023 (one order, at the order point; T-0120).

> **Status note (R-20261205-1624-synth, 2026-12-05).** Merged: T-0136. Three M3 rows (F-003 to F-005), S-011 swapped to a tube sold from stock, the O-001 page matches the register. Register 39 rows; O-001 needed $357.77, O-002 needed $242.17 (F-005 corrected to $4.19 in review). G1 ticked on it.

> **Status note (R-20261205-0802-synth, 2026-12-05).** The lift-axis parts are in the register and listed as O-002 (T-0086): 36 rows; needed lines $340.65 (O-001) and $230.70 (O-002). **This report's staged-buying and approval wording is out of date**: Tyler orders once, at the order point (ADR-0023); T-0120 writes the one order and this report's next refresh rewrites decision 1 and the "waiting" rows. `order-01-bench.md` is behind the register and M3 screws are missing (T-0136).

> **Status note (R-20261205-0156-synth, 2026-12-05).** T-0077 looked up the ADR-0016 parts: every one has a stocked
> source; the registered tube S-011 must be swapped (rated 15.9 mm bend radius, "Not Rated for Vacuum"); rails and
> column come from two 1.5 m bars cut by hand unless a cut-to-length source is found. Nothing was added to the
> register (T-0086 does). Tyler's overrides O-1 and O-2 will add magnets and a screen.

## Summary

The bom lane decides what is bought, from whom, and what it costs. It keeps one parts register
(`lanes/bom/build_bom.py`, which writes `release/bom/bom.csv`) in which every price was read on the seller's page on
a stated date, and each row says whether it is for the machine, a bench test only, or already yours. **The finished
machine's parts total is $773.76** from read prices, with 27 decided lines still unpriced and named (decision 3):
past this report's re-approval line of about $600. The one thing to look at first is decision 3: the machine will
cost several times the original spec's $110–160 guess.

## Headline decisions

### 1. Sourcing policy and preferred vendors

**Chosen:** buy from US sellers, in stages, and never write down a price nobody read.

| Rule | What it means in practice | Source |
| --- | --- | --- |
| Ship to the US, 120 V, Type A plug | UK-supplier parts first chosen by other lanes were re-sourced in the US: tube, fitting, switch, 16 mm cup, spring | C-02; [finding T-0022](findings/T-0022.md) |
| A price is in the register only if it was read on the seller's page | Each row carries its link and the date read. A part whose page could not be read has **no row**; it is listed as unpriced instead of estimated | [finding T-0022](findings/T-0022.md), `build_bom.py` |
| Every line names a substitute where one was found | 23 of 30 rows have a second seller or equivalent part | `release/bom/bom.csv`, column `substitute` |
| Prefer a US warehouse with stock shown | For example the control board: $35.95 from Houston, against $52.99 posted from China | row S-017 |
| Buy only what the next bench test needs | O-001 covers the two first bench tests; the lift axis waits for O-002 | C-41 |
| Do not buy what you already own | The Pi 4, its card and supply were struck when you said you own a CanaKit kit | `human/orders/order-01-bench.md`, "Tyler's notes" |
| Orders are proposals | Nothing is ordered by an agent. You approve an order in `human/REVIEW.md` and place it yourself | `CLAUDE.md` |

**Where the parts come from today** (needed lines of O-001; all prices `[verified: row url in release/bom/bom.csv, 2026-12-04]`):

| Seller | What | Needed total |
| --- | --- | --- |
| SparkFun | Both cameras | $78.00 |
| Zoro | Suction cups, tube, fittings, splitters | $58.31 |
| Opulo | Vacuum pump and valve set (about 2 weeks' lead time) | $40.00 |
| Mouser | 24 V adapter, contact switches | $37.94 |
| ZYLtech | Control board | $35.95 |
| Adafruit | Vacuum sensor, soft tube | $34.95 |
| Lee Spring | Head spring | $18.42 |
| superlightingled (China) | Light strip and its connectors | $15.56 |
| Parts Express | Power-jack adapters | $1.54 |
| **Nine sellers** | | **$320.67** `[derived: build_bom.py prints it]` |

**The honest weak point:** nine carts for $320 of parts. No single seller or kit covers the list today, and
shipping is an allowance of about $90 `[assumed]` ($10 a paid parcel), because only three sellers show a rate
outside the cart. One line ships from China (the light strip, 7–12 days) because no US strip with the colour
quality the camera needs and a short cut length was found. A consolidation pass is proposed before the larger
machine order, not before the bench order.

**Why:** a first-time builder should be able to click a link and get the part described; a recalled price or a
dead listing costs a week. Staging keeps money unspent on parts a bench test may still change.

**Evidence:** [finding T-0022](findings/T-0022.md); `release/bom/bom.csv`; `human/orders/order-01-bench.md`.
**Judgment call?** Yes: US sourcing (C-02), staging (C-41), and accepting many small parcels for now.

### 2. Part ID scheme

**Chosen:** every part has one ID that is the same in every document, the register and the 3D demo.

| Prefix | Means | Allocated by | Example |
| --- | --- | --- | --- |
| `S-nnn` | Sourced: anything bought | `bom` | S-007, the pump and valve set |
| `P-nnn` | Printed part (a letter marks a variant, P-004a) | `cad` | P-003, the pick head |
| `F-nnn` | Fasteners | `bom` | F-001, T-nuts and screws for the rail |
| `B-nnn` | A bench request, never a part | the task that writes the request | B-002, the pick rig |

IDs are never reused or renumbered. Things you already own that are not part of the machine (a ruler, test cards)
get no ID. S-001 to S-035 are allocated; the next free one is **S-036**. The demo draws bought parts from the
assembly manifest under these same IDs (ADR-0017).

**Why:** before this, the two bench requests used four overlapping schemes and `B-` meant both a bench request and
a bought part.

**Evidence:** [ADR-0012](../../docs/decisions/ADR-0012-f1-reconciliation.md) section 7;
[finding T-0050](../sys/findings/T-0050.md). **Judgment call?** No.

**Known slip:** ADR-0012's table has S-015 as the spring and S-016 as the switch; the bench request and the
register have them the other way round (S-015 switch, S-016 spring). The register follows the bench request because
that is what you read at the bench; T-0066 corrects the ADR.

### 3. Expected total cost of the MVP

**Chosen:** one machine total, computed by the register from read prices and bought quantities, with every decided
part that has no read price named beside it rather than estimated (T-0102).

**The machine total is $773.76** in parts, before shipping and sales tax `[derived: python3 lanes/bom/build_bom.py,
2026-12-09, from rows verified on 2026-12-04 to 2026-12-09]`. **That is past this report's own re-approval line of
about $600**, before the 27 unpriced lines below are added.

| Block | Amount | Tag |
| --- | --- | --- |
| Rows of O-001 whose `use` is machine: one camera, lights, cups, pump and valve, tubing and fittings, switches, springs, control board, 24 V adapter, mains cord, jacks, hook-up wire | $307.43 | `[derived from verified rows]` |
| Rows of O-002 whose `use` is machine: lift screw, nut, coupler, two 1.5 m bars, two gantry kits, the lift motor, cable chain, fasteners | $215.99 | same |
| Rows added by T-0102, in no order yet: magnets, pinion, reach rail, beam flat, track and reach motors, plug-in vacuum sensor and its cable, joint contacts, reach pulley and idler bearings, roller bearings, six pigtails | $250.34 | same; 10 of 13 read through CI on 2026-12-09 |
| **Machine total** | **$773.76** (41 rows) | `[derived]` |
| Bench only, not in the total: the second camera, the MPRLS sensor ADR-0019 replaced, three comparison parts, the fallback screw, the barbed tees, calipers | $148.40 | `[derived]` |
| Owned, not in the total: Pi 4, card, supply | $103.45 if bought `[derived]` | Tyler owns a 4 GB Pi 4 |
| **Not priced (27 lines, named by the script)**: the screen and its cable, regulator, USB cable and screws (T-0143); reed sensors (T-0178); lever connectors, fuse holder and fuses, motor cables, a 5-pin pigtail, jumpers, 18 and 24 AWG wire, labels; the reach belt, pins, M2 screws and set screws, shim; feet, standoffs, grommet, glue, a tap; filament | — | the screen alone was $53.95 when ADR-0025 read it; PLA is $16.99 to $22.99 a kg `[verified: https://us.store.bambulab.com/pages/bambu-filament, 2026-12-09]` and the mass needs a slicer |

**Why a total with named gaps:** the project rule is that prices are looked up, not recalled. The total now covers
every part with a read price and says exactly which parts it does not cover; nothing in it is a guess.

**What it means:** the first build costs at least about $775 in parts; the screen, the wiring sundries and filament
will plausibly take it past $900 `[assumed]`. For scale: the original spec guessed $110–160 from memory
(`docs/evidence-audit.md`, C-41). The re-approval line is Tyler's to move; nothing waits on it.

**Evidence:** `python3 lanes/bom/build_bom.py` prints the total and the unpriced lines; [finding T-0102](findings/T-0102.md);
`.github/workflows/bom-prices.yml` reads the pages. **Judgment call?** Yes (see the table below).

## Free to change without re-approval

- Which seller supplies a line, and swapping a part for the substitute named in its row, when the function and
  the fit are unchanged.
- Prices and stock notes as they move; re-reading a page and changing the date.
- Adding rows and allocating new `S-` and `F-` IDs; the register's columns and the script that builds it.
- Moving lines between sellers to cut the number of parcels.
- The shipping allowance.
- What is marked optional or "only if you do not own one", as long as the needed total does not rise.

## Would need re-approval

- Shipping to another country or mains standard (re-sources most of the list).
- Putting a price in the register that was not read on a seller's page.
- Changing the ID scheme, or renumbering an ID already used in a bench request or the demo.
- Any order, and any line added to an order after you approved it. Orders are always yours.
- A needed line that cannot be bought by a hobbyist with a card (trade-only, quotation-only, minimum quantities).
- The accounted-for machine cost passing about **$600** in parts `[assumed threshold]`: one and a half times
  today's floor, as room for the unpriced lines.

## Supporting ADRs and findings

- [Finding T-0022](findings/T-0022.md): the register, O-001, US re-sourcing, what could not be read
- [ADR-0012](../../docs/decisions/ADR-0012-f1-reconciliation.md) section 7: the ID scheme; [finding T-0050](../sys/findings/T-0050.md)
- [ADR-0002](../../docs/decisions/ADR-0002-pick-head.md), [ADR-0003](../../docs/decisions/ADR-0003-axes.md),
  [ADR-0005](../../docs/decisions/ADR-0005-controller-and-power.md), [ADR-0006](../../docs/decisions/ADR-0006-camera.md):
  the parts other lanes chose, which this lane prices
- [ADR-0016](../../docs/decisions/ADR-0016-bin-module-mechanics.md), "Not verified": the rail, column, screw and
  chain that T-0077 looks up
- `human/orders/order-01-bench.md` (O-001, with your notes of 2026-12-04); `release/bom/bom.csv`
- `docs/risks.md` RK-26 (supply); `docs/evidence-audit.md` (the spec's cost guess)

## What is proven, and how

| Claim | How it was shown |
| --- | --- |
| The 30 register rows each have a price, link and stock note read on 2026-12-04 | Read on the seller's page through fetch agents, which relay page text through a summarising model; a price was kept only when the agent reported reading it in the page (finding T-0022) |
| The totals: $320.67 needed, $72.21 optional, $63.88 lift rows | `python3 lanes/bom/build_bom.py --check`, run for this report on 2026-12-04: the CSV matches its source and the totals print as stated |
| The CSV always matches its source | **Not enforced.** The check exists but no workflow runs it (T-0086 adds it) |
| Zoro has the five lines in stock | **Not shown.** Its pages show no stock; the order tells you to check in the cart |
| The fitting S-012 holds vacuum; the jack S-033 has a 2.5 mm pin | `[assumed]` from the listings; substitutes with stated ratings are in the rows |
| Shipping of about $90 | `[assumed]`; three sellers' rates were read, the rest appear only in the cart |
| The parts work together | **Not shown here.** That is bench requests B-001 and B-002 |
| Machine total $773.76 | `build_bom.py` sums the rows whose `use` is machine; 11 rows were read through CI on 2026-12-09, the others carry their earlier read dates; 27 lines unpriced and named |

## Judgment calls

| Call | Chose | Alternative | Cost to switch |
| --- | --- | --- | --- |
| Where parts ship (C-02) | US, 120 V, Type A | UK or EU | Re-source most links and the two power parts |
| What the first order covers (C-41) | The two first bench tests, plus the board and adapter that run the pump | Also the lift axis and motors now, roughly $110 more | None: it becomes O-002 |
| Things you may own (C-49) | Listed as "only if you do not own one"; the Pi, card and supply are now struck | Assume owned and leave out | Strike or restore lines |
| Comparison pump, valve and cup (C-03), calipers (C-08), wire | Optional lines, $72.21 together | Leave out | Strike the lines |
| Head spring (C-55) | Lee Spring, US, $9.21 each, slightly different size | The UK spring first chosen, by export quotation | Two springs and a reprint of the spring seat |
| Light strip (C-56) | 5 m roll that cuts every 25 mm, from China, 7–12 days | A US strip with no stated colour quality | $13 and a repeat of part of B-001 |
| Many small parcels | Accept nine sellers for the bench order | Hold the order until lines are consolidated at one or two distributors | A later pass; delays the pump's two-week lead time if done first |
| **One machine total with named gaps** (T-0102) | $773.76 from read prices, 27 unpriced lines named | Estimate the unpriced lines | One list in `build_bom.py` |
| **Whole packs count** (T-0102) | A pack bought for the machine counts in full (ten F623ZZ for six used, 50 magnets for 38) | Count only the parts used | A column; the total would drop by tens of dollars |
| **Re-approval threshold of about $600** (this report) | One and a half times today's floor | A lower or higher figure, or none | One number |
| **Register not edited here** (this report) | The three struck Pi lines still read "if-not-owned" in the register; this report and the order carry your note | Mark them owned now | A few lines; T-0086 edits the register next |

## Waiting on the physical world

| What | Needs | What it settles | Meanwhile |
| --- | --- | --- | --- |
| **O-001** | Your approval in `human/REVIEW.md` section 3, then delivery (pump set about 2 weeks) | Lets B-001 and B-002 stage 1 run | Every lane designs on `[assumed]` values |
| Zoro stock, SparkFun backorder flags | You, in the cart | Whether five lines need their substitute | Substitutes are named in the rows |
| Which camera and which splitter stay in the machine | B-001; B-002 step 1 (measure the pump's ports) | $268 or $284 of decision 3 | Both are bought |
| Contents of the Freenove kit you own | A look in the box, or its parts list | Whether the optional wire set and a 5 V bench source are already covered | `[assumed]` yes; T-0090 and T-0052 confirm |
| **O-002** (lift axis and motors) | T-0077 then T-0086 to price it; then your approval | Lets B-002 stage 2 run | About $110 `[assumed]` |
| Filament quantity | A slicer run (proposed in `cad`) | The last large unpriced line | Under 5.6 kg `[derived]` |

This lane needs no bench test of its own.
