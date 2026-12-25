# ADR-0005: Controller board, motors and power supply

Status: Proposed
Lanes affected: elec, mech, fw, bom, cad, vision, docs
Tier: incremental (synthesizer accepts). The same choices are headline decision 1 of `lanes/elec/RECORD.md`,
which T-0033 drafts for Tyler; this ADR is the evidence for it. One point differs from `docs/ARCHITECTURE.md`
(how the Pi is powered) and is called out under Decision.

Reconciled by ADR-0012 (2026-12-01): lift motor, vacuum sensor wiring, light voltage. Edits are marked "ADR-0012".

> **Amended 2026-12-10 (T-0179), see "Amendment 3" at the end:** the track motor is the 17HS15-1504S1 (1.5 A),
> run 0.8 A and held at 0.4 A; every motor lead is one 2 m cable; the board, Pi and jack sit where T-0089 placed them.
>
> **Amended 2026-12-06 (T-0071), see "Amendment 1" at the end:** the track motor rides the cart (ADR-0027), the
> reach motor is a NEMA 11 (T-0055), and the board and Pi gain five inputs: three tray switches (on the Pi), the
> wall-end switch and the cover loop (on the board). The board still has room: one driver, two switched outputs and
> eight inputs stay spare. The channel table below is kept as first written; ICD-02 section 2 is the current one.

> **Note, 2026-12-05 (T-0052).** The GST90A24-P1M is **active stock**, not discontinued: 1,351 could ship at Mouser
> on 2026-12-04 (register row S-018; `lanes/sys/findings/T-0066.md`, RK-26). The board's output, fuse, 5 V and driver
> limits that this ADR lists as "Not verified" were read from the maker's own files in T-0052
> (`lanes/elec/findings/T-0052.md`); the channel allocation below stands.

All prices are single-unit list prices in USD, before shipping, tax and import tariff, read on 2026-12-01.
A US delivery address is **[assumed]**; nothing in the repo states where Tyler is.

## Context

The machine needs to drive three stepper axes (track X, lift Z, reach Y), switch a vacuum pump, a vent valve and
the camera lights, read three endstops and the cup contact switch, and take motion commands from Klipper on a
Raspberry Pi 4 (`docs/ARCHITECTURE.md`). The builder has no electrical background (R11), parts must be off the
shelf (R8) and reasonably cheap (R13). The pump and valve themselves are chosen by `mech` in T-0010 and the
drive type per axis in T-0011; neither has landed, so this ADR budgets for them with stated allowances.

## Options

