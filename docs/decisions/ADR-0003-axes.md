# ADR-0003: Drive for each axis

Status: Proposed
Lanes affected: mech, cad, elec, fw, sim, bom, docs
Tier: **headline** — this is decision 2 of `lanes/mech/RECORD.md` ("Drive type for each of the three axes").
The synthesizer may merge this ADR as the lane's proposal; it only becomes settled when Tyler approves the
mech record (drafted by T-0031). It changes the baseline in `docs/ARCHITECTURE.md` for two axes (X and Z);
that file is not edited here.

Run: R-20261201-2028-worker (T-0011). All lookups made 2026-12-01.
Reconciled by ADR-0012 (2026-12-01): pump location, card size, camera position. Edits are marked "ADR-0012".

> **Partly replaced on 2026-12-04 by [ADR-0016](ADR-0016-bin-module-mechanics.md)** (enclosed bins, T-0064), marked
> below as "*[2026-12-04, ADR-0016: …]*" beside each statement it replaces (added by T-0066).
> **Still standing:** the drive type of each axis (belt, screw, belt) *[2026-12-05, ADR-0027: X is now rack and pinion]*, the motor class, the ±0.75 mm placing
> requirement and its derivation, calibration on the built machine, and the 8 mm-lead screw with its 2 mm fallback.
> **Replaced:** where the track rail sits, the sliding reach arm, every travel figure, the 90 mm level, and what to
> buy for the lift. The "Geometry used" and "Travel and load" tables are **superseded**; current values are in
> [ICD-01](../interfaces/ICD-01-mechanical.md) sections 2 and 4.

> **Track X replaced on 2026-12-05 by [ADR-0027](ADR-0027-wall-grows-by-columns.md)** (Tyler's O-5: the wall grows a column at a
> time). Note added 2026-12-23 by T-0173; the places it touches carry "*[2026-12-05, ADR-0027: …]*". Nothing below is rewritten.
> **Superseded:** the GT2 track belt with its pulley, idler and motor at one end; the one-piece track rail and the longer
> rail a new column needed; the printed rack as a mere fallback; "up to 6 columns".
> **Now:** a rack printed into every base and a 20-tooth steel pinion on a motor that rides the cart, 0.020 mm a
> microstep `[derived: ADR-0027 section 1]`; rail in column lengths, 543 mm in the starter and 216 mm in each add-on
> `[derived: ADR-0027 section 2]`; at most four columns on one starter `[derived: ADR-0027 section 4]`.
> **Still standing for X:** a cart on V-wheels on 2020 V-slot rail, ±0.75 mm at every pocket and its derivation, and calibration on the
> built machine. ADR-0027 adds one demand: every pocket is approached from the same side, because a rack has backlash.
> **Not touched by ADR-0027:** the lift (Z) and the reach (Y).

## Decision in one paragraph

**Track (X): GT2 belt on one bought 2020 V-slot aluminium rail** running the width of the wall, picker base on
V-wheels. *[2026-12-05, ADR-0027: superseded, no belt; a rack in every base, the motor on the cart, rails in column lengths.]* **Lift (Z): T8 leadscrew, 8 mm lead, on a second V-slot rail** standing on the picker base.
**Reach (Y): GT2 belt moving a cantilever arm.** *[2026-12-04, ADR-0016: the track rail sits in the base module,
not on the bottom blocks; the reach is a fixed beam with the head belt-driven along it, not a sliding arm.]* All three use the same 1.8° NEMA 17 motor class. The printed
rack-and-pinion of the original spec becomes the fallback for X and Y; a 2 mm-lead screw (a drop-in swap) is
the fallback for Z. Nothing here is proven on hardware: two bench checks are named under Consequences.

| Axis | Recommended | Fallback | Travel, 3 × 2 MVP | Resolution (1/16 microstep) |
| --- | --- | --- | --- | --- |
| Track X | GT2 6 mm belt, 20-tooth pulley, 2020 V-slot rail, V-wheel carriage *[2026-12-05, ADR-0027: rack and pinion, 0.020 mm]* | Printed rack on each bottom block, pinion on picker (spec baseline) | 576 mm *[2026-12-04, ADR-0016: 649 mm, home at the well in the lift tower]* | 0.0125 mm |
| Lift Z | T8 leadscrew, 8 mm lead (4-start), anti-backlash nut *[2026-12-22, ADR-0016 C8: a plain flange nut; a spring-loaded one does not fit]*, V-slot column | Same screw size with 2 mm lead (self-locking, 4× slower) | about 160 mm *[2026-12-04, ADR-0016: 141.3 mm for two levels at a 100 mm level pitch]* | 0.0025 mm |
| Reach Y | GT2 6 mm belt clamped to a sliding arm, motor fixed on the lift carriage *[2026-12-04, ADR-0016: belt moves the head along a fixed beam; no sliding arm]* | Printed rack on the arm, pinion on the motor | about 200 mm *[2026-12-04, ADR-0016: 117 mm]* | 0.0125 mm |

