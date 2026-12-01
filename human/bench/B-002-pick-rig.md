# B-002: Pick rig — 500 pick-and-place cycles on one pocket

Requested by: T-0010 · Status: requested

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
| Pick head: M5 cup mount on a sprung plunger, contact-switch seat, tube and cable exit | P-003 | printed | Plunger travel about 5 mm [assumed] |
| Peel-post inserts, 3 variants: posts 0, 1 and 2 mm below the relaxed cup lip; spacing 30 mm | P-004 | printed | Variants [assumed]; swap without tools |
| Test pocket for one stack of 100 cards, sized for a 63.5 × 88.9 mm card (the design card, ADR-0012), open top | P-005 | printed, qty 2 | Pocket size from ICD-01 when it exists. The second one is the pocket cards are placed into |
| Pocket-mouth lip inserts, 3 variants: none, 0.5 mm and 1.0 mm overhang | P-006 | printed | Variants [assumed] |
| Hand handle that holds P-003 | P-007 | printed | Stage 1 only |
| Bracket from P-003 to the lift carriage | P-008 | printed | Stage 2 only |

From other tasks (not chosen yet, do not order from this page):

| Item | ID | Printed or bought | Notes |
| --- | --- | --- | --- |
| Plunger spring; cup contact switch | S-015, S-016 | bought | Being chosen by T-0054 |
| Lift axis: motor, leadscrew, column, carriage | no ID yet | both | Drive chosen in ADR-0003; T-0054 lists the parts and gives them IDs |
| Control board (SKR Mini E3 V3.0) and 24 V supply (GST90A24-P1M), giving two switched 24 V outputs | S-017, S-018 | bought | Chosen in ADR-0005. The comparison pump and valve (S-008, S-009) also need a 5–6 V source, not yet chosen |
| Raspberry Pi 4 running Klipper, with S-010 wired to the Pi's own I2C pins (not to the control board) | S-001 | bought | Same Pi as in B-001. Finding T-0015, ADR-0012 |
| Multimeter (current), ruler or calipers, phone camera | — | owned | |
| 120 unsleeved bulk cards you do not care about, including at least 20 visibly curled, 20 brand new from a pack and 20 well played | — | owned | Non-foil; note it if any are foil |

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

What the result decides: all thresholds met → build the MVP on the suction head. Any of the five conditions in
ADR-0002 ("We go to a roller feeder") still true after two rounds of post, lip and vacuum changes → ADR-0001
option D.

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you.
