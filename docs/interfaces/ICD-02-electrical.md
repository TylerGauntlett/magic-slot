# ICD-02: Electrical — supplies, channels, signals, cables

Status: Draft (T-0023, 2026-12-04; screen added by T-0142, 2026-12-05; ADR-0027 inputs and loops by T-0071, 2026-12-06; wiring table, fuse and sizes by T-0087 (ADR-0019), 2026-12-06; frozen at G2) · Owner lane: `elec` · Consumer lanes: `fw`, `mech`, `cad`, `app`, `bom`, `docs`, `sim`

Drafted by `sys` from ADR-0005, ADR-0012, ADR-0013 and ADR-0016. Nothing here has been wired. `elec` owns this file
from here on. Part IDs follow ADR-0012.

## What crosses this boundary

Which supply feeds what, which board connector or Pi pin each motor, output and switch uses, and how long the moving
cables are. `fw` writes the Klipper config from it, `app` reads the Pi-side signals, `cad` routes the cables.

## Definition

### 1. Supplies

| Supply | Feeds | Rating | Tag |
| --- | --- | --- | --- |
| Mean Well GST90A24-P1M (S-018) | Control board, three motors, pump, valve, lights (through a regulator) | 24 V, 90 W; budget about 46 W, 49 % spare (finding T-0052; ADR-0005 first had 55 W, 39 %) | [derived from assumed loads] ADR-0005, `lanes/elec/findings/T-0052.md` |
| Official Raspberry Pi USB-C supply | Pi 4 and its own loads: camera, vacuum sensor, **touch screen** (section 3a) | 5.1 V, 3.0 A; budget about 1.9 A with the burst allowance (63 % used), 1.25 A without (section 3a) | rating [verified: https://www.raspberrypi.com/products/type-c-power-supply/, 2026-12-01] via finding T-0053; budget [derived from partly assumed loads] section 3a |

Two wall plugs (judgment call C-05). Nothing but the Pi's own loads is powered from the Pi; the light strip never is
(ADR-0012). The screen (ADR-0025) is one of the Pi's own loads: the maker powers it from the Pi's header and gives it
no other power input ("Powered directly by the host Raspberry Pi device, requiring no separate power supply"
[verified: https://github.com/raspberrypi/documentation/blob/dca9d9cedacc285d6376b89a3079dfea04a304d2/documentation/asciidoc/accessories/touch-display-2/, 2026-12-05]). No third plug.

### 2. Control board channels (BIGTREETECH SKR Mini E3 V3.0, S-017)

Connector names and pins as ADR-0005 took them from the board documentation and the stock Klipper config.

| Function | Connector | Klipper pin | Load | Tag |
| --- | --- | --- | --- | --- |
| Track X motor, **riding the cart** (ADR-0027); lead through the track loop | XM | step PB13 | 17HS19-2004S1, 2.0 A rated, 1.0 A RMS run | run current [assumed] ADR-0005 (finding T-0015's sketch has 0.8) |
| Reach Y motor, riding the lift carriage; lead through the track and mast loops | YM | step PB10 | **11HS20-0674S (NEMA 11), 0.67 A rated** (ADR-0016 Amendment 3, T-0055); run **0.5 A** RMS proposed to `fw` | rating [verified in finding T-0055]; run current [assumed] (75 % of rated) |
| Lift Z motor, riding the cart; lead through the track loop | ZAM | step PB0 | 17HS19-2004S1, as X; run current per finding T-0052 | as X |
| Spare motor channel | EM | step PB3 | — | spare |
| Vacuum pump (S-007) | E0 heater | PC8 | 24 V, 12 W allowed | [assumed]; B-002 step 3 measures |
| Vent valve (S-007) | FAN0 | PC6 | 24 V, 5 W allowed | [assumed]; same |
| Camera lights (S-004) | FAN1 | PC7 | 5 V strip, about 1.6 W, through a 24 V → 5 V regulator | [derived] ADR-0006, ADR-0012; regulator not chosen (T-0052) |
| Spare outputs | HB bed, FAN2 | PC9, PB15 | — | spare |
| X home switch (S-015), fixed in the tower base at the well (X −77.5, Y 186, Z −20); wire fixed, no loop | X-STOP | PC0 | — | position from T-0110 |
| Y home switch (S-015), on the beam root clamp; rides the lift | Y-STOP | PC1 | — | same |
| Z home switch (S-015), beside the beam's steel flat; rides the lift (ADR-0020, ADR-0016 Amendment 4) | Z-STOP | PC2 | — | position from T-0069 |
| Cup contact switch (S-015), wired normally closed | Z-probe header, pins 1 (PC14) and 2 (GND) | PC14 | about 1 mA | header order "PC14, GND, PA1, PWR (5V+), GND", top to bottom [verified: https://tickets.th3dstudio.com/help-guides/article/skr-e3-mini-v3-0v3-0-1-pinout, 2026-12-06]; normally closed from B-002 |
| **Wall-end switch** (S-015, the eighth of ten: cup, three home, three trays, this one), on the cart's right side; meets the cap's striker (ADR-0027 section 6); wired normally closed like the home switches | Z-probe header, pins 3 (PA1, the "servo signal") and 5 (GND); same 5-pin plug as the cup switch | `^!PA1` (pull-up, as the home switches) | — | PA1 on that header [verified: same page, 2026-12-06]; that PA1 reaches the header with no buffer or series part `[assumed]`; B-002 stage 1 checks it reads a switch. Fallback if not: EXP1_1 (PB5) |
| **Cover loop** (section 6): every cover sensor and every joint in series; closed = all covers on and the wall joined | TH0 thermistor socket, two pins | `^PA0` | about 0.7 mA through the loop at 3.3 V | PA0 is TH0's pin [verified: Klipper config/generic-bigtreetech-skr-mini-e3-v3.0.cfg, `sensor_pin: PA0`, commit f7e0207, read 2026-12-06]; the socket's pull-up of about 4.7 kΩ to 3.3 V and its filter capacitor `[assumed]` (usual for a thermistor input; T-0052 did not read their values) |
| Spare inputs | THB socket; EXP1 header | PC4; EXP1_1 PB5, EXP1_2 PA15, EXP1_3 PA9, EXP1_5 PA10, EXP1_6 PB9, EXP1_7 PB8, EXP1_8 PD6 (EXP1_9 GND, EXP1_10 5 V) | — | PC4 [verified: same Klipper config, `sensor_pin: PC4`]; EXP1 aliases [verified: same config, `[board_pins]`, 2026-12-06]. The Neopixel port's pin is no longer listed: no page read gives it |

Pump, valve and lights go **off** on any firmware shutdown (`shutdown_value: 0`, finding T-0015). A card on the cup is then dropped: that is the designed behaviour and ICD-05 section 3.6 and the service state machine handle it.

### 3. Raspberry Pi 4 (S-001)

| Signal | Pi connection | Detail | Tag |
| --- | --- | --- | --- |
| Control board | USB (Pi USB-A to the board's micro-USB) | Klipper serial | ADR-0005 |
| Camera (S-002) | CSI socket, stock 15-pin cable | Cable path at most 150 mm; nothing flexes | [assumed] ADR-0013 |
| Vacuum sensor (S-010, MPRLS; **proposed: SparkFun SEN-16476 on a Qwiic to socket cable, no solder**, ADR-0019 decision 4, row `W20`) | I2C bus 1: pin 1 (3.3 V), pin 3 (SDA), pin 5 (SCL), **pin 14 (GND)**; address 0x18 | Read by the service, not by Klipper. Ground moved from pin 6 by T-0142: the screen's power plug covers pins 2, 4 and 6 | address [verified in ADR-0002]; 3.3 V logic compatibility [assumed] ADR-0012; pin 14 is a ground on the 40-pin header [verified: gpiozero 2.0.1 `gpiozero/pins/data.py` `PI4_J8`, 2026-12-06] (was `[assumed]`: the maker's pinout is a picture) |
| Touch screen, picture and touch (Raspberry Pi Touch Display 2, 5-inch, ADR-0025; register row to come, T-0143) | The DSI socket, labelled `DISPLAY` on a Pi 4; a 15-way to 15-way flat cable, metal contacts towards the Ethernet and USB-A ports | Touch travels in the same flat cable ("DSI Connector (carries video and touch data)"), so I2C bus 1 on the header is untouched. A Pi 4 has one display socket and one camera socket, so the camera keeps its own | [verified: docs source above, 2026-12-05]; one DSI and one CSI port [verified: https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/RP-008344-DS-2-raspberry-pi-4-product-brief.pdf, 2026-12-05] ("2-lane MIPI DSI display port", "2-lane MIPI CSI camera port") |
| Touch screen, power | The maker's three-pin GPIO power cable, in one plug: **pin 2 red (5 V), pin 4 covered and unused, pin 6 black (GND)**; the small end goes to socket `J1` on the screen | Plugged as supplied, never re-pinned. Pins 2, 4 and 6 are the screen's and nothing else's. "Connecting the power cable incorrectly can damage the display" | [verified: docs source above, 2026-12-05] ("the red cable connecting to pin 2 (top-right), and the black cable (ground) connecting to pin 6"; "the three-pin end of the GPIO power cable") |
| **Tray 28 seated** (lowest pocket id of the three trays) | **GPIO 17 (pin 11)** with the Pi's pull-up; its switch's other wire to **GND pin 9** | One switch per tray, one input each (T-0069, ADR-0016 Amendment 4 D3). The switch's contact that is **closed while its tray is home**: low = seated; high = out, or a broken wire. Settles conflict 5 | pin numbers [verified: gpiozero 2.0.1 `gpiozero/pins/data.py`, table `PI4_J8`, read 2026-12-06]; which tray takes which pin `[assumed]`, order of pocket ids |
| **Tray 29 seated** | **GPIO 27 (pin 13)**, other wire to **GND pin 20** | as above | same |
| **Tray 30 seated** | **GPIO 22 (pin 15)**, other wire to **GND pin 25** | as above | same |

Header pins in use: 1, 3, 5, 14 (sensor); 2, 4, 6 (screen); 9, 11, 13, 15, 20, 25 (trays: each switch has its own
ground pin, so the six wires go to six pins with no splice). Every other pin is free. Pin 14 is a ground
[verified: gpiozero 2.0.1 `PI4_J8`, "14: GND", 2026-12-06], which closes the B-001 meter check that T-0142 asked for.

### 3a. The Pi's 5 V budget

| Load on the Pi's 5.1 V, 3.0 A supply | Current | Tag |
| --- | --- | --- |
| Pi 4 board, typical when busy | 0.60 A | [verified: https://github.com/raspberrypi/documentation/blob/dca9d9cedacc285d6376b89a3079dfea04a304d2/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc, 2026-12-05] ("Typical bare-board active current consumption": 600mA for Raspberry Pi 4 Model B) |
| Touch screen, 5-inch | 0.28 A | [derived] from 1.4 W [verified: https://pip-assets.raspberrypi.com/categories/1083-raspberry-pi-touch-display-2/documents/RP-010430-MM-1-touch-display-2-5-inch-product-brief.pdf, 2026-12-05] at 5.1 V; the brief also gives "LED backlight supply 5 V at 250 mA" and "TFT supply 3.3 V at 55 mA" |
| Camera Module 3 | 0.25 A | [assumed] allowance; no maker figure read |
| USB link to the control board, vacuum sensor | 0.10 A | [assumed] allowance; the board is powered from 24 V, the sensor takes about 1 mA |
| Headroom for recognition bursts above "typical" | 0.65 A | [assumed] allowance |
| **Total** | **about 1.9 A of 3.0 A (63 %)**; 1.25 A without the burst allowance | [derived] |

The same page limits USB peripherals on a Pi 4 to 1.2 A ("Maximum total USB peripheral current draw" 1.2A) and
recommends the 3 A supply for a Pi 4 [verified: power-supplies.adoc above, 2026-12-05]; nothing here draws more than
0.1 A from USB. B-001 measures the real current with the screen lit and recognition running.

### 4. Moving cables (rewritten for ADR-0027 by T-0071)

Since ADR-0027 the track motor rides the cart, so **every moving wire leaves the starter's base through one track
loop**, then the mast loop, then (cup switch only) the beam loop. Inside a rolling loop the cable length does not
change with the cart's position, so **one set of lengths serves 2, 3 and 4 columns** (the chain is 600 mm for all
three, ADR-0027 section 4).

| Run | Carries | Size | Tag |
| --- | --- | --- | --- |
| Track loop, flat on the starter's base floor: fixed end at x 425 (lane y 85 to 100), moving run in the trough's front lane (y 138 to 153) | **Track, lift and reach motor leads (12 wires); Y, Z, cup and wall-end switch pairs (8 wires)**; vacuum tube | 600 mm chain, R 26.5 | ADR-0027 section 4 [derived there] |
| Mast loop, in the corridor behind the screw, foot on the cart | Reach motor lead; Y, Z and cup switch pairs; tube | 10 mm chain, 20 mm radius; 333 mm of cable for a 230 mm rise (below) | ADR-0016 [assumed]; length [derived: `lanes/elec/scripts/cable_runs.py`] |
| Beam loop, inside the 15 mm band | Cup switch pair, tube | 249 mm of cable for the 117 mm reach | same |
| Vacuum tube, pump to cup (S-011) | — | 2.0 m, 4 mm OD | ADR-0002 |

**Wire lengths, board to part** [derived: `python3 lanes/elec/scripts/cable_runs.py`, routing factor swept 1.15 to
1.45 on the free runs, plus 100 mm for ends; the board where section 7 proposes it]:

| Wire | Through | At ×1.3 | Buy or cut |
| --- | --- | --- | --- |
| Track motor X | track loop | 1,047 mm | **1,200 mm** |
| Lift motor Z | track loop | 955 mm | **1,100 mm** |
| Wall-end switch | track loop | 908 mm | 1,050 mm |
| Reach motor Y | track, mast | 1,373 mm | **1,550 mm** |
| Y home switch | track, mast | 1,353 mm | 1,500 mm |
| Z home switch | track, mast | 1,393 mm | 1,550 mm |
| Cup switch | track, mast, beam | 1,591 mm | 1,750 mm |

**No motor's own lead reaches.** The 17HS19-2004S1 comes with 1 m [verified, ADR-0005]; the lift is 100 mm short,
the track motor 200 mm. The NEMA 11's lead length was not read `[assumed]` shorter. So each motor gets a bought
extension or a longer detachable lead (proposed to `bom`; not priced here). Switch pairs are cut from hook-up wire.

No camera, display, I2C or USB cable moves (ADR-0013). The X home switch is fixed in the tower base; its pair runs
along the base's front compartments to the board, 616 mm Manhattan, about 0.8 m at ×1.3 `[derived from assumed]`, and moves nothing.

### 5. Fixed flat cables from the Pi (the box the Pi must sit in)

| Run | Cable | Routed length allowed | Tag |
| --- | --- | --- | --- |
| Pi CSI to camera (S-002) | Camera's own cable | at most 150 mm, as section 3 | [assumed] ADR-0013 |
| Pi DSI to the screen on the tower front | **A bought 15-way, 16 mm wide flat cable, 457 mm (18 in)**, sold "for Raspberry Pi Camera or Display" | at most 457 mm | sold in 50 mm to 2 m, 457 mm at $2.50 [verified: https://www.adafruit.com/products/2087, 2026-12-05]; stock of the 457 mm option not read `[assumed]`; that it carries the Touch Display 2 cleanly at this length `[assumed]`: Adafruit documents it only as a replacement for "the stock 150mm long flex cable from a ... Raspberry Pi Display", and B-001 checks it |

The flat cable in the screen's box will not do: its length is published nowhere (maker's brief, documentation and
launch post read), and the maker's own words are that it is for a Pi mounted on the screen's back: "If you don't want
to mount your device to the display, you might need a longer FFC cable" [verified: docs source above, 2026-12-05].
Here the Pi must sit near the camera in the base, so a longer cable is part of the build.

**The box.** With the camera's 150 mm and the screen's 457 mm, the Pi's centre must lie in **X 30 to 80, Y 95 to
190, board flat in base 1** (cad's wall frame: front face Y −3, tower X −120 to 0), in at least one quarter turn of
the board (T-0159: "whichever way suits" overstated it). **X ≥ 30 is a limit of its own, not a result of the sweep:**
the Pi stays in base 1, out of the tower base, and base 1's inner wall at X 3 plus half the board's 56 mm width puts
its centre at X 31 or more. Every grid point of the box works at every routing factor and screen height swept, with
the sockets where the Pi 4's mechanical drawing puts them (DSI 4 mm from the SD-card edge and 28 mm up from the
HDMI edge; CSI at 46.5 and 11.5) and the cables leaving at Z −28, the top of the Pi on T-0089's shelf (T-0159). That holds across a routing allowance of 1.15 to 1.45 times the straight line plus 10 mm at each socket, and
for the screen's socket anywhere from Z 50 to Z 120 on the tower front at X −60 [derived:
`lanes/elec/scripts/pi_reach.py`, with the camera where `demo/components.json` draws it, X 36, Y 145.5, Z 24.25].
T-0089's place (X 60, Y 98, rotation 0) works in every case.
**Where it is drawn today (X 36, Y 72) the camera's 150 mm fails at the larger routing allowances: the Pi moves
back.** The camera's cable, not the screen's, sets the box; if T-0088 moves the photo station, re-run the script.
With a 300 mm cable the box shrinks to X 30 to 50, Y 80 to 115 and fails outright at the 1.45 allowance; the
supplied cable, if it is about 200 mm `[assumed]`, cannot reach from any spot that also suits the camera.

### 6. The cover loop (ADR-0018, ADR-0027 section 6)

One input, `^PA0` (section 2). Every cover sensor and every column joint is in series on one pair of wires; the
board's pull-up holds the input high, and the loop pulls it to ground only while it is whole.

| Item | Decision | Tag |
| --- | --- | --- |
| Meaning | **Low = every cover on and every column joined, the cap in place.** High = a cover off, a joint apart, the cap off, or a broken wire. Fails safe | [derived] |
| Sensor type | A **two-wire contact closed by its own cover's sensing magnet** (a reed). A Hall sensor needs three wires and its open-drain outputs cannot be chained in series, so it is out. The part, the sensing magnet and the seat on each cover are T-0071's child task (`lanes/elec/findings/T-0071.md`, Proposed next tasks) | [derived] |
| Current | 3.3 V over the pull-up: about 0.7 mA `[derived from assumed 4.7 kΩ]`. Every contact in the loop must be good for a dry circuit at that current; reeds are, a power contact may not be | [assumed] |
| Topology, starter | Board → tower lid and back-cover sensors → starter's lid and back-cover sensors → **out leg** of joint contact 1 … | [derived] |
| Topology, each add-on | Out leg in at its left joint → its own lid sensor → its own back-cover sensor → out leg of its right joint. Return leg passes straight through, right joint to left joint. **No other part, no power** (R15) | [derived] |
| Topology, cap | A link joins out leg to return leg. Cap off = loop open | ADR-0027 section 6 |
| Joint contact | **Adafruit 5467**, a magnetic 6-pogo-pin connector, 2.2 mm pitch, sold as a matching pair ("Comes with two halves"), $7.95, 5 in stock. Pins 1 and 2 carry the loop's out and return; **pins 3 to 6 are spare** for ADR-0027's identity line. One pair per joint: **3 for the MVP (N = 3), 4 at most** | [verified: https://www.adafruit.com/product/5467, 2026-12-06]; current rating not stated on Adafruit's, Core Electronics' or DigiKey's page (all read 2026-12-06): **[assumed] adequate at 0.7 mA**, and the dry-circuit question goes to the bench |
| Second source | Attend 303D-D080M02, 2-position magnetic spring contact, through hole, $6.92, 211 in stock. Whether one part number is both halves was not stated | [verified: https://www.digikey.com/en/products/detail/attend-technology/303D-D080M02/21650138, 2026-12-06]; mating half [assumed] |
| Firmware | `[gcode_button cover_loop]` on `^PA0`; no move starts while it reads high (ADR-0018, proposed to `fw`) | proposed |
| Bench | Loop resistance through three mated joints, 20 mate cycles each, stays under 100 Ω; the input reads high within 0.5 s of any cover lifting | proposed to `qa`, threshold [assumed] |

### 7. Where the electrical parts sit in the starter (proposed to `cad`, T-0089)

Frame as section 5. ADR-0027 keeps the floor between y 85 and 153 clear for the track loop (17 mm high) and allows a
deck 20 mm up over y 85 to 128.

| Part | Proposed place | Why | Tag |
| --- | --- | --- | --- |
| Control board (S-017) | **Base 2, front compartment**, centre about X 360, Y 41, Z −54, long side along X, on printed standoffs at its mounting holes (below) | Nearest the track loop's fixed end (x 425): 161 mm of free wire at ×1.3 | place [assumed]; holes [verified: maker's SIZE drawing, T-0159] |
| Raspberry Pi 4 (S-001) | **Base 1, on the deck**, centre about X 55, Y 95, Z −40, long side along X, turned half a turn from the script's reference (rotation 2) | The section 5 box needs Y ≥ 95, which is over the loop: at Z −55 the Pi would sit in the loop's keep-out. On the deck both flat cables reach at every routing factor and screen height swept (9 of 9 cases with the 457 mm cable) | [derived: `pi_reach.fits()` at deck height, this run]; deck height ADR-0027 [assumed] |
| 24 V barrel-jack adapter (S-033) | **Tower base, left end wall, front compartment**: centre about X −114, Y 30, Z −45, barrel pointing out (−X). The Pi's USB-C cord enters beside it | The left end never changes as columns are added (the right end does; the base 2 rear wall is in the trough the cart sweeps, ADR-0027 review). Both cords leave at one place. The 24 V pair runs along the front compartments to the board, 494 mm in a straight (Manhattan) line, about 0.64 m at ×1.3 [derived from assumed]: cut 0.75 m | [assumed]; that the tower base's front compartment is free at its left wall is T-0089's to check |
| Wire notches | One 10 × 6 mm notch at floor level in each side wall between tower base, base 1 and base 2, in the front compartment (y 20 to 60), for the 24 V pair, the X home pair and the tray wires | The track loop's own notch (y 85 to 153) must stay clear for the moving run | [assumed] |
| Tray switch wires | Along the IO bin's lintel to its tower end (T-0069), down the tower's fixed inner wall to the base, to the Pi: about 0.45 to 0.6 m a pair `[derived from assumed]` | No loop: trays and bins do not move with the retriever | [assumed] |

**The control board's mounting holes** [verified: `BTT E3 SKR MINI V3.0_SIZE_20220301.pdf` in
https://github.com/bigtreetech/BIGTREETECH-SKR-mini-E3 at d7fd822, rendered in CI by `.github/workflows/elec-board.yml`
and read 2026-12-06, T-0159]. Five holes, measured from the board's left edge (the POWER and HB terminals' end) and
bottom edge (the edge with the terminals and the endstop sockets), board 103.75 × 70.25 mm, component side up:

| Hole | X | Y | Drawing's figures |
| --- | --- | --- | --- |
| Top left | 23.39 | 67.03 | "23.39" from the left; "3.22" down from the top edge |
| Top right | 85.55 | 67.23 | "18.20" from the right; "3.02" down from the top |
| Left | 5.53 | 32.05 | "5.53"; "32.05" |
| Middle | 37.34 | 29.41 | "37.34"; "29.41" |
| Bottom right | 101.22 | 2.56 | "2.53" from the right; "2.56" up |

The drawing gives no hole diameter; drawn rings read about 3 mm across, so M3 `[assumed]`. Four standoffs at the
outer holes (top left, top right, left, bottom right) are enough `[assumed]`; the middle one may be left empty. The maker's STEP model has none of these five holes; its two 3.1 mm holes at X 21.2 and
61.2, Y 51.7 (40 mm apart, finding T-0052) are the plated holes between the XM/YM and ZM/EM drivers, not mounts.

### 8. The wiring table (ADR-0019)

One row per lead. The **label** is printed and wrapped on **both ends** of the lead (ADR-0019 decision 5); the
guide's wiring step is "match the label to the socket". Sizes, connectors and the fuse are ADR-0019 decisions 1 to
3; lengths are section 4's (buy or cut), or section 7's for fixed runs. "Pigtail" is a pre-crimped plug with a short
lead, joined to the run by a WAGO 221 lever connector at a fixed end; no lever connector rides in a cable chain.
Board plug styles are `[assumed]` JST-XH 2.54 (B-002 stage 1 confirms by eye before anything is cut).

**Rules that sit above the table:** nothing is soldered except the switch wires (ADR-0019 decision 6); **the light
strip never goes on a fan output** — FAN1 feeds the regulator, the regulator feeds the strip; nothing but the Pi's own
loads is powered from the Pi; pins 2, 4 and 6 of the Pi's header are the screen's plug and nothing else's; every lead
is wired with both plugs out of the wall.

**Power**

| Label | From | To | Wire | Current | Connector each end | Length | Tag |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `W01 24V` | 24 V adapter S-018, barrel plug | Jack adapter S-033 (tower base, left end wall) → **fuse F1, 4 A ATO** in an inline holder → board `POWER IN` | 18 AWG red (+) / black (−) | about 1.9 A; at most 5.6 A before the adapter hiccups | barrel plug; jack's screw terminals; holder leads into the jack's + terminal and a 221-412; screw terminals at the board | 0.75 m cut | current [derived from assumed loads] T-0052; trip [verified: GST90A datasheet, ADR-0019] |
| `W02 PI-5V` | Pi supply S-029 | Pi USB-C | supply's own cord | up to 3.0 A (budget 1.9 A, section 3a) | USB-C | as supplied | section 3a |

**Motors** (bought 2 m cables, XH 4-pin at the board, 6-pin at the motor; slack coiled at the board end; all three
through the track loop)

| Label | Board socket | Motor | Run current (fw sets it) | Needs | Tag |
| --- | --- | --- | --- | --- | --- |
| `W03 XM` | XM | Track X, riding the cart (ADR-0027 Amendment 1) | about 1.0 A RMS | 1,200 mm | current [assumed] section 2; motor-side socket [assumed], ADR-0019 decision 3 |
| `W04 ZAM` | ZAM | Lift Z | about 0.31 A RMS | 1,100 mm | T-0052 [assumed] |
| `W05 YM` | YM | Reach Y, NEMA 11; also through the mast loop | 0.5 A RMS | 1,550 mm | section 2 [assumed]; if its lead is fixed, four 221-412s on the lift carriage |

**Switched 24 V outputs** (fixed, in base 2 and base 1)

| Label | Board socket | Load | Wire | Current | Connector | Tag |
| --- | --- | --- | --- | --- | --- | --- |
| `W06 E0` | E0 heater, screw terminals | Pump (S-007), its own leads, lengthened if short with 22 AWG through two 221-412s | 22 AWG | 0.50 A | screw terminals | [assumed] 12 W; B-002 step 3 |
| `W07 FAN0` | FAN0 | Valve (S-007) | 22 AWG | 0.21 A | 2-pin pigtail + two 221-412 | [assumed] 5 W; same |
| `W08 FAN1` | FAN1 | Regulator **Mean Well DDR-15G-5**, input terminals | 22 AWG | 0.08 A at 24 V | 2-pin pigtail; regulator's screw terminals | [derived] T-0052 |
| `W09 5V-LIGHT` | Regulator output +V / −V | Two light-strip pieces (S-004) by their clip connectors S-030 | 22 AWG to two 221-413s, then the clips' own 15 cm leads | 0.32 A at 5 V | screw terminals; 221-413; clip | [derived] ADR-0012 |

**Board inputs** (24 AWG high-flex pairs; each switch's two wires soldered to its lugs, ADR-0019 decision 6)

| Label | Board socket, pin | Switch, contact | Through | Length | Current | Tag |
| --- | --- | --- | --- | --- | --- | --- |
| `W10 XSTOP` | X-STOP, PC0 | X home, normally closed | fixed, base front compartments | 0.8 m | about 1 mA | section 4 [derived from assumed] |
| `W11 YSTOP` | Y-STOP, PC1 | Y home, normally closed | track, mast | 1,500 mm | same | section 4 |
| `W12 ZSTOP` | Z-STOP, PC2 | Z home, normally closed | track, mast | 1,550 mm | same | section 4 |
| `W13 PROBE-CUP` | Z-probe header pins 1 (PC14) and 2 (GND); one 5-pin pigtail shared with `W14` | Cup switch, normally closed | track, mast, beam | 1,750 mm | same | section 2 |
| `W14 PROBE-END` | Z-probe header pins 3 (PA1) and 5 (GND), same 5-pin pigtail | Wall-end switch, normally closed | track | 1,050 mm | same | section 2 |
| `W15 TH0-COVER` | TH0, PA0 | Cover loop: sensors and joint contacts in series (section 6) | fixed, then through the joints | per T-0178 | about 0.7 mA | section 6 |

**Pi** (fixed; nothing moves)

| Label | Pi connection | To | Cable | Current | Tag |
| --- | --- | --- | --- | --- | --- |
| `W16 USB` | USB-A | Board Micro-B | 0.5 m USB data cable; board's `USB_PWR` jumper **off** | data only | T-0052 |
| `W17 CSI` | CSI socket | Camera S-002 | camera's own flat cable, at most 150 mm | — | section 5 |
| `W18 DSI` | DSI socket (`DISPLAY`) | Screen | 457 mm flat cable | — | section 5 |
| `W19 SCREEN-5V` | Header pins **2 (red, 5 V), 4 (covered, unused), 6 (black, GND)** | Screen socket J1 | the maker's three-pin cable, as supplied | 0.28 A | section 3 |
| `W20 SENSOR` | Header pins **1 (red, 3.3 V), 3 (blue, SDA), 5 (yellow, SCL), 14 (black, GND)** | Vacuum sensor, **SparkFun Qwiic MicroPressure SEN-16476** (proposed to replace S-010, ADR-0019 decision 4) | Qwiic to female-socket cable CAB-17261, 150 mm, four separate sockets; no join | small `[assumed]` | ADR-0019 decision 4; the sensor sits within 150 mm of the header |
| `W21 TRAY-A` | Header pins **11 (GPIO 17)** and **9 (GND)** | Tray seated switch, first tray (section 3), closed when home | female-socket jumper wires, folded into two 221-412s, then a 24 AWG pair, 0.45–0.6 m | under 0.1 mA (Pi pull-up, about 50 kΩ `[assumed]`) | section 3 |
| `W22 TRAY-B` | Pins **13 (GPIO 27)** and **20 (GND)** | Second tray | same | same | same |
| `W23 TRAY-C` | Pins **15 (GPIO 22)** and **25 (GND)** | Third tray | same | same | same |

Spare and unwired: motor socket EM, outputs HB and FAN2, input THB, header EXP1. Labels go A, B, C for the trays
rather than tray numbers, because the numbering moved with ADR-0027; which physical tray is A follows section 3.

## Verification

- `simulation/klipper` (T-0040): the firmware config built from section 2 must load in Klipper's batch mode in CI.
- Bench: B-002 step 3 (pump and valve current), B-001 (lights), B-002 stage 2 (motor, switch and probe wiring on the lift rig).
- Bench, screen (to add to B-001, T-0146): the screen shows the desktop and answers touch on the 457 mm cable with the
  motors running; current on the Pi's supply with the screen lit and recognition running.
- `python3 lanes/elec/scripts/pi_reach.py`: re-run whenever the photo station, the Pi or the screen moves.
- To add at F2: a check that every pin in the firmware config appears in section 2 and nowhere twice.

## Open in this draft

Settled by T-0087 (ADR-0019, section 8): the regulator (Mean Well DDR-15G-5 on FAN1), the fuse, wire sizes and connectors; the sensor's 3.3 V (SparkFun's board takes 1.8–3.6 V). Still open: the board's plug styles (XH 2.54 `[assumed]`, B-002 stage 1); whether the motors' leads detach at the motor; the switches' solder lugs (ADR-0019 decision 6); the mains cord (unpriced, ADR-0005).
The screen socket's height (T-0144 draws it at Z 70 `[assumed]`); the camera's current; the board's hole diameter.
The cover sensor part, its sensing magnet and its seat on each cover (T-0071's child task). Whether PA1 reaches the
Z-probe header unbuffered, and the TH0 socket's pull-up and filter values (B-002 stage 1). The motor extensions (bom).

## Change log

- 2026-12-04, T-0023: first draft.
- 2026-12-05, T-0142: the touch screen (ADR-0025): DSI socket, power plug on pins 2, 4, 6, its draw on the Pi's
  supply (section 3a), a 457 mm display cable and the box the Pi must sit in (section 5). The vacuum sensor's ground
  moves from pin 6 to pin 14.
- 2026-12-06, T-0071: ADR-0027 and T-0069 brought in. Three tray inputs on GPIO 17, 27, 22 (was one series loop);
  the wall-end switch on PA1 and the cover loop on PA0 (section 6); the NEMA 11 reach motor; section 4 rewritten for
  one track loop with wire lengths; section 7 proposes the board, Pi and jack places. Pin 14 is now verified as ground.
- 2026-12-06, T-0087: section 8, the wiring table (23 labelled leads with sizes, currents, connectors, lengths);
  one 4 A fuse at the jack; the regulator named; the vacuum sensor proposed as SparkFun SEN-16476 (no solder).
- 2026-12-06, T-0159: section 5 states the X ≥ 30 limit and "at least one quarter turn"; the Pi 4's socket positions
  from its mechanical drawing; section 7 gains the control board's five mounting holes from the maker's SIZE drawing.
