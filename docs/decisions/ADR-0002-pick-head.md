# ADR-0002: Pick head and vacuum concept

Status: Proposed
Lanes affected: mech, elec, fw, cad, bom, vision, app, qa
Reconciled by ADR-0012 (2026-12-01): sensor wiring, X travel naming, who sequences a pick. Edits are marked "ADR-0012".
Tier: this ADR is the evidence behind headline decision 1 of `lanes/mech/RECORD.md` ("How a card is picked and
released"). The headline itself needs Tyler's approval through the record; part choices, fittings and tuning
values below are incremental.

Note 2026-12-23 (T-0173): [ADR-0027](ADR-0027-wall-grows-by-columns.md) (2026-12-05) supersedes the **1,806 mm** tube and cable total as the
length to cut for: a starter is cut for four columns from the first day, so the figure is 216 mm more, **2,022 mm**
`[derived: ADR-0027 section 4]`, and the one-piece 2.0 m below is 22 mm short of it. 1,806 mm stays the sum for three columns. The
cup, pump, valve and double-pick decisions are unchanged.

Note 2026-12-25 (T-0240): with both cable loops drawn (T-0406, T-0445), the one moving piece of tube, tee to cup, is **1,950 mm to cut at 2, 3 and 4
columns alike** `[derived from assumed: lanes/elec/scripts/cable_runs.py]`: the chains are as long at every width, so no 216 mm is added a column. **2.0 m
in one piece is enough**, and replaces the 2,022 mm above. ICD-02 section 4 has the figure.

Note 2026-12-31 (T-0587): counted on round the pick head to the stop in its fitting, that piece is 2,050 mm to cut: **cut 2.1 m**, not 2.0. "2.0 m" below
is the sizing of that time; 5 % more tube changes nothing decided here.

**Amendment 1 (T-0534, 2026-12-29) at the end replaces the pump and the valve (P1): Opulo's set is no longer sold.** The cup, the circuit and
the double-pick decisions stand. "P1" and "LumenPnP pump" below are the history of the choice.

All lookups in this ADR were made on 2026-12-01. Prices are list prices before tax and shipping.

## Context

The baseline (ADR-0001) lifts the top card of a stack with one suction cup. That only works if the head lifts
**exactly one** unsleeved card every time: an undetected double pick silently corrupts the catalog, which is the
top risk in `docs/ARCHITECTURE.md`. This ADR picks the cup, pump, valve and the defence against double picks, so
that bench test B-002 can prove or kill the concept before the wall is designed around it.

Forces:

- A card is light: 1.814 g, 0.305 mm thick [verified: https://mtg.wiki/page/Card, 2026-12-01]. Its weight is
  0.0178 N. Holding force is not the problem; separation is.
- The machine has a 24 V supply and a printer control board with switched outputs [assumed, from `docs/ARCHITECTURE.md`; `elec` confirms in T-0014].
- The builder is a novice (R11): fewer rails, fewer solder joints and pre-made harnesses are worth money.
- No published hobby card machine gives a part number or a measured double-pick rate (see "Documented examples").
  Every reliability number has to come from B-002.

## Documented examples

| Example | What it shows | Evidence |
| --- | --- | --- |
| US 10,562,723, vacuum robotic card sorter | Soft rubber/silicone cup on a vacuum end effector switched by a solenoid. Double picks are handled **passively**: posts beside the tip curve the picked card so only one is retrieved, "does not require additional sensors". Names stuck cards breaking the sort order as the failure mode. No cup size, no rates. | [verified: https://patents.justia.com/patent/10562723, 2026-12-01] |
| Hobby TCG sorter on a Lynxmotion arm | Lowers "while pumping until a vacuum is detected in the pipe" (vacuum sensor as the contact and grip signal). Stuck second cards were hard to detect; the author shakes the card and reports 5–6 s before some detach. | [verified: https://community.robotshop.com/forum/t/my-own-project-tcg-sorter, 2026-12-01] |
| LumenPnP pick-and-place machine | A working open-hardware machine with the same pneumatic chain we need: pump → 3-way solenoid valve → Y splitter → vacuum sensor and nozzle, 6 mm tube near the pump and 4 mm tube up the moving umbilical; pick confirmed by a threshold on the sensor reading. | [verified: https://docs.opulo.io/byop/wiring-and-pneumatics/connecting-pneumatics/, 2026-12-01], [verified: https://docs.opulo.io/openpnp/calibration/10-vacuum-sensor, 2026-12-01] |
| Georgia Tech card sorter (2013) | Wanted a suction cup, could not source a vacuum device, used a fan instead and never reached sorting. A caution, not a design. | [verified: https://chunk.cc.gatech.edu/AY2013/cs3651_summer/projects/card-sorter/index.html, 2026-12-01] |
| US 2,215,458, sheet separating (1940) | The classic sheet-feeder principle: the sucker bends a corner of the top sheet upward so stuck sheets peel apart (there with an added air blast). Same idea as the patent posts above. | [verified: https://patents.google.com/patent/US2215458, 2026-12-01] |

## Options

### Cup

Holding force = cup area × vacuum. Computed for a card weighing 0.0178 N [verified mass, see Context]:

| Cup | Area | Force at −20 kPa | Force at −55 kPa | Safety factor at −20 kPa |
| --- | --- | --- | --- | --- |
| 13 mm pad | 133 mm² | 2.7 N | 7.3 N | about 150× |
| 16 mm pad | 201 mm² | 4.0 N | 11.1 N | about 225× |

Areas use the nominal pad diameter; the real sealing diameter is smaller, so treat these as upper bounds [assumed].
Either cup holds a card with two orders of magnitude to spare, so cup size is chosen for seal and peel behaviour.

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **C1. Schmalz 10.01.06.00086** — 13 mm pad, 1.5 folds, silicone 55 Shore A, M5, 4 mm stroke, 2 g, max −0.6 bar | All the figures we need are published; 1.5-fold bellows tolerates curl and height error and lifts the card as it collapses (which is what drives the peel posts); small pad leaves room for posts inside the 63 mm card width | US distributor listing; stock not shown on the page | $15.19 each [verified: https://www.zoro.com/schmalz-bellow-suction-cup-15-10010600086/i/G911938482, 2026-12-01] |
| C2. SMC ZPT16BS-B5 — 16 mm bellows pad, silicone, M5 female | In stock at RS; larger pad seals more easily on a curled card | Stroke, fold count and hardness not on the page; larger grip area gives no benefit for a 1.8 g card | £15.34 each [verified: https://uk.rs-online.com/web/p/pneumatic-suction-cups/7681662?gb=s, 2026-12-01] |
| C3. Flat (non-bellows) cup | Cheapest | No compliance: needs accurate Z at every pocket and has no lift stroke for peeling. Rejected without a part lookup. | — |

### Pump and valve

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **P1. Opulo LumenPnP Vacuum Pump and Valve Set** (SKU-0004-00): 24 V pump and 24 V 3-way solenoid valve, both with pre-attached harness | Runs directly from the 24 V rail and two switched board outputs: no extra rail, no soldering; proven together in a shipping open-hardware machine with public plumbing docs | Vacuum level, flow, current, noise and port sizes are **not published** on the pages read; 2-week lead time; single source | $40.00 the set [verified: https://www.opulo.io/products/vacuum-pump-and-valve-set, 2026-12-01] |
| P2. Hobby 5–6 V pair: Adafruit 4699 pump (ZR370-02PM; 4.5 V, about 500 mA, 2.5 L/min, stall −55 kPa) + DFRobot DFR0866 3-way valve (6 V, 100 mA) | Cheapest; published figures; −55 kPa and 2.5 L/min are already far more than a card needs | Needs a separate 5–6 V rail that can take a brushed-motor load (must not be the Pi's); pump "isn't rated for continuous use", about 50 % duty recommended; valve is rated to 40 kPa pressure with vacuum use not stated; bare leads | $7.95 + $4.00 = $11.95 [verified: https://www.adafruit.com/product/4699, 2026-12-01], [verified: https://www.dfrobot.com/product-2373.html, 2026-12-01] |
| P3. SparkFun ROB-10398 12 V vacuum pump (12 W, 9–15 L/min, 65 dB, 1/4" barbs) + a 12 V valve | Strongest pump | Oversized by an order of magnitude, loud, needs a 12 V rail and large tubing; no verified 12 V valve found (the one candidate page was a 404) | $25.50 pump only [verified: https://sparkfun.com/products/10398, 2026-12-01] |

### Double-pick defence

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **D1. Passive peel posts on the head**: two printed posts flanking the cup; as the bellows collapses the card bows around them and a stuck second card springs off | The only method with a documented card-machine precedent (US 10,562,723); no sensor, no moving part; printed | Geometry must be tuned on the bench; bows every card slightly on every move (wear and curl must be checked) | printed |
| **D2. Separator lip at the pocket mouth** (already in the architecture) | Free; acts on the card edge independently of D1 | Unproven; pocket geometry belongs to `cad`; too much lip strips the card off the cup | printed |
| **D3. Detect by stack height**: the plunger's contact switch gives the Z at which the cup touched the stack. A double removes 0.61 mm instead of 0.305 mm, so the next touch on that pocket reads one card low. | Uses a switch the head needs anyway; turns a silent error into a known one | Detected one visit late, so the app must be able to mark a pocket "suspect" and re-verify it; needs touch repeatability well under 0.3 mm, which only B-002 can show | none |
| D4. Shake or jog the card after pick | Documented (hobby arm sorter) | Slow (5–6 s reported) and unreliable by the author's own account | none |
| D5. Air blast at the card edge | Standard in industrial sheet feeders | Second pump or valve, nozzle at every pocket; too much for the MVP | high |
| D6. Vacuum sensor in the line | Confirms a card is on the cup and detects a drop in transit | Cannot tell one card from two (both seal the cup) | $29.95 Adafruit 3965 MPRLS, 0–25 psi absolute, I2C 0x18 [verified: https://www.adafruit.com/products/3965, 2026-12-01] |

## Decision

Pick with **one 13 mm, 1.5-fold silicone bellows cup (C1)** on a spring plunger with a contact switch, evacuated
by the **24 V LumenPnP pump through its 24 V 3-way valve (P1)**, which vents the cup to release. Pump, valve and
vacuum sensor sit **stationary in the plinth**; a single 4 mm OD tube runs to the cup through the same moving
umbilical as the head's cable. Defend against double picks in three layers: **peel posts on the head (D1)**, the
**pocket-mouth lip (D2)**, and **stack-height detection (D3)** so that any double that still gets through is
caught rather than silent. A **vacuum sensor (D6)** confirms grip and release; it is fitted for B-002 and kept in
the MVP only if B-002 shows it catches failures the contact switch does not.

P2 (the 5–6 V hobby pair, $11.95) is carried into B-002 as a comparison arm, because it is the cheaper path and
P1's vacuum level is unpublished: if P2 performs as well, `elec` and `bom` decide whether a second rail is worth
the $28 saving. C2 is the named substitute cup.

Why the pump stays in the plinth: the line is short enough that it does not matter pneumatically (below), and one
tube in the umbilical replaces six conductors (pump, valve, I2C sensor) that would otherwise flex with every move.

### Tube and cable run for the 3 × 2 wall

Sized from the architecture's block dimensions (216 mm wide, 90 mm tall, 200 mm reach), all [assumed] until
ICD-01 fixes them. Each moving segment is sized for the worst case of an end-anchored loop: full travel plus a
half-turn at 40 mm bend radius (126 mm) [assumed].

| Segment | Basis | Length |
| --- | --- | --- |
| Inside plinth: valve to umbilical anchor | allowance [assumed] | 300 mm |
| Track (X) | 3 blocks × 216 mm = 648 mm, the whole wall width, + 126 mm. An upper bound for sizing: the pocket-to-pocket span is 576 mm (ADR-0003, ADR-0012) | 774 mm |
| Lift (Z) | 2 levels × 90 mm = 180 mm travel + 126 mm | 306 mm |
| Reach (Y) | 200 mm travel + 126 mm | 326 mm |
| Head: plunger stroke and fitting | allowance [assumed] | 100 mm |
| **Total, 3 × 2 wall** *[2026-12-05, ADR-0027: cut for four columns, 2,022 mm]* | | **1,806 mm** |
| Total with a third level (3 × 3) | + 90 mm | 1,896 mm |

- *[2026-12-05, ADR-0027: superseded as a length for every wall; four columns need 2,022 mm. One piece still stands.]*
  **Specify 2.0 m of tube, valve to cup, in one piece** (covers the 3 × 3 expansion; no joints in the moving run).
  Tube: 4 mm OD × 2.5 mm ID polyurethane, the size the LumenPnP runs up its umbilical.
- Line volume at 2.0 m: 9.8 mL. Even the small P2 pump (2.5 L/min free flow) moves that in about 0.24 s, against
  a 12 s planning figure per card move [assumed, architecture], so line length costs nothing that matters. Real
  pull-down and vent times are measured in B-002.
- **Head cable: 2.0 m**, same route, two conductors for the contact switch. The camera cable shares the X and Z
  segments (`vision`, `elec`).
- B-002 runs with the full 2.0 m line coiled on the bench, so its timings are those of the finished wall.

## Consequences

- `cad` gets a head to draw: M5 cup mount on a sprung plunger, two peel posts, switch, tube and cable exit; and a
  pocket mouth with a replaceable lip so B-002 can try variants.
- `elec` needs two switched 24 V outputs (pump, valve) and an I2C route for the sensor to the **Pi's** I2C pins,
  not the control board: Klipper cannot read it (finding T-0015, ADR-0012); pump and valve currents
  are unpublished and must be measured in B-002 before the supply is sized.
- `fw` / `app` pick sequence: pump on → plunge until the switch trips → record Z → wait for vacuum → lift → check vacuum.
  Place sequence: lower → switch valve to vent → wait → lift → check vacuum is gone. Each step is a short firmware
  command; the service on the Pi runs the sequence and makes the checks, because a Klipper macro cannot act on what
  it has just measured (finding T-0015, ADR-0012).
- `app` must model a pocket as "suspect" when a touch height disagrees with the catalog (D3), and re-verify it.
  ICD-05 section 3.6 now carries that state (ADR-0012).
- Simulation cannot stand in for any of this: suction, friction and card curl are contact physics.

**We go to a roller feeder (ADR-0001 option D) instead if**, after two rounds of post, lip and vacuum-level
changes in B-002, any of these still holds over a 500-cycle run [thresholds assumed; set by `qa` in
`lanes/qa/thresholds.md` section 4; triggers 3 and 5 reworded by T-0090, 2026-12-04]:

1. any **undetected** double pick (one that neither the vacuum sensor nor the stack-height check flags);
2. raw double picks above 2 % (more than 10 in 500), even if all are detected, because recovery time then dominates retrieval;
3. more than 5 picks in 500 still failing after three attempts (the bench pass is at most 1, TH-P4; between 2 and 5 the head is reworked, not the concept);
4. any card creased, edge-damaged or left with a visible mark by the cup, posts or lip;
5. touch-height repeatability worse than 0.050 mm standard deviation over 50 touches (TH-H2), which would make D3 unable
   to tell a 0.305 mm card from noise: at that noise a deck pull wrongly marks about 18 pockets suspect
   `[derived: lanes/qa/thresholds_calc.py §9]`. The old wording, ±0.10 mm, was a range and let a noisier head through.

A clean 500-cycle run only bounds the true failure rate below about 0.6 % at 95 % confidence (rule of three,
3/500), so passing B-002 permits the MVP build; it does not prove catalog-grade reliability. The MVP's own
intake runs supply that.

Revisit this ADR if ICD-01 changes the pocket pitch or reach by more than the 2.0 m tube allows, or if `elec`
chooses a supply other than 24 V.

## Amendment 1 (T-0534, 2026-12-29): the pump and the valve

**Opulo's set (P1) is gone**: its page answers 404 [verified: https://www.opulo.io/products/vacuum-pump-and-valve-set, 2026-12-29, finding T-0502].
The maker's v4 pump and v4 valve ($15.00 each) followed it, and **no page of the maker states their voltage**: not the two product pages, not the
control box's guide, not the parts list in its repository (`bom.json` at 64cf68d5, which only points back to the shop). Finding T-0534 lists what was
read. The order comes before B-002, so a part whose voltage nobody states cannot be in it.

**In its place, two parts with published 24 V ratings:**

| | Pump: **Kamoer KVP04-1.1-24** (S-007) | Valve: **Clippard EV-3-24** (S-089) |
| --- | --- | --- |
| Voltage | 24 V [verified: https://www.icolorpro.com/products/kvp04-1-1-24-ink-pump, 2026-12-29] | 24 V, 90 to 150 % of it [verified: https://www.clippard.com/part/EV-3-24, 2026-12-29] |
| Current, power | 0.17 A under load [verified: https://www.electronicscomp.com/kamoer-24v-0.17a-1100ml-min-mini-vacuum-pump, 2026-12-29]; 5 W [verified: https://shop12456.sfstatic.io/upload_dir/shop/slangepumper/catalogues/Kamoer-OEM-Catalogue-2025.pdf, 2026-12-29] (p. 30) | 0.028 A, 0.67 W [verified: https://www.clippard.com/part/EV-3-24, 2026-12-29]; the catalogue allows continuous duty |
| Vacuum | −40 kPa, 1.1 L/min [verified: https://shop12456.sfstatic.io/upload_dir/shop/slangepumper/catalogues/Kamoer-OEM-Catalogue-2025.pdf, 2026-12-29] | 28 in Hg (about −95 kPa) to 105 psi [verified: https://aheinfo.com/product/clippard-ev-3-24-elec-valve/, 2026-12-29] |
| Ways | — | 3-way, normally closed: powered, IN joins OUT; unpowered, OUT joins the vent hole in its top [verified: https://www.clippard.com/downloads/PDF_Documents/Clippard%20Full%20Line%20Catalog/Clippard%20Catalog%20by%20Section/electronic-valves.pdf, 2026-12-29] (p. 10) |
| Size | 61 × 27 × 27 mm [verified: https://shop12456.sfstatic.io/upload_dir/shop/slangepumper/catalogues/Kamoer-OEM-Catalogue-2025.pdf, 2026-12-29] | 22.2 mm across, 39.6 mm tall [verified: https://www.clippard.com/downloads/PDF_Documents/Clippard%20Full%20Line%20Catalog/Clippard%20Catalog%20by%20Section/electronic-valves.pdf, 2026-12-29] |
| Life | over 3,000 h, brushless [verified: https://www.directindustry.com/prod/kamoer-fluid-tech-shanghai-co-ltd/product-242598-2511627.html, 2026-12-29] | over 10⁹ cycles [verified: https://www.clippard.com/part/EV-3-24, 2026-12-29] |
| Price | $75.20 | $41.18, and three push-in fittings (S-090) at $3.39 |

- **It does the job:** −40 kPa under the 13 mm cup is 5.3 N at most for a card of 0.018 N; emptying the 9.8 mL line to −20 kPa takes about 0.15 s
  `[derived: flow falling in a line from 1.1 L/min at the air's pressure to nothing at −40 kPa]`, against TH-P7's 1.0 s.
- **Plumbing: pump's suction port → valve's IN; valve's OUT → tee.** This is the state `machine.cfg` assumes: valve on grips, valve off vents. The vent
  hole on the valve's top stays free: no tie and no tape over it.
- **The pump's wires have a way round.** Its motor is brushless, so red goes to plus `[assumed: the colours; B-002 step 1 reads the label]` and
  the pump is switched on and off, never dimmed. What the old set's maker said, that the way round does not matter, was true of a brushed motor.
  The valve is a plain coil: both its wires are black in the maker's picture, and either goes to plus `[assumed: no page speaks of a polarity]`.
- **Not known, and measured by B-002 steps 1 and 3:** the size of the pump's ports, its plug, its shape underneath, and its current at the start (one
  listing says 1 A without saying when [verified: https://www.medicalexpo.com/prod/kamoer-fluid-tech-shanghai-co-ltd/product-301647-1039385.html, 2026-12-29]).

**Turned down:** asking Opulo (a run cannot, and the order would wait on the answer); P2, the 4.5 V pair ("isn't rated for continuous use", and a held card
keeps the pump on, a second supply rail); SMC's vacuum valve VT307V (24 V, 4 W, $24.50: 54.5 × 33.2 × 29.5 mm does not fit its place with both ports
free, and its catalogue recommends another model for long energizing); Parker's 24 V pumps ($744 and up).

The pair costs $126.55 with its fittings, $96.55 more than the two parts nobody could vouch for. P2 stays in B-002 as the comparison; if it does as well, a
second rail would now save about $110, not $28.