## Context

`docs/ARCHITECTURE.md` proposes a printed rack per bottom block for X, a stepper climbing a printed rack column
for Z, and a belt slide for Y, with bought extrusion as the fallback. This task tests that against the accuracy a
pocket actually needs, the 3 × 2 MVP wall (R12), modular growth (R10), and a builder who has never assembled a
belt or gear train (R11). Bought aluminium rail is explicitly acceptable (R8).

### Geometry used

*[2026-12-04, ADR-0016: this table is superseded. A bin is 216 × 244 × 100 mm outside (pockets plus a 50 mm
corridor), the level pitch is 100 mm, and the headroom above the pocket walls is 59.2 mm. The card figures, the
72 mm and 97 mm pocket pitches and the 30.5 mm stack still stand. Current values: ICD-01 section 2.]*

The architecture gives a block of about 216 × 194 × 90 mm holding 3 × 2 pockets `[assumed]`. This ADR reads that
as **3 pockets across (X) × 2 pockets deep (Y), one layer per block**, because it is the only reading consistent
with both the 200 mm reach travel and "31 storage pockets" for six blocks (6 × 6 − 5 reserved). `[assumed]` —
`cad`/T-0031 must confirm; if pockets are instead stacked two-high inside a block, the X and Y working below is
unchanged and Z needs re-deriving.