### Controller board

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **A. BIGTREETECH SKR Mini E3 V3.0** | TMC2209 drivers on the board, nothing to plug in or set [verified: https://global.bttwiki.com/SKR%20MINI%20E3.html, 2026-12-01]. Four driver channels (X, Y, Z, E) and five switched outputs (heater, bed, three fans), all with pins in a stock Klipper config [verified: https://the-tk.com/cgit/kutter/plain/config/generic-bigtreetech-skr-mini-e3-v3.0.cfg, 2026-12-01]. 12/24 V input. Step-by-step wiring guide exists in the Voron docs [verified: https://docs.vorondesign.com/build/electrical/v0_miniE3_v30_wiring.html, 2026-12-01] | Micro-USB host connector. Current limit of each output not found in any page read (see Consequences) | $44.99, 25 in stock, US seller [verified: https://kb-3d.com/store/controllers-displays-drivers/420-bigtreetech-skr-mini-e3-v30-32-bit-control-board-1639888431041.html, 2026-12-01]; $46.85 from the maker's shop [verified: https://biqu.equipment/products/bigtreetech-skr-mini-e3-v2-0-32-bit-control-board-for-ender-3, 2026-12-01] |
| B. BIGTREETECH SKR Pico V1.0 | Cheapest. Sold as a four-axis TMC2209 board for use with a Raspberry Pi | Its outputs, inputs and Pi-power claims were **not** read from a primary page in this session **[assumed]**; smaller base of worked examples outside the Voron V0 | $39.85, ships from China [verified: https://biqu.equipment/products/btt-skr-pico-v1-0, 2026-12-01] |
| C. BIGTREETECH Manta E3EZ V1.0 | Five driver sockets | Drivers are not in the box and must be bought and fitted, an extra step and an extra way to go wrong for a beginner; dearest | $55.99 without drivers [verified: https://biqu.equipment/products/bigtreetech-manta-e3ez-v1-0-for-ender3-ender3pro-ender5, 2026-12-01] |

### Motors

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **A. StepperOnline 17HS19-2004S1** (NEMA 17, 48 mm, 59 N·cm holding, 2.0 A/phase, 1.6 Ω, 1.8°, 5 mm D shaft, 1 m lead, 390 g) | The commonest printer motor; one part number for all three axes; 4,736 in China stock, 47 in US stock | Direct drive does not hold the lift when unpowered | $9.62 each; US stock +$3.47 [verified: https://omc-stepperonline.com/nema-17-bipolar-59ncm-84oz-in-2a-42x48mm-4-wires-w-1m-cable-and-connector.html, 2026-12-01] |
| B. StepperOnline 17HS15-1684S-PG5 (NEMA 17 with 5.18:1 planetary gearbox, 1.68 A/phase, 8 mm D shaft, 460 g) for the lift only. **Not needed**: ADR-0003 chose a leadscrew lift driven directly (ADR-0012) | About five times the torque at the shaft; the architecture names a geared lift motor | Backlash ≤ 3° at no load; a planetary box at this ratio is not self-locking **[assumed]**, so it does not by itself fix "lift drops when unpowered"; China stock is on backorder, 7 in Germany | $27.69 [verified: https://www.omc-stepperonline.com/nema-17-stepper-motor-bipolar-l-38mm-w-gear-ratio-5-1-planetary-gearbox-17hs15-1684s-pg5, 2026-12-01] |

### 24 V supply

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **A. Mean Well GST90A24-P1M** desktop adapter (24 V, 3.75 A, 90 W, IEC C14 inlet, 5.5 × 2.5 mm barrel plug on a 1.2 m lead) | Fully enclosed: the builder never touches mains wiring. 683 in stock | Listed as "discontinued, but still in stock"; mains cord not stated as included; needs a barrel-jack-to-screw-terminal adapter | $30.80 [verified: https://www.onlinecomponents.com/en/mean-well/gst90a24p1m-48203268.html, 2026-12-01] |
| B. Mean Well LRS-100-24 enclosed-frame supply (24 V, 4.5 A, 108 W, 129 × 97 × 30 mm) | Cheapest, active part, stocked everywhere, more headroom | Mains goes onto screw terminals the builder wires by hand; needs a printed terminal cover, a fused inlet and strain relief to be safe for a beginner | $9.61 (China stock; US stock +$2.16) [verified: https://www.omc-stepperonline.com/lrs-100-24-mean-well-100w-24vdc-4-5a-115-230vac-enclosed-switching-power-supply-lrs-100-24, 2026-12-01]; $15.20 [verified: https://www.bravoelectro.com/lrs-100-24.html, 2026-12-01]; $16.60, in stock [verified: https://us.rs-online.com/product/mean-well/lrs-100-24/70696537/, 2026-12-01] |

### Pi power

The Pi 4 needs 5 V at 3 A minimum, by USB-C or the GPIO header; 2.5 A is acceptable if USB peripherals draw
under 500 mA [verified: https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/RP-008344-DS-2-raspberry-pi-4-product-brief.pdf, 2026-12-01].

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| **A. Official Raspberry Pi USB-C supply** (5.1 V, 3 A), on its own wall socket | The supply the Pi is designed around; no wiring; also powers the recognition bench (B-001), which has no 24 V supply at all | Two wall plugs, so no single power switch | $16.00, in stock [verified: https://sparkfun.com/products/15448, 2026-12-01] |
| B. Pololu D36V50F5 buck regulator from the 24 V rail (5.5–50 V in, 5 V ± 4 %, reverse-voltage, over-current and over-temperature protection) | One wall plug for the whole machine | Bare 25 mm board with solder holes: the builder must solder it and make a USB-C or GPIO power lead. Stock status "Rationed". Current at 24 V in is given only as a graph, not read here | $44.95 [verified: https://www.pololu.com/product/4091, 2026-12-01] |
| C. DFRobot DFR0831 buck (7–24 V in, 5 V, 4 A, 5 A with heatsinking) | Cheap | Its maximum input is exactly our rail voltage, so there is no margin; no protections stated | $4.90 [verified: https://www.dfrobot.com/product-2240.html, 2026-12-01] |

## Decision

Use one **SKR Mini E3 V3.0**, three **17HS19-2004S1** motors, a **GST90A24-P1M** 24 V desktop adapter for the
machine and the **official Raspberry Pi USB-C supply** for the Pi. The board wins on being the most documented
option with drivers already fitted; the adapter and the separate Pi supply win because the builder never wires
mains or solders a regulator, at a cost of about $21 over the open-frame supply and one extra wall plug.
**This departs from the architecture's "5 V buck for the Pi".** The buck (Pi option B) stays the documented
route to a single plug later; it is $29 dearer than the official supply and needs soldering. T-0011 has since landed (ADR-0003) and chose a
leadscrew lift driven directly by an ordinary NEMA 17, so motor option B is not used and all three axes take the
same motor (ADR-0012).

Parts total: $44.99 + 3 × $9.62 + $30.80 + $16.00 = **$120.65**, or $131.06 with the motors from US stock.
Not yet priced, for T-0022: IEC C13 mains cord, 5.5 × 2.5 mm barrel-jack-to-screw-terminal adapter, micro-USB
cable, hook-up wire and connectors.

### Channel allocation

Connector names are from the board documentation and pins from the stock Klipper config cited above.

| Function | Board connector | Klipper pin | Note |
| --- | --- | --- | --- |
| Track X motor | XM | step PB13 | |
| Reach Y motor | YM | step PB10 | |
| Lift Z motor | ZAM | step PB0 | ZBM is wired in parallel to the same driver per the board's five-connector, four-driver layout **[assumed]** |
| Spare motor | EM | step PB3 | **Spare** for expansion |
| Vacuum pump | E0 heater | PC8 | |
| Vent valve | FAN0 | PC6 | |
| Camera lights | FAN1 | PC7 | The strip is 5 V (ADR-0006): it is fed from the 24 V rail through a step-down regulator and switched by this output. Regulator and wiring: T-0052 (ADR-0012) |
| Spare switched output, high current | HB bed | PC9 | **Spare** |
| Spare switched output | FAN2 | PB15 | **Spare** |
| X, Y, Z endstops | X-STOP, Y-STOP, Z-STOP | PC0, PC1, PC2 | |
| Cup contact switch | Z-probe header | PC14 | [verified: https://tickets.th3dstudio.com/help-guides/article/skr-e3-mini-v3-0v3-0-1-pinout, 2026-12-01] |
| Spare inputs | TH0, THB (analog, PA0, PC4), servo pin PA1, Neopixel port, EXP1 header | | **Spare**. The vacuum sensor does **not** land here: Klipper cannot read it, so it connects to the Pi's I2C pins (finding T-0015, ADR-0012) |

So one of four driver channels, two of five switched outputs and two analog inputs are free after the baseline
machine is wired.

### Power budget (24 V rail; the Pi is on its own supply)

| Load | Qty | Each (W) | Total (W) | Basis |
| --- | --- | --- | --- | --- |
| Stepper motor | 3 | 10 | 30 | Copper loss at 1.0 A RMS run current is 2 × 1.0² × 1.6 Ω = 3.2 W (resistance verified above; run current **[assumed]**, half the rated 2.0 A). Allowance of 10 W covers driver loss, mechanical work and acceleration **[assumed]**. *[2026-12-25, T-0240: no motor runs at 1.0 A any more. At ICD-02 section 2's currents the copper loss is 2.9 W for the track (0.795 A, 2.3 Ω), 4.5 W for the reach (0.490 A, about 9.3 Ω) and 0.3 W for the lift (0.306 A, 1.6 Ω) [derived]: all inside the 10 W]* |
| Vacuum pump | 1 | 12 | 12 | **[assumed]** until T-0010 names the part |
| Vent valve | 1 | 5 | 5 | **[assumed]** until T-0010 names the part |
| LED lighting | 1 | 5 | 5 | **[assumed]** allowance. T-0016 named a 5 V strip drawing about 1.6 W; through a regulator at 85 % **[assumed]** that is about 1.9 W on this rail, inside the allowance (ADR-0012). *[2026-12-25, T-0240: 1.2 W since T-0208, 1.4 W on this rail]* |
| Board logic | 1 | 3 | 3 | **[assumed]** |
| **Total** | | | **55 W (2.29 A)** | *[2026-12-25, T-0240: re-added with the parts as they are now, about 45 W, 50 % spare: ICD-02 section 1]* |

| Case | Load | Margin on 90 W adapter | Margin on 108 W LRS-100-24 |
| --- | --- | --- | --- |
| Baseline | 55 W | 35 W, 39 % | 53 W, 49 % |
| Baseline + fourth motor | 65 W | 25 W, 28 % | 43 W, 40 % |
| Upper bound: all three motors at full rated current in both phases (3 × 12.8 W) | 63.4 W | 26.6 W, 30 % | 44.6 W, 41 % |
| Pi moved onto the rail through a 90 % buck (15.3 W ÷ 0.9 = 17 W) | 72 W | 18 W, 20 % | 36 W, 33 % |

Target is at least 25 % margin in normal use. The 90 W adapter meets it in every case except Pi-on-the-rail; a
single-plug build should therefore use the LRS-100-24 or a larger adapter.

Pi supply: 5.1 V × 3 A = 15.3 W available against a 3 A minimum requirement (both verified above). The margin over
actual draw is unknown: the product brief gives no typical current. The camera and USB link to the board must stay
inside the 500 mA USB allowance **[assumed]**.

## Consequences

- **`mech` (T-0010):** the board's outputs switch the supply voltage (documented for FAN2; **[assumed]** for the
  others), so the pump and valve must be **24 V** parts, and the pump should stay near the 12 W allowance. A
  5 V or 12 V pump would need its own regulator.
- **`mech` (T-0011):** every axis is budgeted as one NEMA 17 at about 1 A. The spare driver allows a second lift
  motor or one roller feeder, not one feeder per pocket.
- **`fw` (T-0015):** board and pins above are the ones to configure. The Pi and the board power up independently,
  so Klipper will see the MCU appear and disappear; whether the Pi back-powers the board's logic over USB is
  **[assumed]** harmless and needs checking on the bench.
- **`vision` (T-0016):** lights are switched from a 24 V output with 5 W allowed; a 5 V or 12 V strip needs a regulator.
  T-0016 chose a 5 V strip, so a 24 V → 5 V regulator is added; the strip is never powered from the Pi (ADR-0012).
- **`cad`:** the board is 103.75 × 70.25 mm [verified: https://manuals.plus/grobotronics/btt-skr-mini-e3-3d-printer-controller-board-manual, 2026-12-01];
  the adapter is 145 × 60 × 32 mm and sits outside the plinth; the plinth needs a barrel-jack entry, not a mains inlet.
- **Not verified, and must be before G2 freezes ICD-02:** the current limit of each switched output, the driver
  current limit, the 5 V rail capacity, and the mounting-hole pattern. None of the pages read states them; the
  maker's pin-map and size PDFs on its GitHub are the source. Until then the pump on the heater output at about
  0.5 A is **[assumed]** safe.
- **Revisit if:** B-002 shows a motor stalling or the measured rail power passes 67 W (the 25 % margin line); T-0010 picks
  a pump over 12 W; the GST90A24-P1M sells out, in which case the `bom` lane names its successor or falls back
  to the LRS-100-24 with a printed mains cover; Tyler prefers a single wall plug.

## Amendment 1 (T-0071, 2026-12-06): every input and output, the loops, and where the boards sit

Run R-20261206-0324-worker. Brings in ADR-0016 Amendments 3 and 4 (NEMA 11 reach motor; one switch per tray),
ADR-0018 (the cover loop) and ADR-0027 (track motor on the cart, wall-end switch, cover loop through the joints, the
jack). ICD-02 carries the detail; this is the count and the reasons.

### Pin table

| Signal | Where | Pin | Tag |
| --- | --- | --- | --- |
| Track X motor (rides the cart; **17HS15-1504S1 since Amendment 3**, first written 17HS19-2004S1) | XM | PB13 / PB12 / PB14 | pins [verified: Klipper `config/generic-bigtreetech-skr-mini-e3-v3.0.cfg`, commit f7e0207, read 2026-12-06] |
| Reach Y motor (11HS20-0674S, rides the lift), **0.5 A run proposed** | YM | PB10 / PB2 / PB11 | same; motor [verified in finding T-0055]; current [assumed] |
| Lift Z motor (17HS19-2004S1, rides the cart) | ZAM | PB0 / PC5 / PB1 | same |
| Spare driver | EM | PB3 / PB4 / PD1 | same |
| Pump | HE0 | PC8 | same |
| Valve | FAN0 | PC6 | same |
| Lights (through the 5 V regulator) | FAN1 | PC7 | same |
| Spare outputs | HB, FAN2 | PC9, PB15 | same |
| X, Y, Z home switches | X-, Y-, Z-STOP | PC0, PC1, PC2 | same |
| Cup switch | Z-probe header pins 1–2 | PC14 | [verified: https://tickets.th3dstudio.com/help-guides/article/skr-e3-mini-v3-0v3-0-1-pinout, 2026-12-06] |
| **Wall-end switch** (new) | Z-probe header pins 3 and 5 | PA1 | same page ("PA1 Servo Signal"); unbuffered [assumed] |
| **Cover loop** (new) | TH0 socket | PA0 | Klipper config above (`sensor_pin: PA0`) |
| Spare inputs | THB; EXP1 | PC4; PB5, PA15, PA9, PA10, PB9, PB8, PD6 | Klipper config above |
| Vacuum sensor | Pi I2C, pins 1, 3, 5, 14 | — | ICD-02 section 3 |
| **Tray 10, 11, 12 seated** (new; was one series loop; ids by pocket column, ICD-01 section 3, T-0179: was "28, 29, 30") | Pi GPIO 17, 27, 22 (pins 11, 13, 15), grounds 9, 20, 25 | — | [verified: gpiozero 2.0.1 `pins/data.py` `PI4_J8`, 2026-12-06] |

Used: 3 of 4 drivers, 3 of 5 switched outputs, 6 of the 14 board inputs named here (X, Y, Z, cup, wall end, cover), and
on the Pi 13 header pins of 40. **Spare: one driver, two outputs (one of them the 10 A bed output), eight board
inputs, and about twenty Pi GPIOs.** Nothing on the board moves.

### Why the inputs are split this way

- **Wall-end switch and cover loop on the board.** Both stop or measure motion: the firmware must refuse a move with
  the loop open and must see the wall-end trip at step timing (ADR-0027 `MEASURE_WALL`). PA1 is a plain digital pin;
  PA0 sits behind a thermistor's filter, which is harmless for a cover lifted by hand but would delay a switch that
  ends a move, so the fast signal takes PA1 and the slow one PA0.
- **Tray switches on the Pi.** Klipper never acts on a tray; the service does (ADR-0008 `Inputs`, which already
  reads the trays with gpiozero). Three separate inputs, one per tray, as T-0069 decided: the service can name the
  open tray. This keeps three board inputs free and costs nothing on the Pi.

### Power

The NEMA 11 at 0.5 A is 2 × 0.5² × about 9.3 Ω = 4.6 W of copper loss `[derived: 6.2 V / 0.67 A from the T-0055
listing; current assumed]`, under the 10 W per motor the budget already holds. Switches draw nothing that matters.
Neither this ADR's 55 W budget nor finding T-0052's re-run of it (about 46 W of 90 W, 49 % spare; 45 W since T-0240,
ICD-02 section 1) rises: both already hold 10 W for the reach motor.

### Cables and places

All moving wires leave the starter through **one track loop**, then the mast loop; ICD-02 section 4 lists every wire
(`lanes/elec/scripts/cable_runs.py`). Neither 17HS19-2004S1's 1 m lead reaches: the track motor needs 1.2 m, the lift
1.1 m, the reach motor 1.55 m. ICD-02 section 7 proposes the board in base 2's front compartment, the Pi on the deck in
base 1, and the 24 V jack and the Pi's cord through the tower base's left end wall.

### Consequences

- `bom`: motor extension leads or longer detachable leads (three); one more D2F from S-015's ten is already counted;
  three Adafruit 5467 pairs for the joints (four at most); two-core hook-up wire for the X, Y, Z, cup, wall-end and three tray switches, about 8.5 m (ICD-02 sections 4 and 7) `[derived from assumed]`.
- `fw`: `[gcode_button]` for PA0 (cover loop); PA1 (wall end) as `^PA1` (first written `^!PA1`; normally closed since T-0194, in the pin file since T-0244), read the way a home switch is so the trip is
  caught at step timing (a `[gcode_button]` is polled and would not be; how is `fw`'s, T-0169);
  `[tmc2209 stepper_y] run_current: 0.5`.
- `app`, `sim`: the `Inputs` port gives three tray bits.
- `cad`: places in ICD-02 section 7; two wire notches; the joint contact's seat.

## Amendment 2 (T-0178, 2026-12-10): the cover sensor

Run R-20261209-2341-worker-T-0178, finished by R-20261210-0648-worker-T-0178. ICD-02 section 6 carries the figures;
this is the choice and why.

- **Part: Littelfuse 59010-1-T-02-F**, a 3 × 9 mm over-moulded reed with 300 mm leads, normally open, class T
  (10–15 AT, 4.9 mm average with the 57020 actuator). Eight for the MVP (2N + 2), ten bought: $96.29, 345 in stock
  `[verified: DigiKey, 2026-12-10]`. Chosen because it is the smallest sealed reed whose maker publishes both the AT
  class and an activate distance, so the magnetic check rests on maker's figures, and because its body needs only a
  3 mm hole: it fits in the lintel, the rail's slot and an end module's corner boss without moving anything already
  drawn. A bare glass reed is a third of the price and breaks in a printed pocket; a cheaper insulated reed (SparkFun
  COM-10601, $3.50 [verified: https://www.sparkfun.com/reed-switch-insulated.html, 2026-12-10], 20–25 AT, 16 mm long
  [verified: same page's specification, read through a page summary, 2026-12-10]) has no published distance and needs longer seats: a judgment call in
  `lanes/elec/findings/T-0178.md`.
- **Sensing magnet: the covers' own 6 × 3 mm N48 disc (S-041)**, one per cover, over one end of its reed. ADR-0018
  Amendment 1 showed a reed beside a holding pair can never open; this magnet leaves with its cover. No new part.
- **Places**: away from every pair and keeper, checked by `lanes/elec/scripts/cover_sensor.py` (every reed closes at
  three times its class's AT with the cover 1 mm off and 0.5 mm high; opens with every other magnet summed under half
  its lowest release; 19 walls).
- **Loop**: a ring through every joint, the tower and the cap as its two end links, one harness per bin column, the
  board breaking the return leg in base 1. Contacts at every joint (N + 1, was N), out on the two outer pins and return
  on the two middle ones so a half cannot be fitted backwards. 28 AWG fixed wire, 12.8 m for three columns
  (`cable_runs.py`).

### Consequences

- `bom`: S-042 = 10 × 59010-1-T-02-F at $9.629; S-041 38 → 46 used of 50; S-051 (Adafruit 5467) 3 → 4 pairs for the
  MVP, 5 at four columns; 28 AWG stranded hook-up wire, 12.10 m for three columns plus 3.10 m per add-on
  (ICD-02 section 6; dated 2026-12-23, T-0362: was 13 m and 3.4 m, before a plug at each post's foot); 16 reed splices, the
  six of the back reeds under heat-shrink, the ten of the lid reeds under polyimide tape (T-0289). How wires meet the contact halves is unchanged (T-0194's).
- `cad`: the seats in ICD-02 section 6 (lintel pocket, rail-slot holder, corner bosses, a magnet seat in each cover)
  and the wire channels (floor groove at x0 + 210, the base rear wall, the joint frame's post and strut).
- `qa`: B-001 or the first build: each cover lifted 10 mm opens the loop; each cover seated 1 mm off still closes it.

## Amendment 3 (T-0179, 2026-12-10): the track motor's part, current and place; the lead lengths

Run R-20261210-1450-worker-T-0179. Amendment 1 and ICD-02 were written beside T-0166, which changed the track motor
(ADR-0027 Amendment 1). This brings the electrical side to it, and to T-0089's layout and T-0180's switch. ICD-02
sections 2, 4, 7 and 8 carry the detail.

| Item | Decision | Tag |
| --- | --- | --- |
| Track motor | **StepperOnline 17HS15-1504S1 (S-047)**: 45 N cm, 1.5 A rated, 2.3 Ω, 39 mm body, upright on the cart, shaft down, axis X +85.85 from the mast at Y_bin 203, top face Z_bin −3: 3 mm under the bins' printed floor. Socket XM, unchanged | motor [verified: https://www.omc-stepperonline.com/17hs15-1504s-x1.html, series table, the S1's own row, stored copy 2026-12-09, read 2026-12-10 and again 2026-12-25; the S1's own page refuses automated reads]; place [derived: ADR-0027 Amendment 1] |
| Run current | **0.8 A RMS** (Klipper programs 0.795 A): 53 % of rated; 23.9 N at the pinion against 5.8 N needed (4.1 times); at most 33.8 N on the cap's hard stop if it is ever driven into it (45 N at full current) | [assumed] current (T-0169's, kept); force [derived from assumed: `lanes/elec/scripts/track_current.py`] |
| **Hold current** | **0.4 A RMS** (Klipper programs 0.398 A): 11.9 N standing, 0.73 W | [assumed]; heat [derived from assumed] below |
| Lift run current, one number | **0.31 A RMS**; Klipper programs 0.306 A (cs 9). T-0159's 0.337 A is cs 10, the next setting up, and is not used | [derived: `lift_current.py` `configured()`] |
| Motor leads | **One bought 2,000 mm cable per motor** (ADR-0019 decision 3), slack coiled at the board: track needs 1,150 mm, lift 1,200, reach 1,600 | [derived from assumed: `cable_runs.py`] |

**Why a hold current, against Klipper's advice.** Klipper's own documentation says "If unsure, prefer to not specify
a `hold_current`", because changing the current can move the motor through its detent forces, and because few
printer moves leave a motor still long enough for it to matter [verified: https://www.klipper3d.org/TMC_Drivers.html,
section "Prefer to not specify a hold_current", 2026-12-10]. Here both reasons go the other way:

- **The track motor stands still most of a session.** Every pick and place is lift and reach moves with the track
  holding, and it holds wherever the head is serving, under a PLA bin floor 3 mm above it. Held at the run current it
  makes 2.91 W. With the usual catalogue rise of 80 K at rated current `[assumed: not published for this SKU]`, that
  is 22 K in free air and up to 45 K enclosed under the bin (the sweep takes the thermal resistance ×1 to ×2): a case
  at up to **80 °C in a 35 °C room**, well past where PLA softens (about 55 °C `[assumed]`). At 0.4 A it makes
  0.73 W: at most 11 K, **46 °C** in the same room. The motor itself is class B, 130 °C [verified: same StepperOnline
  page, "Insulation Class: B 130°C", 2026-12-10]; it is the floor above that sets the limit (RK-11).
- **The shift is small against the budget.** With a detent torque of about 5 % of holding `[assumed]`, the rotor
  sits 0.018 mm off its commanded microstep at 0.795 A and 0.037 mm at 0.398 A: the step between the two is
  0.019 mm, under one microstep (0.0196 mm), against ±0.75 mm for placing. Every pocket is still approached from the
  same side (ADR-0027 Amendment 1).
- The idle timeout (`machine.cfg`, 600 s, then `M84`) bounds the hold between sessions; it does not help within one,
  where the gaps between commands are shorter.

T-0089 already prints the floor patch over the parked motor in PETG (about 70 °C `[assumed]`). The hold current is
for every other place the cart stands, which is under PLA.

**What `fw` writes** (proposed; `simulation/klipper/config/mcu-skr-mini-e3-v3.cfg` is `fw`'s file):
`[tmc2209 stepper_x] run_current: 0.8` (as now) and **`hold_current: 0.4`**; the comment there that the lift's
"nearest real setting is 0.337 A" becomes 0.306 A (cs 9). Reach and lift keep no hold current: the reach is a NEMA 11
at 0.5 A on the lift carriage, far above the bins' floor, and the lift runs at 0.31 A of its 2.0 A rating, (0.31 / 2)²
= 2.4 % of its rated heat [derived], against the track's 28 % at 0.8 A.

**Revisit if:** B-002 stage 2 or the first build measures the bin floor over the standing track motor above 45 °C at
0.4 A (PETG there, or lower the hold to 0.3 A: 9.2 N, 0.43 W); or a position check after a long hold shows more than
0.05 mm of shift (drop the hold current and print the trough's floor in PETG).

### Consequences

- `fw`: `hold_current: 0.4` on `stepper_x`; the lift comment's 0.337 → 0.306 A.
- `bom`: three 2,000 mm motor cables, XH2.54 4-pin to the motor's 6-pin socket (no register row yet); the
  17HS19-2004S1's and the 17HS15-1504S1's own 1 m leads are not used.
- `cad`: which face of the track motor its connector faces (ICD-02 section 4 assumes the front, toward the loop's
  arm); the X home floor channel's jog round the rail end stop.
