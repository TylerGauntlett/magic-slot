# Lane report — `bom`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

> **Status note (R-20261205-1624-synth, 2026-12-05).** Merged: T-0136. Three M3 rows (F-003 to F-005), S-011 swapped to a tube sold from stock, the O-001 page matches the register. Register 39 rows; O-001 needed $357.77, O-002 needed $242.17 (F-005 corrected to $4.19 in review). G1 ticked on it.

> **Status note (R-20261205-0802-synth, 2026-12-05).** The lift-axis parts are in the register and listed as O-002 (T-0086): 36 rows; needed lines $340.65 (O-001) and $230.70 (O-002). **This report's staged-buying and approval wording is out of date**: Tyler orders once, at the order point (ADR-0023); T-0120 writes the one order and this report's next refresh rewrites decision 1 and the "waiting" rows. `order-01-bench.md` is behind the register and M3 screws are missing (T-0136).

> **Status note (R-20261205-0156-synth, 2026-12-05).** T-0077 looked up the ADR-0016 parts: every one has a stocked
> source; the registered tube S-011 must be swapped (rated 15.9 mm bend radius, "Not Rated for Vacuum"); rails and
> column come from two 1.5 m bars cut by hand unless a cut-to-length source is found. Nothing was added to the
> register (T-0086 does). Tyler's overrides O-1 and O-2 will add magnets and a screen.

## Summary

The bom lane decides what is bought, from whom, and what it costs. It keeps one parts register
(`lanes/bom/build_bom.py`, which writes `release/bom/bom.csv`) in which every price was read on the seller's page on
a stated date, and it writes the order proposals you approve. So far it has priced the **bench parts**: order
proposal **O-001** is **$320.67** in needed parts, at most **$398.74** with every optional line now that you own
the Pi 4, and is waiting for your approval. **There is no trustworthy total for the finished machine yet**: about
$380 is accounted for, and the track, belts, fasteners and filament are still unpriced (decision 3). The one thing
to look at first is decision 3: the machine will cost several times the original spec's $110–160 guess.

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

**Chosen:** report a floor made of read prices, and a list of what is not yet priced, rather than a guessed total.

Cost of the **finished 3 × 2 machine**, parts only, before shipping and sales tax:

| Block | Amount | How sure |
| --- | --- | --- |
| Parts in O-001 that stay in the machine: one camera, lights, cup, pump and valve, sensor, tubing, switch, spring, control board, 24 V adapter | **$268 to $284** | `[derived]` from `[verified]` rows: $320.67 less the camera not chosen ($45.05 or $32.95) and the splitter not used ($7.15 or $3.25) |
| Lift axis and the three motors (order O-002, not yet written) | about **$110** | `[assumed]`. Read so far: four lift rows, $63.88 `[verified: bom.csv, 2026-12-04]`, and motors 3 × $9.62 = $28.86 `[verified: lanes/elec/RECORD.md decision 1, 2026-12-01]`; the mast changed length since (ADR-0016), so some rows will be replaced |
| Raspberry Pi 4, microSD card, Pi power supply | $0 | You own them (CanaKit 4 GB kit) `[verified: human/orders/order-01-bench.md]`. Bought new they were $103.45 `[verified: bom.csv]` |
| **Accounted for** | **about $380 to $395** | `[derived]`; about $110 of it `[assumed]` |
| Track rail (about 750 mm), top guide rail, beam guide, two belts with pulleys and idlers, cable chain, three tray switches, the 24 V to 5 V regulator for the lights, USB cable, fasteners, window panes, labels | **not priced** | No figure given: none of these has a price read on a page. T-0077 looks up the first five |
| Filament | **not priced** | Under 5.6 kg of PLA, which is what the parts would weigh printed solid `[derived: lanes/cad/RECORD.md decision 3]`; a real figure needs a slicer run |

So the finished machine costs **at least about $380** in parts, and more once the unpriced lines are read. For
scale: the original spec guessed $110–160, from memory, for a one-block proof of concept
(`docs/evidence-audit.md`, claim C-41 there).

**What you are asked to spend now** is less than that and is a separate question: O-001 is $320.67 needed, $5.86
more if you have no desktop-PC mains cord, and $72.21 of optional lines (a comparison pump, valve and cup $26.31,
calipers $19.95, hook-up wire $25.95), so **$398.74 at most** `[derived: 320.67 + 5.86 + 72.21]`, plus about $90
shipping `[assumed]` and tax. About $36 to $52 of the needed lines is bench-only (the second camera and second
splitter).

**Why a floor and not a total:** the project rule is that prices are looked up, not recalled. A total that adds
guesses for a dozen unread lines would look like a number and be none.

**Evidence:** `python3 lanes/bom/build_bom.py` prints the totals; [finding T-0022](findings/T-0022.md);
`human/orders/order-01-bench.md`. **Judgment call?** Yes (see the table below).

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
| Machine cost of at least about $380 | Arithmetic on the register, with O-002's $110 `[assumed]` |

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
| **MVP cost stated as a floor** (this report) | "At least about $380", with the unpriced lines named | A single guessed total or range | One paragraph, once T-0077 and T-0086 have read the prices |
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