| Quantity | Value | Tag |
| --- | --- | --- |
| Card width × height | 63 × 88 mm (one source says 63.5 × 88.9 mm; the design card is 63.5 × 88.9 mm until B-004 measures real cards, ADR-0012) | [verified: https://mtg.wiki/page/Card and https://draftsim.com/mtg-card-size/, 2026-12-01] |
| Card thickness (non-foil) | 0.3048 mm | [verified: https://mtg.wiki/page/Card, 2026-12-01] |
| Card mass | 1.814 g | [verified: https://mtg.wiki/page/Card, 2026-12-01] |
| Block size, pockets per block, 100 cards per pocket | 216 × 194 × 90 mm, 3 × 2, 100 | [assumed] from `docs/ARCHITECTURE.md` |
| Pocket pitch X | 216 / 3 = 72 mm | derived from [assumed] |
| Pocket pitch Y | 194 / 2 = 97 mm | derived from [assumed] |
| Level pitch Z | 90 mm *[2026-12-04, ADR-0016: 100 mm]* | [assumed] |
| Full stack height | 100 × 0.3048 = 30.5 mm | derived |
| Headroom above a full stack | 90 − 3 (floor `[assumed]`) − 30.5 = 56.5 mm. This is pocket headroom only: the camera of ADR-0006 needs about 125 mm under the held card and does not fit in it. Where the camera sits is decided by T-0053 (ADR-0012) *[2026-12-04, ADR-0016: headroom is counted from the pocket wall top (40.8 mm, measured on the CAD solid in finding T-0057) and is 59.2 mm at the 100 mm pitch; the camera is at a fixed photo station, ADR-0013]* | derived from [assumed] |

## Required positioning accuracy (working shown)

**What needs accuracy is placing, not picking.** A suction cup can land anywhere near the middle of a card. But a
card is picked from wherever it happens to sit in its source pocket, carried with that offset, and must then
drop into the destination pocket.

Let, per side and per axis (X or Y):

- `c` = clearance between card and pocket wall
- `f` = width of the lead-in (flare) at the pocket mouth that steers a card inward
- `t` = how far a pocket's true position is from where the controller believes it is, after calibration
- `e` = picker positioning error at one visit

Worst case: the card lies hard against one wall of the source pocket (offset `c`), and every error stacks the
same way at both the pick and the place. The card arrives off-centre by `c + (e + t) + (e + t)`. The destination
captures anything within `c + f`. So:

```
c + 2e + 2t ≤ c + f      →      e ≤ (f − 2t) / 2
```

`c` cancels: **loose pockets do not buy tolerance; only the lead-in does.** With no lead-in (`f = 0`) no drive is
accurate enough, so a lead-in (or an equivalent re-centring step) is a hard requirement on the pocket design.

Space available for it, in X: pitch 72 − card 63.5 = 8.5 mm between neighbouring cards. Proposed split
`[assumed, for cad to confirm]`: `c` = 1.0 mm each side, `f` = 2.5 mm each side, 1.5 mm wall land at the top
(2 × 1.0 + 2 × 2.5 + 1.5 = 8.5). In Y: 97 − 88.9 = 8.1 mm, same `c` and `f`, 1.1 mm land.
*[2026-12-04, finding `lanes/cad/findings/T-0057.md`: `cad` confirmed the 2.5 mm lead-in fits with `c` = 0.7 mm
per side, not 1.0. `c` cancels out of the budget above, so the ±0.75 mm requirement is unchanged.]*

Pocket position error `t`: Bambu A1 owners report about 0.25 mm error on a 50 mm part and about 0.5 mm at
120 mm `[verified: https://forum.bambulab.com/t/dimensional-accuracy/52969, 2026-12-01 — user reports, not a
manufacturer figure; Bambu's A1 spec sheet states no tolerance]`. That is roughly 0.4 %, or about 2.7 mm across
a 648 mm wall — far more than the budget. So **pocket positions must be calibrated on the built machine, not
computed from CAD**, whatever drive is chosen. After a per-column calibration, `t` = 0.5 mm is allowed for what
remains `[assumed]`.

| Axis | Requirement | Working |
| --- | --- | --- |
| Track X | **±0.75 mm** worst case at every pocket; design target ±0.5 mm | (2.5 − 2 × 0.5) / 2 |
| Reach Y | **±0.75 mm** worst case; design target ±0.5 mm | same |
| Lift Z, to enter a pocket | **±2 mm** | arm and held card must pass through 56.5 mm of headroom; generous `[assumed]` *[2026-12-04, ADR-0016: the travelling card clears the pocket walls by 2.0 mm and the beam clears the bin above by 1.9 mm, so ±2 mm is no longer generous and needs re-deriving once the retriever is drawn (T-0068); not done here]* *[2026-12-06, T-0094: re-derived as **±0.5 mm** of a level's calibrated travel height, ICD-01 section 4]* |
| Lift Z, to measure stack height | **±0.15 mm repeatable** (wanted, not required) | half of one card, 0.3048 / 2; lets the cup contact switch count cards as a double-pick check |

Allocation of the ±0.75 mm for X and Y, all `[assumed]` until B-002: drive repeatability 0.1, homing switch 0.1,
carriage play and arm droop 0.2, calibration residual 0.2 — total 0.6 mm worst case.

## Travel and load

*[2026-12-04, ADR-0016: this table is superseded. Travel is 649 mm (X), 141.3 mm (Z, two levels) and 117 mm (Y).
The lift carries the beam, the head and the reach motor, and no camera (ADR-0013); the Y moving mass is the head,
about 150 g `[assumed, ADR-0016]`. The X and Z masses have not been re-derived. Current values: ICD-01 section 4.]*

| Axis | Travel (MVP) | Working | Moving mass | Tag |
| --- | --- | --- | --- | --- |
| X | 576 mm | first to last pocket centre: 648 − 72 | at most about 2.5 kg (column, both other axes). The pump is not on the picker: it stays in the plinth (ADR-0002, ADR-0012), so this figure is an upper bound | mass [assumed] |
| Z | about 160 mm | one level change 90 + plunge to an empty pocket floor 56.5 + margin | about 0.8 kg (reach axis, its motor at 285 g, camera — provisional until T-0053 decides whether the camera rides here) | mass [assumed]; motor mass [verified: https://www.pololu.com/product/2267/specs, 2026-12-01] |
| Y | about 200 mm | rear pocket centre at 145.5 + half a card 44.5 to withdraw clear = 190, plus margin | about 0.15 kg (arm, cup, hose) | mass [assumed] |

The loads are small next to the motor. A typical 42 × 38 mm NEMA 17 holds 3.7 kg·cm = 0.36 N·m
`[verified: https://www.pololu.com/product/2267/specs, 2026-12-01]`. On a 20-tooth GT2 pulley (radius 6.4 mm)
that is about 57 N at standstill; accelerating 2.5 kg at 2 m/s² needs 5 N. Motor selection itself belongs to
T-0014; this ADR only needs "one ordinary NEMA 17 per axis is enough", which holds with wide margin.

## Options

Prices are single-unit list prices seen on 2026-12-01, before shipping; `bom` (T-0022) owns the real BOM.

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **Belt on bought V-slot rail** (X, Y) | The mechanism in most hobby 3D printers, so guides and videos are everywhere. GT2 belt has 2 mm pitch; a 20-tooth pulley moves 40 mm per turn = 80 steps/mm at 1/16 microstepping, 0.0125 mm per step `[verified: https://docs.lightburnsoftware.com/2.1/Explainers/StepsPerMM/, 2026-12-01]`. No backlash to tune. Straightness comes from the rail, not from prints. | Does not hold a vertical load when unpowered. For X, the rail is one piece, so widening the wall means a longer rail and belt. | 2020 V-slot: €3.27 (500 mm), €4.57 (700 mm), in stock `[verified: https://ratrig.com/v-slot-2020-standard.html, 2026-12-01]`. Carriage plate £7.50 plus wheel set £17.94 `[verified: https://ooznest.co.uk/product/v-slot-gantry-plate-small-kit, 2026-12-01 — wheel-set contents not stated on the page]`. 20T pulley $7.95 `[verified: https://www.adafruit.com/product/1251, 2026-12-01 — listed "no longer stocked"; price reference only]`. Belt price not looked up. |
| **Printed rack-and-pinion** (spec baseline) | Nothing to buy. For X, the track grows by itself as blocks are added. For Z, the column stacks. | No measured accuracy or backlash data for FDM-printed racks was found: the one mostly-printed rack-and-pinion machine reviewed publishes none `[verified: https://www.printables.com/model/1535121-mprp-v2-a-mostly-printed-rackpinion-cnc-machine, 2026-12-01]`. Tooth spacing must stay continuous across every block joint. Backlash, wear and print scale all land inside a ±0.75 mm budget with nothing verified. Needs its own bench test before anyone could rely on it. | Filament only |
| **Leadscrew** (Z) | Carries the vertical load on a screw rather than on motor torque. T8 screws are the standard 3D-printer Z drive. 8 mm lead gives 400 steps/mm `[derived from the formula at https://www.firgelliauto.com/blogs/engineering-calculators/stepper-motor-steps-per-mm-calculator-cnc-and-3d-printer, 2026-12-01]`. | Slow at fine leads. Fixed length: more levels eventually means a longer screw. Too slow and too long to be sensible for X. | 400 mm T8, 8 mm lead: $11.99, ordered on demand `[verified: https://robotshop.com/products/servocity-3501-series-lead-screw-8mm-lead-4-start-400mm-length, 2026-12-01]`; 540 mm: €14.57, restocking `[verified: https://www.ratrig.com/acme-8mm-lead-screw.html, 2026-12-01]`; 400 mm with brass nut: $49.93 `[verified: https://vxb.com/products/400mm-t8x8-lead-screw-with-brass-nut-for-3d-printe, 2026-12-01]` |

## Decision per axis

### Track X — belt on a 2020 V-slot rail; fallback printed rack

*[2026-12-05, ADR-0027: superseded. The fallback became the plan; the belt, the one-piece rail and "Extends" below are
kept for the record. Current: ADR-0027 sections 1 and 2.]*

One rail spans the wall and is clipped to every bottom block, so it also acts as the straightedge that lines the
blocks up. The picker base rides it on V-wheels; a GT2 belt runs the length with the motor at one end.
*[2026-12-04, ADR-0016: the rail is not clipped to the bins. It drops into two saddles in each base module, under
the rear pockets, and lines the bases up; the bins carry no rail features. A second 2020 rail under the lid guides
the top of the mast. ADR-0015's "each bin carries its own length of X rail" was not taken up.]*

- MVP rail length: 576 travel + 65 carriage plate + 2 × 20 end margin = 681 mm → a **700 mm** rail, with motor and
  idler on printed brackets past the rail ends `[derived; cad to confirm]`.
  *[2026-12-04, ADR-0016: 649 mm of travel needs 714 mm under the cart, so a rail of about **750 mm**; that length's
  availability is `[assumed]` until T-0077 looks it up. Two such rails are needed (track and top guide).]*
- Meets ±0.75 mm with margin on resolution (0.0125 mm); real-world repeatability is `[assumed]` 0.1 mm.
- Why not the rack: it is the only option whose accuracy is wholly unverified, and a failure would surface only
  after six blocks are printed. Why not a screw: 576 mm *[2026-12-04, ADR-0016: 649 mm]* of travel at screw speeds, and screw whip.
- **Extends** by 216 mm of rail and 432 mm of belt per added column: the builder swaps in a longer rail (a few
  euros) and re-runs calibration. One listing offers the profile up to 1500 mm
  `[verified: https://ebay.com/itm/125445516093, 2026-12-01 — listing title only]`, i.e. up to 6 columns on one
  piece; wider walls would butt-join two rails `[assumed]`.
- This is the one place the recommendation costs modularity: the track is no longer part of each block. Tyler
  should see that trade explicitly in the mech record.

### Lift Z — T8 leadscrew, 8 mm lead; fallback 2 mm lead

A V-slot column on the picker base guides the lift carriage; a motor at the bottom turns the screw.
*[2026-12-04, ADR-0016: unchanged in kind. The column (the mast) stands in the 50 mm corridor behind the pockets, is
one piece per wall height, and the lift motor hangs in a trough in the base. Levels are changed only in the lift
tower at the left end of the wall.]*

- Why a screw rather than a belt or climbing rack: the lift carries the reach axis and camera *[2026-12-04: no
  camera rides the lift, ADR-0013]* and must not fall on
  power loss (a listed top risk). A belt holds nothing unpowered; a printed climbing rack has the same unknowns
  as above, on the axis where a slip means a crash.
- Why 8 mm lead first: speed. A card move needs about 165 mm of lift travel on average (two plunges of about
  60 mm, plus a 90 mm level change on roughly half of moves) `[assumed]` *[2026-12-04, ADR-0016: a level change is
  100 mm and also costs a trip to the well, about 2.5 s on average]*. At 10 turns/s `[assumed]` that is about
  2 s with 8 mm lead and about 8 s with 2 mm lead, against a 12 s planning figure for the whole move.
- The risk with 8 mm lead: it can back-drive. Rule of thumb: a screw resists back-driving when its lead is at most
  a third of its diameter `[verified: https://pbclinear.com/blogs/blog/proper-lead-screw-selection-prevents-load-drift, 2026-12-01]`;
  8 mm lead on 8 mm diameter fails that, 2 mm lead passes. A worked example gives self-locking at an 8° lead
  angle and not at 20° `[verified: https://roton.com/screw-university/screw-actions/screw-backdriving-efficiency, 2026-12-01]`;
  the 8 mm-lead screw is about 20°, the 2 mm-lead about 5° `[derived, 7 mm mean diameter assumed]`. Printer owners
  report heavy beds sinking on 8 mm-lead screws when unpowered
  `[verified: https://forum.duet3d.com/topic/18542/bed-dropping-when-powered-off/4, 2026-12-01]`.
- Why it may still be fine here: the carriage is light. Back-driving torque from 0.8 kg is about 5 mN·m
  `[derived from assumed mass and 52 % back-drive efficiency]`, which an unpowered stepper's own detent torque
  may well resist `[assumed — must be measured]`. The existing mitigations (park low before shutdown, soft stop)
  stay.
- **Fallback is a parts swap, not a redesign**: same motor, coupler, column and nut mount with a 2 mm-lead screw
  and nut, and one firmware number changed (400 → 1600 steps/mm). Take it if the bench check shows the carriage
  sinking.
- Meets ±0.15 mm for stack-height counting on resolution (0.0025 mm per microstep, 0.04 mm per full step);
  nut backlash is taken out by always approaching the stack downward plus an anti-backlash nut `[assumed]`. *[2026-12-22: the nut is plain; the carriage's weight
  holds it on one flank, ADR-0016 Amendment 3 C8.]*
- **Extends**: buy a **400 mm** screw and 500 mm column from the start. Usable travel about 340 mm `[assumed 60 mm
  lost to coupler, nut and bearing]` covers three levels (2 × 90 + 56.5 + margin ≈ 250 mm), which is the 4,000-card
  expansion. A fourth level needs a 500 mm screw.
  *[2026-12-04, ADR-0016: replaced. The mast is one piece sized to the wall's height, because it must end under
  the lid: a 240 mm column and a 182 mm screw (a 200 mm one trimmed) for two levels, 340 mm and 282 mm for three
  `[derived there]`. Adding a level means swapping both for the next length. Do not buy the 400 mm screw.]*
  *[2026-12-27, T-0372: the two-level screw is cut to **175 mm**, not 182, since T-0374 (ADR-0016 Amendment 3 C8).]*

### Reach Y — belt-driven arm; fallback printed rack on the arm

The motor stays on the lift carriage; a belt clamped to both ends of the arm wraps the motor pulley between two
idlers, so the arm itself slides out into the pocket.
*[2026-12-04, ADR-0016: replaced. A sliding arm long enough to reach the front row needs about 185 mm behind the
pockets and the corridor has 47 mm. The reach is a **fixed beam** from the lift carriage over the pockets to the
front row (163.5 mm from root to front-row cup); the belt moves the **head** along it, 117 mm. The drive type, belt,
pulley and steps per millimetre are unchanged. Nothing retracts into the corridor.]*

- Same belt, pulley and steps/mm as X: one set of parts and one skill for the builder to learn.
- The harder problem on this axis is not the drive but the guide: a 200 mm cantilever must stay level inside
  56.5 mm of headroom. Guide choice (miniature linear rail versus V-slot arm on wheels) is left to a follow-up
  task. *[2026-12-04, ADR-0016: the guide is now for a head on a fixed 164 mm beam inside a 15 mm band above the
  pocket walls; T-0055 chooses it.]* A 300 mm MGN12H rail with carriage runs from $29.95 `[verified: https://www.zyltech.com/zyltech-mgn12-h-type-linear-rail-with-single-or-double-carriage-block, 2026-12-01 — price range $29.95–86.45, not mapped to length]`
  to $88.88 with two carriages `[verified: https://vxb.com/products/mgn12-300mm-linear-rail-guide-with-2-mgn12h-black, 2026-12-01]`.
- Fallback: a printed rack along the arm. Acceptable here, unlike on X, because travel is short, there are no
  joints, the load is 0.15 kg, and one printed part can be reprinted in an hour.
- **Extends**: unchanged by wall size; reach depends only on block depth. *[Still true.]*

## Consequences

- **`cad`**: pockets need a lead-in of at least 2.5 mm per side in X and Y (or another re-centring feature); without
  it no drive meets the requirement. Bottom blocks need a clip for a 2020 rail instead of a printed rack. The
  picker base, lift carriage and arm are designed around 2020 V-slot and V-wheels.
  *[2026-12-04, ADR-0016: no clip on any bin; the base module carries two rail saddles and the lid the top guide
  rail. Bins are 100 mm tall with sides open above the pocket walls so the beam passes from bin to bin (T-0067).]*
- **`fw` / `app`**: pocket coordinates come from a calibration table measured on the machine, one entry per column
  and level at least. Steps/mm: X 80, Y 80, Z 400 (1600 on the fallback).
- **`elec`**: three NEMA 17 motors of ordinary size are sufficient; no brake or geared motor is needed for Z if the
  bench check passes. Cable must follow about 576 mm of X travel. *[2026-12-04, ADR-0016: 649 mm, in three rolling
  loops: along the track in the base, up the mast in the corridor, along the beam.]*
- **`sim`**: twin axes can be modelled as ideal linear axes with the travels above *[2026-12-04: use ICD-01
  section 4, not the travels above; T-0063]*; inject ±0.75 mm placement
  error to test planner and recovery behaviour. Simulation cannot confirm the contact assumptions here.
- **`bom`**: verify belt, idler, wheel-set contents, anti-backlash nut and 2 mm-lead screw prices; none were
  confirmed in this task.
- **`docs/ARCHITECTURE.md`**: the Track and Lift rows and the "Printed racks too imprecise" and "Lift drops when
  unpowered" risks would change if this is accepted. Not edited here; flag to Tyler when it is.

**What would make us revisit it**

1. Bench: the loaded lift carriage sinks when unpowered on the 8 mm-lead screw → take the 2 mm fallback.
2. Bench: measured place error exceeds ±0.75 mm with a 2.5 mm lead-in → widen the lead-in (needs wider pitch) or
   add a squaring step at pick.
3. Tyler prefers a track that grows with each block over a bought rail → X fallback (printed rack) becomes the
   plan and gets its own bench test first.
4. `cad` settles a pocket layout different from the one assumed above → re-derive the Z row.
