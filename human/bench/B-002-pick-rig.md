# B-002: Pick rig — 500 pick-and-place cycles on one pocket

Requested by: T-0010, extended by T-0054 · Status: requested

Nothing here is ordered. The bought items are a proposal for the G1 bench parts order and need Tyler's approval.
Design background: `docs/decisions/ADR-0002-pick-head.md`. All lookups were made on 2026-12-01.

## Why

Can one suction cup lift **exactly one** unsleeved card off a stack, every time, and put it down again? The whole
storage concept (ADR-0001) depends on the answer. If the answer is no, we switch to a roller feeder per pocket
before any wall is designed.

The test has two stages so the cheap half can run early:

- **Stage 1, hand rig**: the head on a hand-held handle, no motors. 100 picks. Answers "does the cup and post
  geometry separate cards at all" within an hour of the parts arriving.
- **Stage 2, lift rig**: the head on the real lift axis over one pocket. 500 automated cycles. Needs the lift
  axis (T-0011), controller (T-0014) and printed parts (`cad`), which do not exist yet.

## You need

IDs follow ADR-0012: `S-` is a bought part, `P-` a printed part; the same part has the same ID in every bench request.

Vacuum parts (proposed order):

| Item | ID | Printed or bought | Notes |
| --- | --- | --- | --- |
| Bellows cup, 13 mm, 1.5 folds, silicone, M5 — Schmalz 10.01.06.00086 | S-005 | bought, qty 2 | $15.19 each [verified: https://www.zoro.com/schmalz-bellow-suction-cup-15-10010600086/i/G911938482, 2026-12-01]. One spare. Stock not shown on the page. |
| Substitute cup, 16 mm bellows, silicone, M5 — SMC ZPT16BS-B5 | S-006 | bought, qty 1 | £15.34 [verified: https://uk.rs-online.com/web/p/pneumatic-suction-cups/7681662?gb=s, 2026-12-01]. In stock. Comparison arm. |
| 24 V pump + 24 V 3-way valve, harnessed — Opulo LumenPnP Vacuum Pump and Valve Set | S-007 | bought, qty 1 | $40.00, about 2 weeks' lead time [verified: https://www.opulo.io/products/vacuum-pump-and-valve-set, 2026-12-01] |
| Comparison pump, 4.5 V — Adafruit 4699 (ZR370-02PM) | S-008 | bought, qty 1 | $7.95, in stock [verified: https://www.adafruit.com/product/4699, 2026-12-01]. Optional arm. |
| Comparison valve, 6 V 3-way — DFRobot DFR0866 | S-009 | bought, qty 1 | $4.00, in stock [verified: https://www.dfrobot.com/product-2373.html, 2026-12-01]. Optional arm. |
| Pressure sensor — Adafruit 3965 MPRLS, 0–25 psi absolute, I2C | S-010 | bought, qty 1 | $29.95, in stock; 2.5 mm port, no tubing included [verified: https://www.adafruit.com/products/3965, 2026-12-01]. Read by the Pi. |
| Tube, 4 mm OD × 2.5 mm ID polyurethane — Norgren PU2-0004025C | S-011 | bought, 1 reel (25 m) | £26.16 per reel; 1 in stock, more from 5 Jan 2027 [verified: https://uk.rs-online.com/web/p/air-hoses/2203913, 2026-12-01]. Only 2 m is used; a shorter length of the same size is fine. |
| Fitting, M5 male to 4 mm push-in — RS PRO 176-1275 | S-012 | bought, 1 pack of 10 | £24.58 per pack; in stock [verified: https://uk.rs-online.com/web/p/pneumatic-fittings/1761275, 2026-12-01]. Cup end. Vacuum use is not stated on the page. |
| Silicone tube, 3 mm ID × 5 mm OD, 1 m — Adafruit 4661 | S-013 | bought, qty 2 | $2.50 each, 38 in stock [verified: https://www.adafruit.com/products/4661, 2026-12-01]. Short sleeves to join tube to pump, valve and sensor ports. |
| Y or T splitter joining valve, sensor and cup line | S-014 | bought, qty 1 | **Not yet sourced.** The size depends on the S-007 port diameters, which are not published; measure them on arrival (step 1). A 6 mm-to-4 mm push-in Y exists (Festo QSY-6H-4, £70.20 per bag of 10 [verified: https://uk.rs-online.com/web/p/pneumatic-fittings/1215992, 2026-12-01]) but is poor value for one piece. |

Proposed vacuum order, excluding S-014, tax and shipping: US suppliers $117.28 (S-005 ×2, S-007, S-008, S-009, S-010,
S-013 ×2) plus UK supplier £66.08 (S-006, S-011, S-012). Without the optional comparison arm (S-006, S-008, S-009):
$105.33 plus £50.74. Suppliers were chosen for published data, not for Tyler's location; `bom` should re-source
locally (see Questions in the finding).

Printed parts (to be designed by `cad`; none exist yet):

| Item | ID | Printed or bought | Notes |
| --- | --- | --- | --- |
| Pick head: M5 cup mount on a sprung plunger, contact-switch seat, tube and cable exit | P-003 | printed | Plunger travel 5 mm (4 to 6) [assumed]; the switch trips in the first 0.5 to 1.5 mm. Full ranges for `cad`: "Head geometry" below |
| Peel-post inserts, 3 variants: post tips set back 1, 2 and 3 mm behind the relaxed cup lip; spacing 30 mm | P-004 | printed | Variants [assumed]; swap without tools. Reworded by T-0054: the posts ride on the plunger and sit *behind* the lip, so the cup touches the card first ("Head geometry" below) |
| Test pocket for one stack of 100 cards, sized for a 63.5 × 88.9 mm card (the design card, ADR-0012), open top | P-005 | printed, qty 2 | Pocket size from ICD-01 when it exists |
| Pocket-mouth lip inserts, 3 variants: none, 0.5 mm and 1.0 mm overhang | P-006 | printed | Variants [assumed] |
| Hand handle that holds P-003 | P-007 | printed | Stage 1 only |
| Bracket from P-003 to the lift carriage | P-008 | printed | Stage 2 only |
| Shuttle: a tray holding P-005 and P-05 side by side that slides by hand between two end stops, so either pocket can sit under the head; with snap-in spacers that shift P-05 sideways by 1.0, 1.5, 2.0 and 2.5 mm | P-009 | printed | Stage 2, steps 21–22. The second P-005 must carry the pocket-mouth lead-in from T-0057 |

Head parts (proposed order, chosen in T-0054; reasoning in `lanes/mech/findings/T-0054.md`):

| Item | ID | Printed or bought | Notes |
| --- | --- | --- | --- |
| Contact switch, low-force hinge lever, gold contacts, solder terminals — Omron (now sold as Aratas) D2F-01FL-D, RS 682-1484 | S-015 | bought, 1 pack of 5 | £15.35 per pack of 5; 290 ready to ship [verified: https://uk.rs-online.com/web/p/micro-switches/6821484, 2026-12-01]. Operating force 0.25 N at most, 0.1 A at 30 V DC, works down to 1 mA at 5 V [verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-01]. One for the head, one for the lift's home switch (S-027), three spare. Same switch with board pins, single pieces: $1.51, 7,474 in stock [verified: https://www.tme.eu/sa/en/details/d2f-01fl/microswitches-snap-action/omron-electronic-components/, 2026-12-01] |
| Plunger spring, 3.45 mm OD × 34.1 mm long, 0.06 N/mm, stainless — RS PRO 821-251 | S-016 | bought, 1 pack of 10 | £9.05 per pack; 910 ready to ship [verified: https://uk.rs-online.com/web/p/compression-springs/0821251, 2026-12-01]. Fitted length about 29 mm |
| Short alternative spring, 2.75 mm OD × 15.7 mm long, 0.18 N/mm, stainless — RS PRO 821-245 | S-019 | bought, 1 pack of 10 | £7.22 per pack; 298 ready to ship [verified: https://uk.rs-online.com/web/p/compression-springs/0821245, 2026-12-01]. For a head too short to take S-016; fitted length about 14 mm |

Proposed head order: £31.62 before VAT and shipping (S-015, S-016, S-019), from the same UK supplier as S-006, S-011
and S-012. With it the UK part of this page comes to £97.70, or £82.36 without the optional comparison arm.

Lift axis for stage 2 (item S-020 to S-027, from `docs/decisions/ADR-0003-axes.md`). Listed so `bom` (T-0022) can price it;
**do not order from this table**. Where no price is shown, none has been verified.

| Item | ID | Printed or bought | Notes |
| --- | --- | --- | --- |
| T8 leadscrew, 8 mm lead (4-start), 400 mm | S-020 | bought, qty 1 | $11.99, ordered on demand [verified: https://robotshop.com/products/servocity-3501-series-lead-screw-8mm-lead-4-start-400mm-length, 2026-12-01, by T-0011] |
| Anti-backlash nut for S-020 | S-021 | bought, qty 1 | Price not verified. Check whether the screw listing includes a plain nut |
| T8 leadscrew, 2 mm lead, 400 mm, with its nut | S-022 | bought, qty 1 | Price not verified. The fallback if step 19 or 20 fails; ordering it with the rest saves a second delivery |
| 2020 V-slot profile, 500 mm (the column) | S-023 | bought, qty 1 | €3.27, in stock [verified: https://ratrig.com/v-slot-2020-standard.html, 2026-12-01, by T-0011] |
| V-wheel carriage for 2020 profile: plate and wheel set | S-024 | bought, qty 1 | Plate £7.50 plus wheel set £17.94 [verified: https://ooznest.co.uk/product/v-slot-gantry-plate-small-kit, 2026-12-01, by T-0011 — the page does not say what the wheel set contains] |
| Flexible coupler, 5 mm motor shaft to 8 mm screw | S-025 | bought, qty 1 | Price not verified |
| Motor: StepperOnline 17HS19-2004S1 | S-026 | bought, qty 1 | $9.62 [verified by T-0014; link in `docs/decisions/ADR-0005-controller-and-power.md`]. One of the three in S-017, not an extra |
| Home switch at the bottom of the lift | S-027 | bought | The second switch from the S-015 pack |
| T-nuts and M5 and M3 screws for 2020 profile | F-001 | bought | Sizes and count come with the `cad` design; price not verified |
| Motor mount, nut mount, top bearing or bush for the screw, base that stands the column on the bench | P-010 | printed | To be designed by `cad`; a bought bearing may be added then |

From other tasks (not chosen yet, do not order from this page):

| Item | ID | Printed or bought | Notes |
| --- | --- | --- | --- |
| Control board (SKR Mini E3 V3.0) and 24 V supply (GST90A24-P1M), giving two switched 24 V outputs | S-017, S-018 | bought | Chosen in ADR-0005. The comparison pump and valve (S-008, S-009) also need a 5–6 V source, not yet chosen |
| Raspberry Pi 4 running Klipper, with S-010 wired to the Pi's own I2C pins (not to the control board) | S-001 | bought | Same Pi as in B-001. Finding T-0015, ADR-0012 |
| Multimeter (current), calipers, ruler, phone camera, kitchen scale reading to 1 g, and about 1.5 kg of anything that can be strapped to the lift carriage | — | owned | |
| 120 unsleeved bulk cards you do not care about, including at least 20 visibly curled, 20 brand new from a pack and 20 well played | — | owned | Non-foil; note it if any are foil |

## Head geometry (numbers for `cad`, set in T-0054)

All [assumed] unless tagged; each is a starting range for the printed head, to be narrowed by stage 1.

| Quantity | Value | Range `cad` may use | Why |
| --- | --- | --- | --- |
| Plunger travel, total | 5 mm | 4 to 6 mm | Room for the head to overrun a stack that is higher than the catalog says |
| Plunger travel before the switch trips | 1 mm | 0.5 to 1.5 mm | Early enough to stop the lift with travel in hand |
| Spring preload with the plunger fully down | 0.3 N | 0.2 to 0.4 N | S-016 pressed 5 mm (0.06 N/mm × 5), or S-019 pressed 1.7 mm. Two springs side by side share it |
| Push on the stack when the switch trips | about 0.65 N (66 g) | 0.3 to 0.8 N | plunger weight 0.1 N (10 g) + preload 0.3 N + switch up to 0.25 N [verified: switch force, Omron datasheet] |
| Push at full travel | 0.95 N with S-016; 1.55 N with S-019 | at most 1.5 N | adds rate × 5 mm. S-019 is at the limit: use S-016 if the head has the height |
| Spring bore | 3.9 mm for S-016, 3.2 mm for S-019 | — | Both springs are slender and buckle unless they run in a bore or on a pin |
| Peel-post tip set-back behind the relaxed cup lip | 2 mm | 1 to 3 mm (the three P-004 variants) | The cup's 4 mm stroke [verified: ADR-0002, cup C1] pulls the card up onto the posts: bow = stroke used − set-back |
| Peel-post spacing, centre to centre, either side of the cup | 30 mm | 24 to 40 mm | A 2 mm bow across 30 mm is a 56 mm bend radius; 3 mm is 38 mm; 1 mm is 113 mm |
| Peel-post tip | 3 mm radius dome, smooth | 2 to 4 mm | Must not mark the card (ADR-0002 condition 4) |

Three things the drawing must respect:

- **Posts ride on the plunger**, not on the fixed part of the head, so their position against the cup does not change as the plunger moves.
- **The plunger must not push the switch lever end-on.** The lever tolerates little travel past its trip point (0.55 mm is
  all the datasheet guarantees [verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-01]), far less than the
  plunger's 5 mm. Work the lever from a ramp on the side of the plunger so that it rides onto a flat after it trips.
- **Wire the switch normally closed**, so that a broken wire reads as "touching" and stops the lift rather than letting it drive on.

## Steps

Stage 1, hand rig:

1. Measure and write down the outside diameter of each port on the S-007 pump and valve. This sizes S-014.
2. Plumb pump → valve → splitter → 2.0 m of S-011 → S-012 → cup, with the sensor on the splitter's other leg. Use S-013 sleeves where a tube does not fit a port. Leave the 2 m tube coiled; do not shorten it.
3. Power pump and valve from the controller's two outputs. Measure the current of each with the multimeter.
4. With the pump on, block the cup with a fingertip and record the sensor reading. Record the open-cup reading.
5. Fit post variant 1 mm. Stack 100 cards face down in the pocket, no lip insert.
6. By hand, press the cup on the top card until the switch clicks, lift 50 mm, hold 2 s, move over the second pocket, lower, vent, lift. Count cards moved. Repeat 100 times, refilling from the second pocket as needed.
7. Tally: single pick, double pick, no pick, dropped in transit, did not release.
8. If there is any double pick, repeat steps 6–7 with the other post variants, then with each lip insert.
9. Photograph the face and back of the 10 most-handled cards under a lamp at a low angle, next to 10 untouched cards.

Stage 2, lift rig (after the lift axis, S-017, S-018 and P-008 exist):

10. Mount the head on the lift carriage over the pocket, with the best post and lip variants from stage 1.
11. Run the touch test: 50 touches on the same stack without picking. The log records the Z of each switch trip.
12. Run the 500-cycle script: pick from pocket A, lift, place into pocket B; when A is empty, swap. The script logs for every cycle: touch Z, time from valve switch to vacuum threshold, vacuum during lift, time to vent, cycle time.
13. Watch or film the run. After every 100 cycles count the cards in each pocket by hand and compare with the script's count. A mismatch the log did not flag is an **undetected** double pick or drop.
14. Repeat 100 cycles with the curled cards on top of the stack.
15. Repeat 100 cycles with the pocket nearly empty (10 cards) and 100 with it full (100 cards).
16. If S-006, S-008 and S-009 were bought: repeat 100 cycles with the 16 mm cup, then 100 with the 5 V pump and 6 V valve.
17. Photograph cards as in step 9.

Added by T-0054. Step 18 belongs with stage 1; steps 19 to 22 need the lift rig.

18. **Head contact force.** Put the kitchen scale under the cup. Press the head down slowly until the switch clicks
    and read the scale at the click. Then press to the end of the plunger travel and read it again. Three times each.
19. **Lift holds unpowered.** Strap weight to the lift carriage until carriage plus load weighs 0.8 kg on the scale.
    Raise it to mid travel. Measure from the base to the carriage with the calipers' depth rod. Turn the motors off
    (`M84`), wait 1 minute, measure; wait until 10 minutes have passed, measure. Then rap the column with a knuckle
    five times and measure again. Repeat the whole step at 1.2 kg.
20. **Lift stops when power is cut mid-move.** At 0.8 kg, start a full-speed downward move from the top and press
    emergency stop (`M112`) at about mid travel. Record how far the carriage travels after the stop and whether it
    then stays put. Three times. If step 19 or 20 fails, fit the 2 mm-lead screw (S-022), change the lift to 1600
    steps/mm, and repeat both.
21. **Where a released card lands.** Tape a sheet of paper to a flat plate on the shuttle. Push one card into the
    corner of P-005 so it starts from the same place each time. Pick it, slide the shuttle to its other stop, lower to
    2 mm above the paper, vent, lift. Trace two corners of the card with a sharp pencil. Thirty times with the same
    card, then measure the spread of the pencil marks across and along the card with the calipers.
22. **What the lead-in will swallow.** Fit the 1.0 mm spacer so P-05 is off-centre by that much. Push the card in
    P-005 hard against the wall on the side P-05 was moved away from, the worst case. Pick, slide, place, 20 times;
    count the cards that land flat in P-05 without help. Repeat with the 1.5, 2.0 and 2.5 mm spacers, then all four
    again with P-05 shifted along the card's long side instead.

## Record

Pass thresholds are provisional [assumed]; `qa` fixes them in T-0020.

| Measurement | Pass threshold | Result |
| --- | --- | --- |
| S-007 pump and valve port outside diameters (mm) | record only | |
| Pump current, valve current at 24 V (mA) | record only (sizes the supply) | |
| Sensor reading: open cup / blocked cup / card on cup (kPa absolute) | card-on reading clearly separated from open-cup reading | |
| Stage 1: singles / doubles / no pick / dropped / stuck, per post and lip variant, out of 100 | at least one variant with 0 doubles and 0 drops | |
| Touch-height spread over 50 touches (max − min, mm) | ≤ 0.20 mm (±0.10 mm) | |
| Stage 2, 500 cycles: double picks, total | ≤ 10 (2 %) | |
| Stage 2: double picks **not flagged** by sensor or touch height | 0 | |
| Stage 2: picks failing after one retry | ≤ 5 (1 %) | |
| Stage 2: cards dropped in transit | 0 | |
| Stage 2: cards that did not release on vent | 0 | |
| Time from valve switch to grip threshold; time to vent (s, typical and worst) | each ≤ 1.0 s | |
| Full pick-and-place cycle time (s, typical and worst) | record only (feeds T-0019) | |
| Curled-card run: same counts, out of 100 | same limits, scaled | |
| Nearly-empty and full pocket runs: same counts, out of 100 each | same limits, scaled | |
| Card condition after test: creases, edge damage, cup or post marks | none visible | |
| Pump noise and heat after the 500-cycle run | record only | |
| Comparison arm (16 mm cup; 5 V pump and 6 V valve): same counts, out of 100 each | record only | |
| Step 18: scale reading at the switch click, and at full plunger travel (g, three each) | 30 to 80 g at the click; at most 150 g at full travel | |
| Step 19: lift carriage sink with motors off, at 0.8 kg and at 1.2 kg: after 1 min, after 10 min, after rapping (mm) | at most 0.5 mm in every case at 0.8 kg; 1.2 kg is record only | |
| Step 20: travel after emergency stop (mm), and whether the carriage then holds | holds every time; travel is record only | |
| Step 21: spread of 30 releases, across and along the card (max − min, mm) | at most 0.5 mm each way | |
| Step 22: cards landing flat out of 20, at 1.0 / 1.5 / 2.0 / 2.5 mm offset, each direction | 20 of 20 at 2.0 mm and below, both directions; 2.5 mm is record only | |

The thresholds on steps 18 to 22 are provisional [assumed], like the rest. What they stand for: the head force is
the spring and switch doing what "Head geometry" predicts; ADR-0003 chose the fast 8 mm-lead screw on the condition
that the lift holds with the motors off (Klipper cuts motor power on any fault, finding T-0015); and ADR-0003 needs
every card placed within ±0.75 mm, which is what a 2.5 mm lead-in can absorb. Steps 21 and 22 test the card and
lead-in share of that budget only. The drive's own error cannot be measured until the track and reach axes exist.

What the result decides: all thresholds met → build the MVP on the suction head. Any of the five conditions in
ADR-0002 ("We go to a roller feeder") still true after two rounds of post, lip and vacuum changes → ADR-0001
option D.

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you.
