# ICD-02: Electrical — supplies, channels, signals, cables

Status: **Frozen** (gate G2, 2026-12-28, R-20261228-1511-synthesizer: names, shapes, frames and pin tables change only by an ADR naming every lane affected; a bench measurement may replace an `[assumed]` value with one change-log line; tuning values stay outside the freeze: ADR-0021 decision 5, `README.md`). Before the freeze: Draft (T-0023, 2026-12-04; screen added by T-0142, 2026-12-05; ADR-0027 inputs and loops by T-0071, 2026-12-06; wiring table, fuse and sizes by T-0087 (ADR-0019), 2026-12-06; switch polarity, fuse curve and wire sizes revised by T-0194, 2026-12-10; section 7 pointed at the drawn bases by T-0243, 2026-12-13; the track motor's new part and place, the T-0089 places and every lead length by T-0179, 2026-12-10; frozen at G2). **Draft, ready to freeze** (T-0300, 2026-12-25: every frozen-type row of finding T-0154 is closed; what "Open in this draft" lists is values and drawings, no name, pin or frame) · Owner lane: `elec` · Consumer lanes: `fw`, `mech`, `cad`, `app`, `bom`, `docs`, `sim`

Drafted by `sys` from ADR-0005, ADR-0012, ADR-0013 and ADR-0016. Nothing here has been wired. `elec` owns this file
from here on. Part IDs follow ADR-0012.

## What crosses this boundary

Which supply feeds what, which board connector or Pi pin each motor, output and switch uses, and how long the moving
cables are. `fw` writes the Klipper config from it, `app` reads the Pi-side signals, `cad` routes the cables.

## Definition

### 1. Supplies

| Supply | Feeds | Rating | Tag |
| --- | --- | --- | --- |
| Mean Well GST90A24-P1M (S-018) | Control board, three motors, pump, valve, lights (through a regulator) | 24 V, 90 W; budget about **45 W (1.9 A), 50 % spare**: track and reach motor 20, lift motor 4, pump 12, valve 5, lights 1.4 (1.2 W through the regulator at 85 %), board 3 = 45.4 W (T-0240; 46 W before with 1.6 W of lights, 55 W in ADR-0005 at first) | [derived from assumed loads] ADR-0005, `lanes/elec/findings/T-0052.md`, lights `lanes/vision/findings/T-0208.md` |
| Official Raspberry Pi USB-C supply | Pi 4 and its own loads: camera, vacuum sensor, **touch screen** (section 3a) | 5.1 V, 3.0 A; budget about 1.9 A with the burst allowance (63 % used), 1.25 A without (section 3a) | rating [verified: https://www.raspberrypi.com/products/type-c-power-supply/, 2026-12-01] via finding T-0053; budget [derived from partly assumed loads] section 3a |

Two wall plugs (judgment call C-05). Nothing but the Pi's own loads is powered from the Pi; the light strip never is
(ADR-0012). The screen (ADR-0025) is one of the Pi's own loads: the maker powers it from the Pi's header and gives it
no other power input ("Powered directly by the host Raspberry Pi device, requiring no separate power supply"
[verified: https://github.com/raspberrypi/documentation/blob/dca9d9cedacc285d6376b89a3079dfea04a304d2/documentation/asciidoc/accessories/touch-display-2/, 2026-12-05]). No third plug.

### 2. Control board channels (BIGTREETECH SKR Mini E3 V3.0, S-017)

Connector names and pins as ADR-0005 took them from the board documentation and the stock Klipper config. Motor pins
are Klipper v0.14.0's (the pinned tag, `c9559fa`) `config/generic-bigtreetech-skr-mini-e3-v3.0.cfg` [measured: printed
by CI job 145169161018, 2026-12-04; read from the tag by T-0099, 2026-12-06]; `simulation/klipper/check_pins.py`
holds the pin file to this table in CI (`sim-klipper`, `fw-board`). **Run and hold currents are the ones `fw` writes
in the pin file**; Klipper programs the nearest setting its TMC2209 arithmetic allows (`lanes/elec/scripts/lift_current.py`
`klipper_choice`), given in brackets.

| Function | Connector | Klipper pin | Load | Tag |
| --- | --- | --- | --- | --- |
| Track X motor, **riding the cart** (ADR-0027 Amendment 1: axis X +85.85 from the mast, Y_bin 203, shaft down, body Z_bin −42 to −3, 3 mm under the bins' floor); lead through the track loop | XM | step PB13, dir PB12, enable PB14; driver address 0 | **StepperOnline 17HS15-1504S1 (S-047): 45 N cm, 1.5 A rated, 2.3 Ω.** **Run 0.8 A RMS (0.795), hold 0.4 A (0.398)** (T-0179): 23.9 N at the pinion moving, 11.9 N standing, against 5.8 N needed; 0.73 W standing still, a quarter of the 2.91 W it would make held at run current | motor [verified: https://www.omc-stepperonline.com/17hs15-1504s-x1.html, series table, **the S1's own row**: 45 Ncm, 2.3 ohms, 1.5 A, 39 mm, read again 2026-12-25; the S1's own page refuses automated reads]; currents [assumed] until B-002 stage 2; held against Klipper's advice, because this motor stands still 3 mm under a PLA floor: 0.4 A keeps its case at 46 °C or less in a 35 °C room where run current could reach 80, and the step to it moves the cart about 0.02 mm (ADR-0005 Amendment 3; `fw` puts it at 0.02 to 0.04, T-0201); force and heat [derived from assumed: `lanes/elec/scripts/track_current.py`] |
| Reach Y motor, riding the lift carriage; lead through the track and mast loops | YM | step PB10, dir PB2, enable PB11; driver address 2 | **11HS20-0674S (NEMA 11), 0.67 A rated** (ADR-0016 Amendment 3, T-0055); run **0.5 A** RMS (0.490), no hold current | rating [verified in finding T-0055]; run current [assumed] (75 % of rated) |
| Lift Z motor, riding the cart; lead through the track loop | ZAM | step PB0, dir PC5, enable PB1; driver address 1 | 17HS19-2004S1 (S-026), 2.0 A rated; **run 0.31 A RMS (Klipper programs 0.306 A, cs 9)**, no hold current. One number: T-0159's 0.337 A is the next setting up (cs 10) and is not used | motor [verified: https://omc-stepperonline.com/nema-17-bipolar-59ncm-84oz-in-2a-42x48mm-4-wires-w-1m-cable-and-connector.html, register S-026, 2026-12-05]; current [assumed] T-0052, window in `lift_current.py` |
| Spare motor channel | EM | step PB3, dir PB4, enable PD1; driver address 3 | — | spare |
| Vacuum pump (S-007) | E0 heater | PC8 | 24 V, 12 W allowed; the pump takes 0.17 A, 5 W; **its supply on/off only, never PWM** (brushless); **it has five wires**, its own speed wire among them: section 8 | [verified: https://shop12456.sfstatic.io/upload_dir/shop/slangepumper/catalogues/Kamoer-OEM-Catalogue-2025.pdf, 2026-12-29] (power, p. 30), [verified: https://www.electronicscomp.com/kamoer-24v-0.17a-1100ml-min-mini-vacuum-pump, 2026-12-29] (current); its current at the start [assumed] under 0.5 A, B-002 step 3 measures |
| Vent valve (S-089) | FAN0 | PC6 | 24 V, 5 W allowed; the valve takes 0.028 A, 0.67 W | [verified: https://www.clippard.com/part/EV-3-24, 2026-12-29] |
| Camera lights (S-004) | FAN1 | PC7 | 5 V strip, two 75 mm pieces, **1.2 W (0.24 A at 5 V)**, through the 24 V → 5 V regulator Mean Well DDR-15G-5 (S-057); **on/off only, never PWM** (ADR-0019 decision 10) | [derived: 0.15 m at the 8 W/m of register row S-004; `lanes/vision/findings/T-0208.md`]; regulator ADR-0019 decision 4 |
| Spare outputs | HB bed, FAN2 | PC9, PB15 | — | spare |
| X home switch (S-015), fixed on its stem in the tower base at the well: case centre (X −74.45, Y 181.1, Z 0.25), its lugs at (X −79, Y 181.1, Z 0.25), away from the cart; wire fixed in the tower base's floor channel (section 7), no loop; normally closed | X-STOP | `^PC0` | about 0.1 mA | place [derived from CAD: `cad/parts/_xhome.py`, findings T-0373, T-0379; was (−77.5, 186, −20), T-0110]; polarity above |
| Y home switch (S-015), on the root block at the tower side of the beam, in front of the Z home switch (holes' line X −25.65 from the mast, Y 168.7 to 174.5, b + 2.0 to b + 14.8; lugs toward the tower); rides the lift; normally closed | Y-STOP | `^PC1` | about 0.1 mA | [derived from assumed] ADR-0016 Amendment 4 D6 (T-0417); polarity above |
| Z home switch (S-015), beside the beam's steel flat; rides the lift (ADR-0020, ADR-0016 Amendment 4); normally closed | Z-STOP | `^PC2` | about 0.1 mA | [assumed] position from T-0069 |
| Cup contact switch (S-015), wired normally closed | Z-probe header, pins 1 (PC14) and 2 (GND) | `^PC14` | about 0.1 mA `[assumed]` (was "about 1 mA", unsourced) | header order "PC14, GND, PA1, PWR (5V+), GND", top to bottom [verified: https://tickets.th3dstudio.com/help-guides/article/skr-e3-mini-v3-0v3-0-1-pinout, 2026-12-06]; normally closed from B-002 |
| **Wall-end switch** (S-015, the eighth of ten: cup, three home, three trays, this one), **behind the track motor** (ADR-0027 Amendment 2, ICD-01 section 6: datum X +94.0, Y_bin 230.1 to 235.9, Z_bin −14.8 to −2.0); meets the cap's striker leaf; its wires follow the motor's leads to the loop arm; wired normally closed like the home switches | Z-probe header, pins 3 (PA1, the "servo signal") and 5 (GND); same 5-pin plug as the cup switch | **`^PA1`** (pull-up, no invert, as the home switches; was `^!PA1`, which read a broken wire as "not pressed": T-0169, T-0194) | about 0.1 mA | PA1 on that header [verified: same page, 2026-12-06]; that PA1 reaches the header with no buffer or series part `[assumed]`; B-002 stage 1 checks it reads a switch. Fallback if not: EXP1_1 (PB5) |
| **Cover loop** (section 6): every cover sensor and every joint in series; closed = all covers on and the wall joined | TH0 thermistor socket, two pins | `^PA0` | about 0.7 mA through the loop at 3.3 V | PA0 is TH0's pin [verified: Klipper config/generic-bigtreetech-skr-mini-e3-v3.0.cfg, `sensor_pin: PA0`, at the pinned tag v0.14.0 `c9559fa` via T-0099, 2026-12-06; first read at f7e0207 by T-0071]; the socket's pull-up of about 4.7 kΩ to 3.3 V and its filter capacitor `[assumed]` (usual for a thermistor input; T-0052 did not read their values) |
| Spare inputs | THB socket; EXP1 header | PC4; EXP1_1 PB5, EXP1_2 PA15, EXP1_3 PA9, EXP1_5 PA10, EXP1_6 PB9, EXP1_7 PB8, EXP1_8 PD6 (EXP1_9 GND, EXP1_10 5 V) | — | PC4 [verified: same Klipper config at `c9559fa`, `sensor_pin: PC4`, 2026-12-06]; EXP1 aliases [verified: same config, `[board_pins]`, 2026-12-06]. The Neopixel port's pin is no longer listed: no page read gives it |

The four TMC2209 drivers share one UART: `uart_pin` and `tx_pin` are the two pins of that bus, given in the pin file's
`[tmc2209]` sections rather than as aliases, so they are written here and not as a table row (`check_pins.py` asks an
alias for every pin in the table) [same Klipper config, `c9559fa`].

**Switch polarity (ADR-0019 decision 11, T-0194).** Every switch on the board is wired on its common and normally-closed
lugs between the input and ground, and is configured with a pull-up and **no** invert: `^PC0`, `^PC1`, `^PC2`, `^PC14`,
`^PA1`, and `machine.cfg` reads them so (T-0244; `check_pins.py` fails if the two part), as Klipper's stock config for this board writes its end stops [verified: Klipper v0.14.0 `c9559fa`
`config/generic-bigtreetech-skr-mini-e3-v3.0.cfg` `endstop_pin: ^PC0`, and `klippy/mcu.py` lines 388 and 411: triggered
when the pin reads high, read 2026-12-10]. At rest the input reads low; **pressed, or with a broken wire or a lost
plug, it reads triggered**. The cover loop is `^PA0` the same way (high = open). Until
T-0244 `machine.cfg` had `^!` on these five pins, the opposite. The current through a closed switch is about 0.07 to 0.1 mA (the controller's
pull-up, 30 to 50 kΩ `[assumed]`), under the D2F-01's 1 mA reference minimum (ADR-0019 decision 9).

Pump, valve and lights go **off** on any firmware shutdown (`shutdown_value: 0`, finding T-0015). A card on the cup is then dropped: that is the designed behaviour and ICD-05 section 3.6 and the service state machine handle it.

### 3. Raspberry Pi 4 (S-001)

| Signal | Pi connection | Detail | Tag |
| --- | --- | --- | --- |
| Control board | USB (Pi USB-A to the board's micro-USB) | Klipper serial | [assumed] ADR-0005 (the board's USB serial is Klipper's usual link) |
| Camera (S-002) | CSI socket, the camera's own 15-way flat cable, **200 mm** | **Route at most 190 mm** (the 200 mm cable less 10 mm kept slack to plug both ends; was 150 mm, "the shorter of the two published stock lengths", ADR-0013); nothing flexes. As routed today 164 to 180 mm (section 5) | 200 mm [verified: https://pip-assets.raspberrypi.com/categories/786-raspberry-pi-camera-module-3/documents/RP-008146-DS-1-standard-camera-cable-200mm-reference-drawing.pdf, 2026-12-11, T-0217]; slack [assumed] |
| Vacuum sensor (S-010, MPRLS; **proposed: SparkFun SEN-16476 on a Qwiic to socket cable, no solder**, ADR-0019 decision 4, row `W20`) | I2C bus 1: pin 1 (3.3 V), pin 3 (SDA), pin 5 (SCL), **pin 14 (GND)**; address 0x18 | Read by the service, not by Klipper. Ground moved from pin 6 by T-0142: the screen's power plug covers pins 2, 4 and 6 | address [verified in ADR-0002]; 3.3 V logic compatibility [assumed] ADR-0012; pin 14 is a ground on the 40-pin header [verified: gpiozero 2.0.1 `gpiozero/pins/data.py` `PI4_J8`, 2026-12-06] (was `[assumed]`: the maker's pinout is a picture) |
| Touch screen, picture and touch (Raspberry Pi Touch Display 2, 5-inch, ADR-0025; register row to come, T-0143) | The DSI socket, labelled `DISPLAY` on a Pi 4; a 15-way to 15-way flat cable, metal contacts towards the Ethernet and USB-A ports | Touch travels in the same flat cable ("DSI Connector (carries video and touch data)"), so I2C bus 1 on the header is untouched. A Pi 4 has one display socket and one camera socket, so the camera keeps its own | [verified: docs source above, 2026-12-05]; one DSI and one CSI port [verified: https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/RP-008344-DS-2-raspberry-pi-4-product-brief.pdf, 2026-12-05] ("2-lane MIPI DSI display port", "2-lane MIPI CSI camera port") |
| Touch screen, power | The maker's three-pin GPIO power cable, in one plug: **pin 2 red (5 V), pin 4 covered and unused, pin 6 black (GND)**; the small end goes to socket `J1` on the screen | Plugged as supplied, or lengthened by two jumper wires plugged between it and the pins (S-094, row `W19`; pin 4 then stays bare), never re-pinned. Pins 2, 4 and 6 are the screen's and nothing else's. "Connecting the power cable incorrectly can damage the display" | [verified: docs source above, 2026-12-05] ("the red cable connecting to pin 2 (top-right), and the black cable (ground) connecting to pin 6"; "the three-pin end of the GPIO power cable") |
| **Tray 10 seated** (the feed tray: top level, front row, pocket column 0; ICD-01 section 3 numbers the trays 10, 11, 12 by pocket column) | **GPIO 17 (pin 11)** with the Pi's pull-up; its switch's other wire to **GND pin 9** | One switch per tray, one input each (T-0069, ADR-0016 Amendment 4 D3). The switch's contact that is **closed while its tray is home**: low = seated; high = out, or a broken wire. Settles conflict 5 | pin numbers [verified: gpiozero 2.0.1 `gpiozero/pins/data.py`, table `PI4_J8`, read 2026-12-06]; which tray takes which pin `[assumed]`, in order of pocket column (T-0179) |
| **Tray 11 seated** (retrieved tray, pocket column 1) | **GPIO 27 (pin 13)**, other wire to **GND pin 20** | as above | same as tray 10 |
| **Tray 12 seated** (reject tray, pocket column 2) | **GPIO 22 (pin 15)**, other wire to **GND pin 25** | as above | same as tray 10 |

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
0.1 A from USB. **The first measurement of these allowances is TH-E2 (d)** (`lanes/qa/thresholds.md`, B-001 Part C,
T-0146): the Pi's 5 V current with screen, browser, camera and recognition running, peak ≤ 1.9 A and `get_throttled`
`0x0`. Until it is recorded, every `[assumed]` row above stands.

### 4. Moving cables (rewritten for ADR-0027 by T-0071; regenerated for ADR-0027 Amendments 1 and 2 and T-0089 by T-0179; the two chains as cad draws them, T-0422; as bought, T-0445)

Since ADR-0027 the track motor rides the cart, so **every moving wire leaves the starter's base through one track
loop**, then the mast loop, then (cup switch only) the beam loop. Inside a rolling loop the cable length does not
change with the cart's position, so **one set of lengths serves 2, 3 and 4 columns** (the chain is 600 mm for all
three, ADR-0027 section 4).

| Run | Carries | Size | Tag |
| --- | --- | --- | --- |
| Track loop, flat on the starter's base floor: fixed end at x 416, y 94.2, tied up under the board's deck; moving run along y 143.4 in the trough's front lane; **moving end at X +61 from the mast, y 143.4**, tied under the loop arm (P-034) on the cart; both mouths face the cap | **Track, lift and reach motor leads (12 wires); Y, Z, cup and wall-end switch pairs (8 wires)**; vacuum tube | 600 mm of 10 × 10 mm chain, R 24.6 as drawn (rated R18); it lies on the floor, its middle at z −58.3 | drawn as bought (`cad/parts/_loops.py`, T-0406, T-0445) [derived from CAD]: S-039, 15 × 17.4 mm outside, pitch 20 [verified: finding T-0423, 2026-12-24] |
| Mast loop, standing over the track motor beside the reach motor, bend up: fixed end at X +101, y 209, z 19.3 on its foot (P-035) on the cart; moving end at X +71, b − 31.7 on the reach motor mount's tongue; both mouths face down (`b`: the underside of the beam band, 41.8 to 183.1) | Reach motor lead (4 wires); Y, Z and cup switch pairs (6 wires); tube. **Nothing more goes in** (below) | 217.1 mm of 7 × 7 mm chain, R 15; 257 mm of cable with 20 mm at each end | drawn as bought (T-0406, T-0445) [derived from CAD]: S-083, 10 × 13 mm outside, pitch 16.7, 13 links [verified: https://blog.igus.ca/wp-content/uploads/2025/11/EZ-Chain-2025.pdf, 2026-12-25]. Was a 10 mm chain of 20 mm radius behind the lift screw, where no chain fits (ADR-0016, note of 2026-12-24) |
| Beam loop, R 12.5 (T-0165; was 15), and the way round the pick head: from the cable post over the flat's right edge at y 208.6, across at y 196 between its two screws to X −12.5, forward on the left, round, and back along the right side to the clip on the head (T-0558, T-0586, T-0600) | Cup switch pair, tube | 339.7 mm of tube from the post to the fitting's mouth, 13.3 mm more to its stop; the pair 390 mm from the post to the switch's lugs. The same at every reach | [derived from CAD: `cad/parts/_head_tube.py`, measured by `cable_runs.py`]; the bow's 40.0 mm [assumed until B-002]. Was 241 mm, which ended at the head's edge (T-0587) |
| Vacuum tube, tee to cup (S-011), one piece | — | 1,894 mm at ×1.3, 2,050 mm to cut; **cut 2.1 m**, 4 mm OD, and shorten it at the tee once it lies (guide step 17.9). It is counted from the stop in the tee to the stop in the head's fitting. The same at 2, 3 and 4 columns, since both chains are. The short pieces between pump, valve, tee and sensor are extra | [derived from assumed: `cable_runs.py` `tube_run()`, T-0240, T-0587]. ADR-0027 section 4's 2,022 mm was ADR-0002's sum plus a column's 216 mm, from before the loops were drawn |

**Wire lengths, board to part** [derived: `python3 lanes/elec/scripts/cable_runs.py`, routing factor swept 1.15 to
1.45 on the free runs and a third of that spread on the ways over the cart and the lift, whose corners are given below; plus 100 mm for ends]:

| Wire | Through | At ×1.3 | Buy or cut |
| --- | --- | --- | --- |
| Track motor X (17HS15-1504S1, its connector on the front face, toward the arm `[assumed]`) | track loop | 953 mm | **1,100 mm** (was 1,150) |
| Lift motor Z (its connector on the front face, over the rack's curb `[assumed]`) | track loop | 1,136 mm | **1,300 mm** (was 1,200) |
| Wall-end switch, behind the track motor | track loop | 1,096 mm | 1,250 mm |
| Reach motor Y | track, mast | 1,498 mm | **1,650 mm** (was 1,600) |
| Y home switch (in the seat T-0417 gives it) | track, mast | 1,731 mm | **1,900 mm** (was 1,550; 1,950 until T-0445) |
| Z home switch | track, mast | 1,702 mm | **1,900 mm** (was 1,600) |
| Cup switch | track, mast, beam, round the head | 1,991 mm | **2,150 mm** (was 2,050 until T-0587) |

What rides the lift grew most: the mast loop itself takes 76 mm less, but its foot stands on the far side of the track motor, and
from its moving end the wires go round in front of the chain and over the belt to the beam's root, which the old figures took as 50 to 100 mm.

**The way over the cart, from the loop arm to the mast loop's foot (T-0422; tied down all the way since T-0443)** [derived from CAD:
`WAY` in `cable_runs.py`; CI fails when a part cad draws comes into it]. X from the mast; the tube's middle, with 2 mm round it. Every
tie is an S-076; each goes round the cables from above or behind, so no plug is threaded through anything:

| Stretch | Where | What holds it |
| --- | --- | --- |
| Up beside the loop arm | from the chain's mouth, round a 10 mm bend, up at X +71 to z −5.5 | two ties hooked together round the arm's leg (guide step 16.7; one closes round 65 mm only, T-0424) |
| Over the track rail | z −5.5, between the rail (−11) and the bins' floor (0), beside the arm's beam. **Laid flat, two wires high at most** | two ties hooked together round the arm's beam (about 85 mm round, T-0424), both heads at the side: 0.9 mm is left above and below |
| Down and through the slot | down at y 178.75 between rail and track motor to z −33, then back between the arm's post (X +57) and the track motor (X +64.7): 7.7 mm wide, enough for a tie round the bundle. **The tube on top, the wires under it** | the next row's first tie, 4 mm behind the post |
| Under the reach motor | beside the arm's foot, on the track motor mount's arm, the tube at z −33; the reach motor comes down to 9.8 mm over it at the lift's lowest | two ties, at y 196.5 and 211, each down a slot in the arm's foot (P-034) and out through a groove under its edge |
| Behind the track motor | y 235, up at X +81 to z 4, over the wall-end switch to X +101, forward and up into the foot's mouth | two ties, at z −23.5 and −10.5, round the tab on the wall-end web (track motor mount): the bundle ends 5 mm from the switch's lugs. Then one at y 219 round the plate of the mast loop's foot (P-035) |

The track motor's lead leaves this way in front of its motor; the lift motor's goes down with the rest, then toward the tower along
y 180.3, z −40, under the cart's rear wheels; the wall-end pair leaves it behind the track motor, between the tab's two ties.

**The way on the lift, from the mast loop's mouth to the beam (T-0443)** [derived from CAD: `LIFT_WAY`, `TO_HOMES`; CI holds it, at every
height of the lift, to the bins, the top guide rail, the mast chain, the cart and the lift's own parts, and `beam_root.cable_check()` to the
drive and the switches]. Heights from `b`. **The cables rise in front of the mast chain, not behind the reach motor mount**: there the top
guide rail (y 219 to 239, from z 180) stands in the way once the lift is high.

| Stretch | Where | What holds it |
| --- | --- | --- |
| Out of the chain and up | from the mouth (X +71, y 209) round the tube's 10 mm, toward the cap and the front, up at X +88.5, y 198.75 to b − 4 | the chain's own ties and the next row's |
| Over the reach motor mount | toward the tower at y 198.75, on the mount's tab and plate, over its two front screws' heads | one tie at X +69.5 round the mount's tab (P-029), flush in its nicks |
| Over the belt | rising from X +45 to b + 11.5, y 210, over the belt's front strand; **tube and wires side by side, 4 mm high** | one tie round the top of the post between the belt's strands on the root block (P-028), X +24.75; it ends at b + 14.6, the beam band at b + 15 |
| Tube and cup switch pair | from the post onto the beam's flat, over its right edge at y 208.6, past X +10.5 at y 200, across between the flat's two screws at y 196 to its left side, into the beam loop: the **fixed side is the left one**, the side that moves with the head the right one | the clip at the head (tube); the pair is taped to the tube |
| Y and Z home pairs | behind the flat's end (y 212.8), over the left column, down to the block's top and forward at X −18.2 | one tie through the slanted slot in the block's corner, X −18, y 205.5 |
| Y home pair, on | round the back of the lift switch's cradle and forward along the foot of its ear, X −28, b + 0.5 to b + 3.5: 2.9 mm under the key that turns that switch's screws | — : 40 mm to its lugs |

The reach motor's own lead goes back under the chain's tongue and behind its motor (y 229.5), over the track motor; it is 80 mm long
there and tied to nothing but the chain [plug's place assumed].

**What goes into the 7 × 7 mm chain** [derived: `lanes/elec/scripts/chain_fill.py`]: the tube (4 mm, S-011) and ten wires at S-068's
1.51 mm fill 62 % of it and go in with 5 % round each; a maker of such chains asks for 10 % round a cable [verified:
https://blog.igus.eu/knowledge-base/how-much-clearance-space-should-i-leave-in-the-e-chain/, 2026-12-24]. At 10 % they go in once the
reach motor's four wires are 1.45 mm or less, which the cable's page does not say. **So the chain is full and all ten stay. If those
wires measure more than 1.45 mm, one wire leaves: the Z home switch's ground, bridged from the Y home switch's C lug beside it** (a
break still reads "pressed" on both). The track loop is 48 % full and has its 10 %.

**No motor's own lead reaches.** The 17HS19-2004S1 (lift) comes with 1 m [verified: https://omc-stepperonline.com/nema-17-bipolar-59ncm-84oz-in-2a-42x48mm-4-wires-w-1m-cable-and-connector.html, register S-026, 2026-12-05], 300 mm short; the
17HS15-1504S1 (track) with about 1,000 mm `[assumed]`, from its title "w/ 1m Cable & Connector" and its sibling, the X1: "Lead Length:
1000mm" [verified: https://www.omc-stepperonline.com/17hs15-1504s-x1.html, 2026-12-25] (the S1's own page refuses automated reads, and the
series table there has no column for it), 100 mm short; the NEMA 11's lead length was
not read `[assumed]` shorter. So, as ADR-0019 decision 3 already has it, each motor gets **one bought 2,000 mm cable,
XH2.54 4-pin at the board to the motor's 6-pin socket**, its slack coiled at the board end:

| Lead | Motor | Needs (worst routing + 100 mm) | Bought | Slack coiled at the board |
| --- | --- | --- | --- | --- |
| `W03 XM` | Track, 17HS15-1504S1 | 1,100 mm | 2,000 mm | 900 mm |
| `W04 ZAM` | Lift, 17HS19-2004S1 | 1,300 mm | 2,000 mm | 700 mm |
| `W05 YM` | Reach, 11HS20-0674S | 1,650 mm | 2,000 mm | 350 mm |

Three cables, 2,000 mm each (register S-064). 1,650 mm is the longest need, so a 1.5 m cable is
too short for the reach and 2 m is the shortest stock length that serves all three `[assumed: 1, 1.5 and 2 m are the
usual lengths]`. If the track motor's socket is not the 6-pin kind, its 1 m lead is joined to the cut end of the 2 m
cable by four 221-412s on the cart, as the NEMA 11's already may be (section 8). Switch pairs are cut from hook-up wire.

No camera, display, I2C or USB cable moves (ADR-0013). The X home switch is fixed in the tower base; its pair runs in
the groove in the tower base's floor along the outer wall and under the rail's end stop (`XHOME`, drawn by T-0183),
then along the floor wire lane and through the two wire notches to the board: 1,190 mm at ×1.3, **cut 1,450 mm**
(T-0243; was 1,300 mm before the notches were drawn at y 30 to 40) [derived from assumed: `cable_runs.py`
`fixed_runs()`, section 7]. From the lugs it goes round the back of the stem's head and down between its legs, as cad draws it
(`_xhome.py` `WIRE_PATH`, T-0379); that way and the groove take a third of the routing spread, as the drawn ways over the cart do (T-0240).

### 5. Fixed flat cables from the Pi (the box the Pi must sit in)

| Run | Cable | Routed length allowed | Tag |
| --- | --- | --- | --- |
| Pi CSI to camera (S-002) | Camera's own cable, 200 mm (RP-008146) | at most 190 mm, as section 3 | 200 mm [verified: section 3]; 10 mm slack [assumed] |
| Pi DSI to the screen on the tower front | **A bought 15-way, 16 mm wide flat cable, 457 mm (18 in)** (S-056), sold "for Raspberry Pi Camera or Display" | at most 457 mm | sold in 50 mm to 2 m, 457 mm among them [verified: https://www.adafruit.com/products/2087, 2026-12-05]; that it carries the Touch Display 2 cleanly at this length `[assumed]`: Adafruit documents it only as a replacement for "the stock 150mm long flex cable from a ... Raspberry Pi Display", and B-001 checks it |

The flat cable in the screen's box will not do: its length is published nowhere (maker's brief, documentation and
launch post read), and the maker's own words are that it is for a Pi mounted on the screen's back: "If you don't want
to mount your device to the display, you might need a longer FFC cable" [verified: docs source above, 2026-12-05].
Here the Pi must sit near the camera in the base, so a longer cable is part of the build.

**The camera cable's route and length (T-0272; the route as T-0274 drew it).** The whole cable is a drawn part,
`camera_cable` (ADR-0013 Amendment 3; `photo_station.cable_route()` inside bin00, `_camera_cable.py` below its floor).
From the camera's socket it is folded beside the camera at the socket's own height, runs forward about 17 mm **over** bay
1's floor and drops straight through `CAM_SLOT`: **60.11 mm** to the floor's underside at (56.5, 116.5, 0). Below the floor
it goes straight down, forward along y over the Pi, is folded once more to turn along x, and goes down into the CSI socket,
which it leaves at **z −37.0** (the Pi on its 3 mm standoffs (2 before T-0412) on the deck, a 1.5 mm board `[assumed]`, the socket 5.5 mm tall
`[verified: RP-008343, T-0159]`). With the Pi where cad's `PI_HOLES` put it (centre (60, 98), rotation 0, camera socket at
(64, 81.5)) that run is 37.0 down + 35.0 forward + 7.5 across = **79.5 mm**. Adding 4 mm inside each socket and 16 mm for the
two folds `[assumed, as T-0269]`, the cable uses:

| Slack factor on the run below the floor `[assumed]` | Used | Spare of 200 mm | Limit 190 mm |
| --- | --- | --- | --- |
| 1.0 (taut) | 163.6 mm | 36.4 mm | met |
| 1.1 | 171.6 mm | 28.4 mm | met |
| 1.2 (a loop to plug it) | 179.5 mm | 20.5 mm | met |

[derived from assumed: `python3 lanes/elec/scripts/pi_reach.py`; `--test` (CI `cad`) holds the 60.11 mm to cad's route and
the worst case under 190 mm]. As cad draws it, with no allowance, it is 147.7 mm. **The old 150 mm limit** ("the shorter of
the two published stock lengths", ADR-0013) is met by none of the three; the camera bought and drawn, the Camera Module 3,
comes with 200 mm, so no other cable is needed.

**Its bends are two cases:**

- **Every bend: 4 mm radius or more** `[assumed for RP-008146]`. No maker's bend radius for this cable was found; a comparable
  1 mm pitch flat cable is qualified "folded manually at +180° over a 4.00mm (.157") radius" [verified: Molex Premo-Flex,
  https://www.digikey.at/en/htmldatasheets/production/1640662/0/0/1/0982660435, 2026-12-13].
- **The two 45° folds are not bends of that rule:** each is pressed flat once, at assembly, never opened again, and lies at
  least 2.8 mm from a socket `[assumed]` until B-001 shows whether the cable takes them (T-0274).

**The box.** The camera's socket may be at most **88.2 mm** from the slot's foot by that right-angle route at the worst
slack factor, which is **dx + dy ≤ 51.2 mm in plan** from (56.5, 116.5) at z −37.0; the Pi as drawn uses 42.5. With the
screen's 457 mm as well (routing allowance 1.15 to 1.45 times the straight line plus 10 mm a socket, the screen's
socket anywhere from Z 50 to 120 on the tower front at X −60), the Pi's centre may be anywhere on the swept grid in
**X 32.5 to 122.5, Y 52.5 to 182.5, board flat in base 1, X ≥ 31**, in at least one quarter turn (1,218 grid points;
the region is a diamond about the slot, not a rectangle: the script tests a place exactly). **X ≥ 31 is a limit of its
own, not a result of the sweep:** the Pi stays in base 1, out of the tower base, and base 1's inner wall at X 3 plus
half the board's 56 mm width puts its centre at X 31 or more (T-0179). **The drawn place (60, 98), rotation 0, works in
every case.** (The box before T-0272, X 31 to 80, Y 95 to 190, was set by a straight line from the camera and a 150 mm
limit; it no longer applies.) With a 300 mm screen cable the places that work at every routing factor and screen height
shrink to **X 32.5 to 45, Y 62.5 to 92.5 (43 grid points)**, and the drawn place is not among them; the supplied
cable, if it is about 200 mm `[assumed]`, cannot reach from any spot that also suits the camera. If the photo station,
`CAM_SLOT`, the Pi or the screen moves, re-run the script.

### 6. The cover loop (ADR-0018, ADR-0027 section 6)

One input, `^PA0` (section 2). Every cover sensor and every column joint is in series on one pair of wires; the
board's pull-up holds the input high, and the loop pulls it to ground only while it is whole.

| Item | Decision | Tag |
| --- | --- | --- |
| Meaning | **Low = every cover on and every column joined, the cap in place.** High = a cover off, a joint apart, a post's plug apart, the cap off, or a broken wire. Fails safe | [derived] |
| Sensor type | A **two-wire contact closed by its own cover's sensing magnet** (a reed). A Hall sensor needs three wires and its open-drain outputs cannot be chained in series, so it is out | [derived] |
| Sensor part (T-0178) | **Littelfuse 59010-1-T-02-F** (S-042): normally open, 3.0 mm × 9.0 mm body (a 3 mm hole takes it), sensitivity T (pull-in 10–15 AT), activate distance with the 57020 actuator **4.5 mm nominal** on the maker's product page, **4.9 mm average** in the datasheet; release distance not published; switching 0.35 A DC, 175 V DC, 5 W, contact resistance at most 0.55 Ω; leads 300 mm of 30 AWG 7/38 PTFE, untinned (termination F). Buy **10**: 2N + 2 per wall, eight for the MVP, ten at four columns | [verified: https://www.mouser.com/datasheet/2/240/Littelfuse_Reed_Sensors_59010_Datasheet.pdf-934398.pdf, rev. 02/08/19, read 2026-12-10]; 4.5 mm [verified: https://littelfuse.com/products/sensors/speed-sensors/reed-sensors/59010/59010-1-t, 2026-12-13, T-0275] |
| Sensing magnet | **One 6 × 3 mm N48 disc per cover (S-041, the covers' own magnet)**, glued in the cover, axis toward the reed: in a **lid** (bin, tower, cap) **3.0 mm along the reed from its centre** (1.5 mm in from the end), its face **0.9 mm above the lid's underside** (a 3.9 mm blind seat, 1.1 mm skin; T-0275, was over the end and 0.1 mm); in a **back cover** over one end (4.5 mm), as before. Eight for the MVP: S-041 goes from 38 used to 46 of 50 | [verified: register S-041]; place [derived: `lanes/elec/scripts/cover_sensor.py`] |
| Places (proposed to `cad`; wall frame, x0 = 216 × column) | **Bin lid**: reed axis along x, centre (x0 + 176, 8, 198.3), in a 3.2 mm pocket in the top of the top bin's lintel, its top 0.2 mm under the face the lid lands on; magnet in the lid's underside at (x0 + 179, 8), its face 0.9 mm up (T-0275; was x0 + 180.5, 0.1 mm). **Back cover**: reed in the top rail's rear slot, centre (x0 + 108, 235.6, 190), pressed up under the slot's lips by a printed clip, `bin_reed_holder` (T-0308; pinched out from behind with its back cover off), half way between the keepers; magnet in the back cover's boss at (x0 + 112.5, y 240.6, z 190). **Tower and cap lids**: reed in a 9 mm corner boss behind the front wall, 8.5 mm in from the outer wall's outer face, y 4.5; magnet in the lid 3.0 mm further in, its face 0.9 mm up (T-0275; was 4.5 mm) | [derived: `cover_sensor.py`]; seats drawn by T-0270 and T-0308, their fits [assumed] |
| Proof the places work | Every reed closes with its cover on, with the cover 1 mm off in x and y and 0.5 mm high, at three times the class's 15 AT and above the strongest actuator the 57020 could hold; and opens with its cover off with every other magnet (keepers, pairs, trays, joint contacts, the other sensing magnets) summed at worst polarity under half its lowest release. MVP: own 145 to 232 A against neighbours at most 0.17 A; lowest release 5.3 A (T-0275 moved the lids' magnets: was 145 to 324 A). Swept at 2, 3, 4 columns, cap 50 and 82 mm, blade span 5 to 8 mm: all pass. Anything else near a reed must stay under 0.48 mT along it | [derived from verified: `python3 lanes/elec/scripts/cover_sensor.py`]; release ratio from the 59020 [assumed] |
| Lift that opens a reed (T-0275, T-0283) | **A cover lifted 15 mm opens its reed**, for every pull-in from 16.6 to 112 A of potential difference (the class's 10–15 AT read through the 57020 actuator) and blade spans 5 to 8 mm, with every other magnet against it, the cover's own holding pairs included; worst 14.0 mm (back cover, weakest reed). Coming down, the weakest reed closes again 7.6 to 7.8 mm up. **What the 15 mm rests on: that the unnamed magnet inside the 57020 is at least 0.25 T `[assumed]`.** That sets the 16.6 A. Taking the class's 10 to 15 ampere-turns as the potential difference directly, a reed opens at 14.4 to 18.2 mm for a 10 A reed and 12.4 to 15.3 mm for a 15 A one: 15 mm does not cover that reading. **10 mm is not claimed**: it needs a pull-in of at least 35.2 A. Was 14 mm (T-0275), which left out the other magnets; 10 mm before that (T-0178, [assumed]) | [derived from verified and assumed: `python3 lanes/elec/scripts/cover_sensor.py`, CI `cad`; held to this row by `check_icd02.py`, CI `elec cables`]; pull-in 10–15 AT [verified: https://dtsheet.com/doc/1456652/datasheet, rev. 10/23/15, 2026-12-13]; release not published, the 59020's ratio [assumed]; the real gaps are contact physics, measured by B-002 step 43 |
| Keep-outs | No magnet within 10 mm of a reed's end except its own: a keeper there holds the reed shut (8.7 A against 5.3). Never put a reed in the rail's top slot: the lid's pair above holds it (12.8 A) | [derived: `cover_sensor.py`] |
| Current | 3.3 V over the pull-up: about 0.7 mA `[derived from assumed 4.7 kΩ]`. Every contact in the loop must be good for a dry circuit at that current; reeds are, a power contact may not be | [assumed] |
| Topology (T-0178) | A ring. **Tower**: its lid sensor joins its joint's out pins to its return pins (the tower is the left-hand end link). **Every bin column, the same harness**: out leg in at its left joint → its lid sensor → its back-cover sensor → out leg of its right joint; return leg straight through, right joint to left. **The board's column** (base 1, x 216 to 432): its return leg goes through the board instead, as `W15`. **Cap**: its lid sensor joins out to return (the right-hand end link). The tower has no back cover; it has its own rear wall | [derived] |
| Each add-on | The same harness as every bin column. **No other part but its plug (T-0362), no power** (R15) | [derived] |
| Cap off | The loop opens (its end link goes) | [derived] ADR-0027 section 6 |
| Joint contact | **Adafruit 5467** (S-051), a magnetic 6-pogo-pin connector, 2.2 mm pitch, sold as a matching pair ("Comes with two halves"). **The out leg uses the two outer pins (1 and 6) joined, the return leg the two middle pins (3 and 4) joined; 2 and 5 are spare** for ADR-0027's identity line. The assignment is the same seen from either face, so a half cannot be fitted the wrong way round, and each leg has two contacts in parallel (T-0178; was pins 1 and 2). **One pair at every joint, the tower's included: N + 1, four for the MVP, five at most** (T-0187 draws a seat on every joint face; was 3) | [verified: https://www.adafruit.com/product/5467, 2026-12-06]; current rating not stated on the maker's page or two shops' (all read 2026-12-06): **[assumed] adequate at 0.7 mA**, and the dry-circuit question goes to the bench |
| Second source | Attend 303D-D080M02, 2-position magnetic spring contact, through hole; not in the register. Whether one part number is both halves was not stated | [verified: https://www.digikey.com/en/products/detail/attend-technology/303D-D080M02/21650138, 2026-12-06]; mating half [assumed] |
| Wire (T-0178; as drawn, T-0289) | Fixed **28 AWG stranded single wires**. Per bin column: contact zone → groove in the top of the base's floor at x0 + 210 and up its rear wall (drawn by T-0309) → the **front** face of the joint frame's post, on the seam (x0 + 216, y 241 to 242.5) → along the strut's underside to the front → down into the top bin's lintel → the lid reed. The back reed's two wires run in the mouth of the rail's rear slot, in front of the right-hand keeper (`back_reed_wire_room()`), and cross to the post at z 190; one goes up to the strut, one straight down. **30 mm of slack** `[assumed]` in each of the strut's two wires, because the strut is laid 27 mm aside when a column is added (ADR-0027 Amendment 4): the out wire's folded in the pocket at the post's foot, the link's folded in the rail's slot between clip and keeper. Lengths by `cable_runs.py` (`cover_loop_runs()`, worst factor 1.45 + 100 mm; the base's two wires on the plug's lead and the return wire by the next row): **23 wires, 10.80 m for three columns; 2.65 m (six wires) per add-on; 13.45 m at four columns**, and the plugs' own leads (T-0581; was 10.75, 2.65 and 13.40 m). **Eight bridges of 25 mm** come on top, 0.2 m: the insulated wire from pin 1 to pin 6 behind each contact half (T-0385; two more an add-on) | places [derived from CAD: `bin_shell.py` `frame_channels()`]; lengths [derived from assumed routing factor and base route] |
| The base's two wires on the plug's lead (T-0400), and the return wire (T-0581) | **BL (left contact to the plug's lead) 350 mm, BR (right contact to it) 100 mm**, **Return (right contact to left) 350 mm**; BL and Return were 300 and 400 until T-0581. The lead's 325 mm already covers the way from the plug to the contact's side of the base, so BL has 222 mm left to go in the plain base, 270 in the board's and 278 in the Pi's, and BR 20 mm; Return has 202 mm in the plain base and 258 in the Pi's. **In the plain base BL and Return go straight across the floor from contact to contact. In the Pi's and the board's the regulator, the pump and the board's tray stand there: they are taped along the front face of the deck wall, close under its top edge, and round the front of its three posts, slantwise from post to wall where there is room** (T-0581). Taped down, nothing wanders: they are cut at the longest way as drawn + 50 mm, to 50 mm up, not at the worst factor + 100, and every base gets the same wire. A wire laid tight needs a little more: pressed into every corner of the posts it needs 36 mm more in the Pi base and 21 in the board's, which the cuts still cover (`laid_problems()`); BL at 300 mm did not. **Spare lies in flat loops: about 70 to 130 mm of BL, 90 to 150 of Return, 80 of BR.** As drawn (T-0309): **the floor groove ends at y 82, just in front of the track loop's room (y 85), not at the contact (y 67)**: the lead's joints fall 2.5 mm in front of a groove that ran to the contact, and their 15 mm sleeves are 2.2 mm across, too thick for 1.5 mm; in front of y 82 nothing that moves passes over the floor. The way as drawn leaves both cuts as they were | [derived from drawn and assumed places: `cable_runs.py` `deck_wall_way()`, `cut_groove()`, `lead_joint()`]; 50 mm [assumed] |
| Reed leads and their joints (T-0289) | Each reed's own 30 AWG leads are cut and soldered to the loop's wire at the bench. **Lid reeds: 60 mm. Back reeds: 40 mm**, which puts the joint at about x0 + 152, in the open slot between the clip (ends x0 + 125) and the keeper (from x0 + 174); at 60 mm it would lie on the keeper, where the way is 1.9 mm deep (T-0308). **A back reed's joints go under 3/32 in heat-shrink (S-080). A lid reed's do not: they lie in a 1.5 mm channel** (the strut's, at about y 32; the end corner's for the tower and the cap), and shrunk tubing is about 2.2 mm across, so it would hang 0.7 mm into the 0.9 to 1.9 mm the beam has under the strut. **Wrap each in two turns of polyimide tape instead: about 1.1 mm.** Lay it in the channel and draw a straight edge over it: nothing may stand out | keeper [derived from CAD: T-0308]; tubing 1.17 mm inside once shrunk, wall at least 0.50 mm [verified: https://www.aircraftspruce.ca/catalog/pdf/Kable_Kontrol_2-1_Ratio_Single_wall.pdf, 2026-12-23], S-080's own not read [assumed] the same; tape 0.07 mm [verified: https://multimedia.3m.com/mws/media/136011O/3m-polyimide-film-tape-5413-tds.pdf, 2026-12-23]; bare joint about 0.8 mm [assumed]; beam's room [derived: ICD-01 section 4, `lanes/mech/section_check.py`] |
| Order at a joint frame (T-0327, T-0289) | Over the top rail the strut's channel is a **tunnel** in the piece that stays (`bin_frame`), 3.0 × 1.5 mm, closed below by the rib. A 3 mm reed cannot pass it, nor can a sleeved joint. So: solder both loop wires to the **lid** reed, lead **both** through the tunnel from the front, and only then solder the link to the **back** reed, and L and R to the socket's half of the plug (T-0362) | [derived from CAD: `frame_channels()`; T-0327] |
| At the post's foot (T-0362) | **One plug a bin column: 3 in the MVP, 4 at four columns.** It joins the two wires that leave the post, L (to the lid reed) and R (to the back reed), to the two in the base that go to the left and the right contact. Part: **Molex 2181130204** (S-084), a ready-made PicoBlade lead, 2 pins at 1.25 mm, a socket on one end and a plug on the other, 28 AWG, 425 mm; one lead makes one plug. **Cut the 425 mm cable 100 mm from the socket: 325 mm stay on the plug.** The socket's half is soldered to L and R and taped in the post's channel, its joints under two turns of polyimide tape (no sleeve fits the 1.5 mm); the plug's half runs down the base's rear wall and along the floor groove, and is soldered to the base's two wires beside the contact, in the open, under heat-shrink. **The groove passes under the rack's curb and the seam saddle as two short tunnels: lead the bare end in from behind before it is soldered; no plug or sleeve passes them** (T-0309). All at the bench. Either wire of a pair may take either pin: the two are in series. **Order:** the base goes on with the plug's half hanging out over its rear wall, held there with a strip of tape; the bins; the post; then, from behind and before the back cover, the halves are joined in the fingers and laid into the pocket from its front, the plug between the two lower bars, its spare lead folded beside it, each wire slipped behind the bars from their free left ends (T-0309). Parted the same way: unhook the wires and take the plug out of the pocket first, then hold both housings, never the wires. The tower's and the cap's lid reeds need no plug: their groove is open all the way down and the reed goes into its seat from above, last, so both wires are soldered at both ends at the bench and hang from the base | part, length, gauge [verified: https://docs.rs-online.com/87f6/A700000007961164.pdf, read 2026-12-23]; contact at most 20 mΩ new, 40 mΩ after 30 matings, measured dry (20 mV, 10 mA at most), 1.0 A at 28 AWG [verified: https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/510/51021/510211010-PS-000.pdf?inline=, 2026-12-23; it names the socket's housing and board headers, that the wire-to-wire plug behaves the same is assumed]; 60 mm of spare lead a side [assumed] |
| The plug's room (T-0362; as drawn, T-0309) | A pocket in the post's foot, **8.0 mm wide × 4.0 mm deep × 55.0 mm tall**: x0 + 206 to 214, y 241 to 245, z 3 to 58, open to the front, its top running into the post's channel. Under it stands a 3 mm sole with a 4 × 2 mm notch in its front for the lead, over the base's channel: open at the foot, the post would stand on 6 mm² of the left-hand base, so it stands on 22. The right side runs out to x0 + 218 at 45 degrees, so the frame prints on its left face without support. Its left side is open only from y 241 to 244, where the back cover's edge closes it; a lip stands from y 244 to 247, so no light gets in. **Nothing may come in front of y 241: the mast passes at y 239 at every height**, so three printed bars across the front (z 7.5 to 12.5, 28 to 33, 48 to 53; y 241 to 242.2, free at their left ends, 1.8 mm to the lip) hold the plug and the folded lead, not tape alone. **Behind a bar the pocket is 2.8 mm deep: two wires, not the housing.** No room exists for a plug inside the base: the cart, the lift motor and the mast sweep it back to y 239 | mast and motor [derived from CAD: `simulation/blueprint/collide.py` `moving()`, 2026-12-23]; housing about 4.25 × 3.3 mm across [verified numbers: https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/510/51047/510470200_sd.pdf, 2026-12-23; which side each belongs to is read without the picture, assumed]; mated length about 12 mm [assumed]; the first bought lead is measured before the post is printed; sole and bars [derived from CAD: `bin_shell.py` `plug_pocket()`], their sizes [assumed] until the first frame is printed |
| A plug left apart (T-0362) | **Reads high, so nothing moves**, with both pins or either one open: L and R are each in series in the out leg | [derived: `cable_runs.py` `plug_problems()`, at 2, 3 and 4 columns, CI `elec cables`] |
| Channels (T-0272) | **As wide as the wires sharing a run lying side by side: 1.2 mm a wire plus 0.6 mm, 1.5 mm deep.** Run by run in the table below this one; no run carries more than two. The post is drawn 4.2 mm, for the three wires T-0272 counted: the third was the back reed's wire taken up to the strut and down again by the script, a detour no wire makes (T-0289). It stays as drawn, from the plug's pocket up (T-0309) | wire 1.2 mm over its insulation [verified: https://www.pololu.com/product/2610, 2026-12-11, T-0232, register S-077]; 0.6 mm of clearance and the depth [assumed] (print tolerance); counts [derived: `cable_runs.py` `channels()`] |
| Firmware | `[gcode_button cover_loop]` on `^PA0`; no move starts while it reads high (ADR-0018, proposed to `fw`) | [assumed] proposed to `fw` |
| Bench | Loop resistance through the MVP's four mated joints (N + 1, the tower's included; was "three"), 20 mate cycles each, stays under 100 Ω; the input reads high within 0.5 s of any cover lifting **15 mm** (the row above; was 14 mm, and 10 mm before that) | proposed to `qa`, threshold [assumed] |

**The loop's channels, run by run (T-0289).** `cable_runs.py` counts the wires from the same polylines it measures, and exits
non-zero if a width here, or as cad draws it, is too small for them; keep the row's shape when editing it.

| Run | Wires | Channel | Which wires, and who draws it |
| --- | --- | --- | --- |
| **Lintel** | 2 | 3.0 × 1.5 mm | out to the lid reed, link from it; `bin_shell.py` `CH_W["lintel"]` |
| **Strut** | 2 | 3.0 × 1.5 mm | the same two; `CH_W["strut"]`, taped in with polyimide tape where it crosses the open bins (C-1432) |
| **Post** | 2 | 4.2 × 1.5 mm | over z 190: out up, link down; under it: out up, back reed to the contact down; `CH_W["post"]` |
| **Rail's rear slot** | 2 | 3.0 × 1.5 mm | link to the back reed, back reed out; the slot's mouth past the keeper, `back_reed_wire_room()` |
| **Base's rear wall** | 2 | 3.0 × 1.5 mm | out up, back reed to the contact down; `bin_shell.py` `CH_W["base"]`, `base_channels()` |
| **Base's floor groove** | 2 | 3.0 × 1.5 mm | the same two, in the floor's top; 1.5 mm of the 3 mm floor is left; `CH_W["base"]`, from y 82 back |
| **End corner** | 2 | 3.0 × 1.5 mm | the tower's or the cap's lid reed, out and return; `CH_W["end"]`; it runs on down to the end base's floor (T-0309) |

From contact to contact across a base the out and the return wire run side by side (in the Pi base one over the other on the deck wall), and in the board's column `W15` beside
them where the two legs part; no channel is asked for there.

### 7. Where the electrical parts sit in the starter (drawn by `cad`, T-0183; this section rewritten by T-0243)

**This section decides no part's position.** ADR-0021 rule 4: a part's position is stated once, in cad. The few
coordinates repeated below (the loop's lanes and deck, the Pi's centre, the wire notches) are copies for the reader, and
where one differs from cad, cad is right; the floor wire lane is `elec`'s own, since nothing is drawn for it. Every seat below is
drawn in `cad/parts/bin_shell.py`, section "what stands in the bases", and named here by its constant; the bought
part standing in it is the `demo/components.json` entry named in the second column (`build.py` places it from cad's
seat). Read the figures there. What this section keeps is what `elec` needs of each place: which way a part faces,
which wires pass where, and the checks that hold the wiring to the drawing. Frame as section 5. ADR-0027 section 4
keeps the floor between y 85 and 153 clear for the track loop and a deck over y 85 to 128 (`DECK_*`, `LOOP_LANES_Y`);
no fixed wire runs in the loop's lanes or through the loop's notch. **The decks are plates of their own since T-0311**,
`bin_deck_pi` over base 1 and `bin_deck_board` over base 2, each on three screws; every seat on them is where it was. A 6 mm
rib stands along each deck's rear edge and along its front one, in base 1 only right of x 140 (`DECK_RIBS`), its top at z 29 of the
base (−41 in this frame): **a lead that comes onto a deck crosses over a rib, not through it.**

| Part | Drawn by (bin_shell.py) · component | What the wiring needs of it | Tag |
| --- | --- | --- | --- |
| Control board (S-017) | `BOARD_AT`, `BOARD_HOLES`, `BOARD_UNDER`; on the PETG tray `bin_board_tray` (`TRAY_*`), base 2 (`bin_base_board`), front compartment, held to the floor by two M3 × 8 beside the board (T-0412) · `board` | **POWER end toward the jack (−x), the terminal and endstop-socket edge to the front**, so `W01` and every input pair arrive from the floor wire lane without crossing the board. Four standoffs at the outer holes (below), the underside `BOARD_UNDER` over the PLA floor (RK-11). Base 2 is nearest the track loop's fixed end, so the moving leads' fixed run is short (section 4) | orientation and tray [judgment call: T-0183]; holes [verified: below]; gap [assumed] |
| Raspberry Pi 4 (S-001) | `PI_SHELF`, `PI_HOLES`, `PI_STANDOFF`; on base 1's deck plate (`bin_deck_pi`, T-0311) · `pi` | **Rotation 0**: USB and Ethernet end toward base 2 (+x), USB-C edge to the front, GPIO header at the back. Must lie inside section 5's box. `pi_reach.py` reads the place from cad's `PI_HOLES` (centre (60, 98): body 85 mm from 3.5 mm before the first hole column, T-0272) and checks both cables from it | box [derived: `pi_reach.py`, re-run 2026-12-13, T-0272]; seat [assumed] |
| 5 V regulator (S-057) | `REG_BODY`, `REG_FEET`, `REG_STOP`; base 1's front compartment, laid flat · `regulator` | Terminals at its two x ends: input (`W08`) from the lane at its left end, output (`W09`) to the two 221-413s in the floor comb beside it. **Printed face to the front, the DIN rail's feet to the back**, the only way it goes in (T-0552): 58.4 mm deep over its feet, from y 7. Its two front stops (`REG_FRONT`) stand in the case's own steps, not in front of it: the floor wire lane passes in front of the face, y 0 to 6 free as before. No stop stands beside the terminals or in front of their screws | size [verified: `cad/bought/ddr15g5.py`, the maker's sheet, 2026-12-30]; seat [assumed] |
| Vacuum sensor (S-049) | `SENSOR_C`, `SENSOR_HOLES`, `SENSOR_BOSS`; on base 1's deck plate (`bin_deck_pi`) · `vacuum-sensor` | Within the 150 mm of `W20`'s cable from the Pi's header | [assumed], as section 8 |
| 24 V jack adapter (S-033) | `JACK`, `JACK_RIBS` (an 11.4 mm hole with three ribs, 10.0 mm between them, T-0552), `JACK_BODY` (its cradle); tower base's left (outer) wall · `dc-jack` | Barrel out through the hole (no panel nut: the ribs grip the socket end, 10 to 11 mm by the seller's pictures), screw terminals at the body's inner end. The left end never changes as columns are added | hole and end [assumed], B-002 step 36 (k) |
| Pi's USB-C cord | `GROMMET`, beside the jack: a 15 × 9 mm slot, closed round the cord by the printed bung `bin_cord_bung` (T-0412) | Both cords leave at one place; the cord goes in **plug first**, through the slot and the tower base / base 1 notch (`PLUG_NOTCH`) to the Pi's USB-C edge, and the bung goes on last, from outside | plug 12 × 6.65 mm, 30 mm long before the cord bends [verified: `cad/bought/pi_supply_15w.py`, the maker's brief, 2026-12-30]; cord 4 mm [assumed] |
| Mains cord knockout | `KNOCKOUT` | ADR-0019 decision 5 | place [assumed] |
| Fuse holder (S-061, fuse S-062) | `FUSE`: a cradle with two cheeks in the tower base, between the jack and the notch | The holder lies in it; its leads go to the jack's + terminal and a 221-412 (`W01`) | holder size [assumed] 40 × 16 × 12 |
| Lever connectors | `LEVER_RACKS`, `LEVER_CELL`: three cells on base 1's floor beside the regulator, three at the left end of base 2's deck, x 233 to 276, y 94 to 118 (from x 238 until T-0562: the pump's tube turns into the valve between this comb and the motor cables' coil) | **A connector stands in its cell on its closed end, wires in from above** (T-0478: `LEVER_BODY`, `lever_checks()`). **Two cells of base 1's comb are `W09`'s two 221-413s.** **Six cells against ADR-0019's 29 to 39 connectors, six of them in the lift tower**: the rest lie loose in the compartments, tied to a wire either side `[assumed]` (finding T-0243 proposes more cells) | [assumed] |
| Wire notches | `WIRE_NOTCH`: 10 × 6 mm at floor level through every facing side wall of the starter, **at y 30 to 40** (between the tower base and base 1 `PLUG_NOTCH`, 16 × 10 mm at y 29 to 45, so the Pi cord's plug passes over the wires, T-0412): inside the y 20 to 60 band this section gave before T-0179, not on the y 0 to 6 lane T-0179 wrote, which cad did not take up | Tower base / base 1: `W01`, `W10`, the Pi's cord and the three tray pairs (about 31 mm² of wire in 60 `[derived from assumed outer diameters: 18 AWG 2.2, 24 AWG 1.3, cord 4 mm]`). Base 1 / base 2: `W01`, `W10`. Each pair leaves the floor wire lane `FIT_RESERVE` before the wall, crosses at y 35 and returns to the lane after it | [derived: `cable_runs.py` `fixed_runs()`] |
| Floor wire lane | y 0 to 6 along the front wall of the tower base and both bases: in front of the regulator, the pump's collars (`PUMP_FEET`) and the board's tray (`TRAY_RECT`), all drawn from y 6.5 or more | `W01` and `W10` lie in it between the notches | [derived from the drawing] |
| X home pair (`W10`) | `XHOME`, `XHOME_SWITCH_X`: a 3 × 2 mm groove **in** the tower base's floor (1 mm of floor under it) along the outer wall, under the rail's end stop, then across to the switch | **The two 24 AWG wires lie side by side, untwisted**: a twisted pair is about 3 mm tall in a 2 mm groove. The bought wire is 1.51 mm over its insulation (S-068), so two are 3.02 mm in the 3 mm: pressed in, silicone gives `[assumed]`. Tape or glue them in before the cart goes on; the lowest thing on the cart passes at z −62, 2 mm over the z −64 that cad keeps clear and 5 mm over the floor's top at −67 `[derived: bin_shell.py XHOME]` | [derived: T-0183's first build: a rib on the floor met the drop bracket] |
| Camera cable (`W17`) | `CAM_SLOT` in `bin_shell_cam` (bay 1's floor); route `cad/parts/photo_station.py` `cable_route()` | The 16 mm flat cable and, beside it, in the slot's left 7 mm, the light strips' four 24 AWG wires (`W09`, T-0478). From the slot's foot the cable goes down, forward over the Pi and across to its CSI socket: 164 to 180 mm of the 200 mm cable in all (section 5) | slot [assumed]; length [derived from assumed: `pi_reach.py`, T-0274's route] |
| Pump, valve, tee (S-007, S-089, S-014) | `PUMP_FEET` (rubber feet in collars), `STRAPS` (the places of the valve and the tee on base 2's deck plate `bin_deck_board`: `tee_seat()` and the slots of `tee_ties()` for the tee, `VALVE_HOLES` for the valve's two #6-32 screws, F-029, from below) · `pump`, `valve`, `tee` | **The pump's red wire goes to plus, never the other way round** (a brushless motor; five wires, section 8 says where each goes; the colours are the photographed pump's, B-002 step 1 reads ours; the old set's "polarity does not matter" is void since T-0534). The valve is a plain coil: either wire to plus `[assumed]`. `W06` and `W07` from the board's E0 and FAN0 run along base 2's front compartment; nothing crosses a notch | [assumed] B-002 measures the parts |
| Tray switch wires (`W21` to `W23`), **two halves joined in the lift tower** (T-0400) | the input/output bin's lintel hollow (T-0165); the lift tower's front inner corner, x −12, y 8 | **Half 1**, laid while the bases are open: Pi's header → past the Pi's left end → tower base / base 1 notch → up the corner, its free ends 60 mm over the lower tower segment's top edge. **Half 2**, soldered to the switch: up the lug shaft into the hollow (z 170 up), along it to the bin's left end, out into the tower. **Joined there by six 221-412s after the input/output bin is on and before the top tower segment (guide steps 18.8: the first halves led up; 23.4: the bin is on; 23.7: the join; 23.10: the top segment)**, in the open, then tied to each other and hung in the corner; later reached from above with the tower's lid off. Nothing that moves comes in front of y 18.5 (`BEAM_TIP_Y`). **The way is drawn (T-0415)**: a gap 14.4 × 8 mm under each web (x 72 and 144), a hole 10 × 8 mm in the bin's left end, all from z 170 up, and a ramp at each switch window; the wires lie on the hollow's floor. One pair passes x 144, two pass x 72, three leave the bin. No loop: trays and bins do not move with the retriever | [derived from drawn and assumed places: `cable_runs.py` `tray_runs()`]; the corner and the lever connectors' room there [assumed] |

**What a person reaches with the machine closed (T-0300).** Only two of the covers that come off by hand lead into the bases: a back cover
and the lift tower's lid. `python3 lanes/elec/scripts/base_access.py` computes the figures from cad's seats and `check_icd02.py` holds
this table to it. Both plugs are out first, and the retriever is rolled by hand to the second bin column: at home it stands in the tower and its
cable chain lies in the opening beside the Pi. "In reach" means fingertips at most 70 mm past an opening `[assumed]`; whether they
can also grip there stays `[assumed]` until the first build. **The control board and both ends of the USB cable cannot be reached without a tool.**

| What | Cover off | In reach, in sight | Tag |
| --- | --- | --- | --- |
| Pi's microSD card | The lift tower's lid | **Yes**, from the tower: 244 mm down from the lid's height, then 19 mm to the right through the opening the cable chain uses, whose top stands 8 mm over the card. By feel, under the Pi's left end; a dropped card falls beside the chain | [derived from assumed]; the grip [assumed] |
| Plugs on the Pi's pins: the tray switches, the sensor's four sockets, the screen's power | The lift tower's lid | **Yes**, through the open trough behind the opening: pin 15 is 47 mm past the wall, pin 25 59 mm. The Pi's power plug too, through the cable window, 32 mm | [derived from assumed] |
| The sensor's own plug, the camera cable at the Pi | none | **No**: the sensor's plug is 153 mm past the wall. Column 1 has to be opened | [derived] |
| USB cable, Pi end | none | **No**: 106 mm past the tower's wall, and from behind the track rail stands in front of it. Column 1 has to be opened, with the trays' wires and the camera in it | [derived] |
| USB cable, board end; the board's microSD slot; every plug on the board | none | **No**: the board begins 114 mm in front of the bins' rear edge, behind the track rail. **Column 2 has to be opened**: its lid and back cover, the four screws of the struts either side (1.5 mm hex key), its sensor out, the prop in, three clips, two bins. Nothing else comes off, and no wire is undone. For this the retriever stands left of column 2, not in it (the manual's step 19.3) | [derived]; that no drawn piece left standing is in the way, at two and at three columns [derived from CAD: `lanes/elec/scripts/bins_out.py`, in `elec cables`, T-0513]; that no fixed air tube is [derived from CAD: the same script, T-0609]; that nothing else is (wires, cable ties, the air tube on the retriever) [assumed] |
| The board's two red lights | none | **Not in sight.** The lowest line from behind passes 6.5 mm over the board's face at its front edge. A glow on the walls may show in a dark room | [derived]; glow [assumed] |
| The Pi's red and green lights, at its left end by the power plug | The lift tower's lid | **Not by eye**: the line from above ends 5 mm short of them. **With a phone's camera, yes**, held 126 mm or more down in the tower, looking right through the cable window, past the screen's ribbon | place "on the lower left side of the board" [verified: https://studentrobotics.org/runbook/kit/hardware/brain-board/, 2026-12-25]; line [derived from assumed] |
| The Pi's Ethernet socket | none | **No**, as the USB sockets, and no opening leads a cable out | [derived] |
| The lift's home switch (`W12`) with a meter | The lift tower's lid | **Only at the switch's own lugs, which are taped** (section 8); the pair's other end is at the board. Do not untape them: feel the click with a fingertip on the case, or read the switch on the Pi (`check-motors.py switches`) | [derived]; that the click can be felt [assumed] |

So everything that needs the board, its card or its lights is done **on the open bases** (finding T-0300): the firmware is written there, and the USB
cable is proved and its two plugs are secured before a bin goes on.

**The two fixed runs on the floor**, by `python3 lanes/elec/scripts/cable_runs.py` (`fixed_runs()`), which reads
every place above from `bin_shell.py` itself (it parses the constants; it needs no CAD kernel), so a moved seat moves
the lengths. Each is cut at the worst routing factor plus 100 mm, rounded up to 50 mm:

| Run | Route | At ×1.3 | Cut | Was (T-0179) | Tag |
| --- | --- | --- | --- | --- | --- |
| `W01` 24 V pair | jack terminals → through the fuse holder in its cradle → tower base / base 1 notch → floor wire lane in front of the regulator → base 1 / base 2 notch → lane in front of the pump → up to the board | 844 mm | **1,050 mm** | 950 mm: it ran along the lane straight through notches at y 0 to 6 and skipped the fuse cradle | [derived from assumed routing factor] |
| `W10` X home pair | the switch's lugs → round the back of its stem's head → down between the legs into the groove's far end → along the groove to the front wall → lane → both notches → board | 1,190 mm | **1,450 mm** | 1,300 mm: the groove was a rib on the floor and the notches on the lane | [derived from assumed routing factor] |

**The lights' 24 V pair (`W08`), T-0602**: the board's FAN1 → through the side-wall port into base 1 → down to the floor wire lane → along it in front of the regulator →
round to the input terminals at its left end, as the blueprint draws it (`w-lights-in` in `demo/components.json`, read by `lights_pair()` in the same script).
The way is 448 mm along the drawn line, 525 mm counted square. The pigtail reaches 139 mm of it; 65 mm more let the regulator come up level with the base's rim with
its wires on, as it goes in and as it comes out again when `W09` is joined. That makes 609 mm of 18 AWG at ×1.3, **800 mm cut** of each colour (the worst factor plus 100 mm,
rounded up to 50 mm) [derived from assumed: the drawn way and the routing factor]. The two 221-412s come to lie in base 2, before the port, so only the 18 AWG pair
goes through it.

**18 AWG in all:** 2,400 mm of red and 2,300 mm of black at most: `W01`, `W08`, `W09`, 300 mm for `W06` even if the pump's own leads had no length, and 100 mm of red for the fuse
holder. `W07` takes none. Each colour comes out of one 3 m roll, and the order has two (S-066, S-067) [derived from assumed: `power_wire()`, same script].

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

One row per lead. The **label** is printed and wrapped on **both ends** of the lead (ADR-0019 decision 5, with
its exceptions at the switches of `W10`, `W13` and `W21` to `W23`, T-0585, T-0588); the
guide's wiring step is "match the label to the socket". Sizes, connectors and the fuse are ADR-0019 decisions 1 to
3; lengths are section 4's (buy or cut), or section 7's for fixed runs. "Pigtail" is a pre-crimped plug with a short
lead, joined to the run by a WAGO 221 lever connector where the wire is clamped on both sides: at a fixed end, or on the cart or lift
past the chain's own clamp (ADR-0019 decision 3); no lever connector rides in a cable chain.
Board plug styles are `[assumed]` JST-XH 2.54 (B-002 stage 1 confirms by eye before anything is cut).

**Rules that sit above the table:** nothing is soldered except parts' own lugs and leads, at the bench: the switches, the reeds, the joint contacts, the posts' plugs and the light strips' pads, about 80 joints (ADR-0019 decision 6; 76 before T-0478's strips); every power wire cut is **18 AWG** (decision 2); a lever connector sits only where the wire is clamped on both sides, never in a chain (decision 3); the `W01` ends are checked with a meter, +24 V on red, before they go into the board (decision 8); **the five-pin lead's fourth wire carries the board's 5 V, goes nowhere, and is cut and taped off before anything else on that lead is joined** (below, T-0400); **the light
strip never goes on a fan output** — FAN1 feeds the regulator, the regulator feeds the strip; nothing but the Pi's own
loads is powered from the Pi; pins 2, 4 and 6 of the Pi's header are the screen's plug and nothing else's; every lead
is wired with both plugs out of the wall.

**Power**

| Label | From | To | Wire | Current | Connector each end | Length | Tag |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `W01 24V` | 24 V adapter S-018, barrel plug | Jack adapter S-033 (tower base, left end wall; terminals labelled + and −) → **fuse F1, Littelfuse 0287004.U, 4 A ATO** (S-062) in the inline holder (S-061) → board `POWER IN` | 18 AWG red (+) / black (−) | about 1.9 A; at most 5.6 A before the adapter hiccups; the fuse opens over 8 A in 5 s, not reliably below 5.4 A (ADR-0019 decision 1) | barrel plug; jack's screw terminals; holder leads into the jack's + terminal and a 221-412; screw terminals at the board | **1.05 m cut** (T-0243, section 7's route through the drawn notches and the fuse cradle; was 0.95 m, T-0179) | current [derived from assumed loads] T-0052; trip [verified: GST90A datasheet]; fuse curve [verified: Littelfuse 287/257 tables, ADR-0019 decision 1] |
| `W02 PI-5V` | Pi supply S-029 | Pi USB-C | supply's own cord | up to 3.0 A (budget 1.9 A, section 3a) | USB-C | as supplied | [derived from partly assumed loads] section 3a |

**Motors** (bought 2 m cables, XH 4-pin at the board, 6-pin at the motor; slack coiled at the board end; all three
through the track loop)

| Label | Board socket | Motor | Run current (fw sets it) | Needs | Tag |
| --- | --- | --- | --- | --- | --- |
| `W03 XM` | XM | Track X, **17HS15-1504S1**, riding the cart (ADR-0027 Amendment 1) | **run 0.8 A RMS, hold 0.4 A** (T-0179; was 1.0 A and the 17HS19-2004S1) | 1,100 mm of the 2,000 mm cable | currents [assumed] section 2, heat [derived from assumed] `track_current.py`; motor-side socket [assumed], ADR-0019 decision 3 |
| `W04 ZAM` | ZAM | Lift Z, 17HS19-2004S1 | run 0.31 A RMS (Klipper 0.306 A), no hold | 1,300 mm of 2,000 | T-0052 [assumed]; section 2 |
| `W05 YM` | YM | Reach Y, NEMA 11; also through the mast loop | run 0.5 A RMS, no hold | 1,650 mm of 2,000 | section 2 [assumed]; if its lead is fixed, four 221-412s on the lift carriage |

**Switched 24 V outputs** (fixed, in base 2 and base 1)

| Label | Board socket | Load | Wire | Current | Connector | Tag |
| --- | --- | --- | --- | --- | --- | --- |
| `W06 E0` | E0 heater, screw terminals | Pump (S-007), two of its own five leads, **`Vm` (red) to plus, `GND` (black) to minus**, lengthened if short with 18 AWG through two 221-412s; **the other three: "The pump's five wires" below** | 18 AWG | 0.17 A (0.50 A allowed) | screw terminals | [verified: https://www.electronicscomp.com/kamoer-24v-0.17a-1100ml-min-mini-vacuum-pump, 2026-12-29]; at the start B-002 step 3 |
| `W07 FAN0` | FAN0 | Valve (S-089), its own 26 AWG leads, 457 mm | 26 AWG pigtail (150 mm), then the valve's leads or 18 AWG | 0.028 A (0.21 A allowed); the output is rated 1 A | 2-pin pigtail + two 221-412; either way round | [verified: https://www.clippard.com/part/EV-3-24, 2026-12-29]; pigtail gauge [verified: Pololu 1164, ADR-0019 decision 2] |
| `W08 FAN1` | FAN1, **on/off only** | Regulator **Mean Well DDR-15G-5** (S-057), input screw terminals | 26 AWG pigtail (150 mm), then 18 AWG, **800 mm cut** of each colour (section 7, T-0602) | 0.06 A at 24 V | 2-pin pigtail + two 221-412; **plus as marked (below)**, to the regulator's +Vin; regulator's screw terminals (AWG 18 to 14) | [derived: 1.2 W ÷ 0.85 ÷ 24 V, efficiency assumed]; terminals [verified: Mean Well DDR manual, ADR-0019 decision 4] |
| `W09 5V-LIGHT` | Regulator output +V / −V | Two light-strip pieces (S-004), two wires soldered to the pads of each | 18 AWG, 150 mm, to two 221-413s in base 1's floor comb; then four 24 AWG wires (S-068), 350 mm: about 260 mm by the drawn seats with the camera bin raised for the join, the plus wires flagged | 0.24 A at 5 V | screw terminals; 221-413; solder at the bench (T-0478; was the clip S-030) | [derived: 1.2 W at 5 V, T-0208]; lengths [derived from CAD], way [assumed] |

**Board inputs** (24 AWG high-flex pairs; each switch's two wires soldered to its C and NC lugs, ADR-0019 decisions 6 and 11; the 2-pin and 5-pin pigtails joined to the pairs by 221-412s at the board's fixed end)

| Label | Board socket, pin | Switch, contact | Through | Length | Current | Tag |
| --- | --- | --- | --- | --- | --- | --- |
| `W10 XSTOP` | X-STOP, `^PC0` | X home, normally closed | fixed: the groove in the tower base's floor, then the floor wire lane and both wire notches (section 7) | 1,450 mm (T-0243; was 1,300) | about 0.1 mA `[assumed]` | section 4 [derived from assumed] |
| `W11 YSTOP` | Y-STOP, PC1 | Y home, normally closed | track, mast | 1,900 mm | same | [derived from assumed] section 4 |
| `W12 ZSTOP` | Z-STOP, PC2 | Z home, normally closed | track, mast | 1,900 mm | same | [derived from assumed] section 4 |
| `W13 PROBE-CUP` | Z-probe header pins 1 (PC14) and 2 (GND); one 5-pin pigtail shared with `W14` | Cup switch, normally closed | track, mast, beam | 2,150 mm | same | [derived from assumed] section 4; pins section 2 |
| `W14 PROBE-END` | Z-probe header pins 3 (`^PA1`) and 5 (GND), same 5-pin pigtail | Wall-end switch, normally closed, behind the track motor | track; on the cart along the motor's leads | 1,250 mm | same | [derived from assumed] section 4; pins section 2 |
| `W15 TH0-COVER` | TH0, PA0 | Cover loop: sensors and joint contacts in series (section 6) | fixed, base 1 only: the board to the right and left contact zones of base 1 (28 AWG, 250 and 350 mm cut) | 600 mm in two wires (T-0179; was 650) | about 0.7 mA | [derived from assumed] section 6, `cable_runs.py` |

**Pi** (fixed; nothing moves)

| Label | Pi connection | To | Cable | Current | Tag |
| --- | --- | --- | --- | --- | --- |
| `W16 USB` | USB-A | Board Micro-B | **0.8 m** USB data cable (S-059, SparkFun CAB-15428), slack coiled in base 1; the board's jumper printed **`SW_USB`** stays **off** (`USB_PWR` on the schematic, `USB_5V` on the pin drawing) | data only | cable [verified: register S-059, T-0143, 2026-12-09]; jumper's printed name [verified: the maker's silk-screen drawing at d7fd822, finding T-0416, 2026-12-24], what it does [assumed] T-0052 |
| `W17 CSI` | CSI socket | Camera S-002 | camera's own 200 mm flat cable; route at most 190 mm, 164 to 180 mm as routed | — | 200 mm [verified] section 3; route [derived from assumed] section 5 |
| `W18 DSI` | DSI socket (`DISPLAY`) | Screen | 457 mm flat cable | — | length [verified: https://www.adafruit.com/products/2087, 2026-12-05]; fit `[assumed]`, section 5 |
| `W19 SCREEN-5V` | Header pins **2 (red, 5 V), 4 (covered, unused), 6 (black, GND)** | Screen socket J1 | the maker's three-pin cable, whose length is published nowhere read, **lengthened by two 28 AWG pin-to-socket jumpers of 300 mm (S-094)**, red on pin 2, black on pin 6, each joint taped. Way 415 mm as drawn, 460 mm with `J1` at the far edge; a cable of 460 mm or more goes without them, one under 175 mm takes a second pair | 0.28 A; at most 745 mm of cable and jumpers, 0.13 V lost there and back | lengths and loss [derived from assumed: `screen_lead()` in `lanes/elec/scripts/cable_runs.py`; `J1`'s place, the cable's wire no thinner than 28 AWG, 20 mΩ a contact], finding T-0618; pins [verified: https://github.com/raspberrypi/documentation/blob/dca9d9cedacc285d6376b89a3079dfea04a304d2/documentation/asciidoc/accessories/touch-display-2/, 2026-12-05], section 3 |
| `W20 SENSOR` | Header pins **1 (red, 3.3 V), 3 (blue, SDA), 5 (yellow, SCL), 14 (black, GND)** | Vacuum sensor, **SparkFun Qwiic MicroPressure SEN-16476** (S-049, replaces S-010 in the machine) | Qwiic to female-socket cable CAB-17261 (S-050), 150 mm, four separate sockets; no join | small `[assumed]` | parts [verified: register S-049 and S-050, read through CI by T-0102, 2026-12-09]; the sensor sits within 150 mm of the header `[assumed]` |
| `W21 TRAY-A` | Header pins **11 (GPIO 17)** and **9 (GND)** | Tray seated switch, first tray (section 3), closed when home | female-socket jumper wires, folded into two 221-412s; a 24 AWG pair, **600 mm**, to the lift tower; two 221-412s there; a pair to the switch, **400 mm** (section 7, T-0400; was one pair of 600) | under 0.1 mA (Pi pull-up, about 50 kΩ `[assumed]`), below the D2F-01's 1 mA reference minimum: accepted, bench-tested (ADR-0019 decision 9) | pins [verified: gpiozero 2.0.1 `gpiozero/pins/data.py` `PI4_J8`, 2026-12-06], section 3 |
| `W22 TRAY-B` | Pins **13 (GPIO 27)** and **20 (GND)** | Second tray | same; 600 mm, then **500 mm** | same | same as `W21` |
| `W23 TRAY-C` | Pins **15 (GPIO 22)** and **25 (GND)** | Third tray | same; 600 mm, then **600 mm** | same | same as `W21` |

**The pump's five wires (T-0556).** The label on the photographed KVP04-1.1-24 names them. Go by the words on **our** pump's label, never by a colour alone
and never by another Kamoer pump's colours: on the sister pump HDVP1 green is the speed output and yellow is empty, on ours it is the other way round.

| Label (colour) | What it is | In the machine | Tag |
| --- | --- | --- | --- |
| `Vm` (red) | plus, 24 V | `W06`, `E0`'s plus | [verified: https://www.electronicscomp.com/kamoer-24v-0.17a-1100ml-min-mini-vacuum-pump, 2026-12-30] (the label in the photograph) |
| `GND` (black) | minus, 0 V | `W06`, `E0`'s minus | [verified: same] |
| `FG` (yellow) | speed output, pulses | **joined to nothing**, its end insulated by itself | function [verified: same]; the colour is cut at the picture's edge, `[assumed]` |
| `PWM` (white) | speed input | **as B-002 step 3 finds: A, B or C below. Until then insulated by itself (A)** | function [verified: same]; that the 24 V version listens to it: "Adjustable speed" [verified: https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2021/12/kamoer-catalog-1-32-92.pdf, 2026-12-30] (printed p. 48); what it does open or grounded `[assumed: not known; settled by B-002 step 3]` |
| `NC` (green) | "do not connect" (不连接) | **joined to nothing**, its end insulated by itself | [verified: https://www.electronicscomp.com/kamoer-24v-0.17a-1100ml-min-mini-vacuum-pump, 2026-12-30] |

| State of `PWM` | When | How |
| --- | --- | --- |
| **A. Open** | the pump runs at full speed so | insulated by itself |
| **B. To minus** | it runs at full speed only so, as HDVP1 ("full speed to ground" [verified: https://robu-prod-media.s3.ap-south-1.amazonaws.com/products/attachments/xHbzVkhRO13TwQxblQNskqcV9RKdkBMJFhnjy5W0.pdf, 2026-12-30]) | on the **pump's own `GND` wire**, on the pump's side of every join: a 221-413 (S-060, the third of four) in place of `W06`'s 221-412 on the minus lead. **Never to another ground of the board** |
| **C. To plus** | it runs in neither A nor B, as KZP12 with these same colours, where the maker joins it to plus [verified: https://m.media-amazon.com/images/I/817bPNM4wKL.pdf, 2026-12-30] | on the pump's own `Vm` wire, the same way, **through a 10 kΩ resistor (S-091)** `[assumed: enough to spare an input made for 5 V; settled by B-002 step 3]`: one leg in the 221-413 (S-060) with `Vm`, the other joined to `PWM` by a 221-412 (S-058), the bare legs insulated |

**Why the pump's own `GND` wire:** `E0` switches the minus lead (B-002 setup M). While the pump is off, its `GND` wire is not at 0 V: it floats up toward 24 V.
A `PWM` wire on a fixed ground would then lie up to 24 V **below** the pump's own minus, and current could return through the input: the pump might not stop, and the input
might not survive `[derived from the switched minus; the pump's circuit is not published]`. On the pump's own wire the two always move together. For the same reason `FG` goes to no input of the board or the Pi.

**Plus and minus at the board (T-0400).** The board lies with its power end to the left and its sockets to the front (section 7).
Read that way, from above: [verified: the maker's `BTT E3 SKR MINI V3.0_PIN.pdf`, `…_TOP_Slik_Screen_Printing.pdf` and `…_SCH.pdf` in
https://github.com/bigtreetech/BIGTREETECH-SKR-mini-E3 at d7fd822, rendered in CI by `.github/workflows/elec-board.yml`, 2026-12-24]

| Terminal or socket | Plus | Minus | What the board itself prints |
| --- | --- | --- | --- |
| **`POWER`** (`W01`; this document's `POWER IN`), two screws one behind the other at the left end, the wires going in from the left | **the rear screw** ("12/24V") | **the front screw**, nearest the board's corner ("GND") | **only the word `POWER`: no + and no −** |
| **`FAN0`, `FAN1`** (`W07`, `W08`) | **the left contact** ("12/24V", always live) | the right one (PC6, PC7: the switched side) | `+ FAN0 −` and `+ FAN1 −` behind the socket |
| `E0`, `HB` (`W06`) | the right screw ("12/24V") | the left one (PC8, PC9) | `− E0 +`, `− HB +` |

A two-pin lead's colours prove nothing: with the plug in its socket, **the wire on the side of the printed + is plus**. Label it.
**Meter check of `POWER`, adapter unplugged, before `W01` goes in:** with nothing plugged into `X-STOP`, one tip in its left contact
("GND"); the front screw beeps and the rear one does not. Any other result: do not connect `W01`.

**The five-pin lead on the Z-probe header (T-0400).** Counted from pin 1: 1 cup switch (PC14), 2 its ground, 3 wall-end switch
(PA1), **4 the board's 5 V**, 5 ground (section 2's header order). Nothing uses 5 V there. **Wire 4 is cut back, wrapped in three
turns of polyimide tape and tied back along the lead first of all** (guide step 6.6; 5.6 when T-0400 was written): beside two
ground wires, a bare end or a miscount shorts the 5 V that also feeds the board's logic.

**The switches' lugs (T-0400).** Every used lug is **taped, none left bare and none sleeved**: once a pair has passed the meter,
wrap each wire's joint in **two turns of polyimide tape**, from the case over the lug and the bare strands onto 4 mm of insulation,
each lug by itself. Bare is not safe: on a board switch, metal from C to NC, or from the empty middle lug to NC, makes it read
"never pressed"; on a tray switch, C to NO, or the middle lug to NC, reads "tray home" for ever. A sleeve does not hold: the lug
is 0.9 mm long, the hot air goes onto the case, and a 3/32 in sleeve is wider than the tray's lug shaft leaves. The middle lug of
a board switch and the last one of a tray switch stay empty, with no solder on them. At the four switches that ride
(`W11` to `W14`) tie the pair to the part that carries the switch within 30 mm of the lugs. Rooms, place by place: finding T-0400.

**Lever connectors: 29 always, 39 at most** (ADR-0019 decision 3's table; six of them in the lift tower, T-0400).

**The motor sockets' printed names (T-0416)** are `XM`, `YM`, **`ZM`** and `EM` [verified: the maker's silk-screen drawing at d7fd822,
2026-12-24]. This document and the labels say `ZAM`, the pin drawing's name, for the one printed `ZM`: the lift's. The guides and
`release/firmware/check-motors.py` send the builder to `ZM` by its printed name (T-0419).

**What three bought parts must be (T-0240, for `bom` to hold their rows to):**

| Part | Must | What is known of the row |
| --- | --- | --- |
| Switch and signal wire, `W10` to `W14`, `W21` to `W23` (S-068) | 24 AWG, **stranded, each strand 0.1 mm or thinner (26 strands or more)**, silicone or soft PVC; **at most 1.51 mm over the insulation**, or the mast chain and the X home groove do not take it. **One colour is enough**: the label tells the lead, and either wire of a switch pair takes either lug | 1.51 mm and "AWG 24 Silicon wire"; no strand count [verified: https://www.robotshop.com/products/black-silicon-wire-awg24-3m, stored copy of 2026-12-10]. The limit is `[assumed]`: at the beam loop's 12.5 mm a 0.1 mm strand is strained 0.4 % at its face `[derived: d ÷ 2R]`, a 7-strand wire's 0.2 mm one 0.8 %. Count the strands when it arrives |
| Fuse holder on `W01` (S-061) | Leads of 18 AWG, **75 mm or longer each**: the one to the jack goes 43 mm by the drawn seats, 62 at the worst routing factor, and 11 mm are stripped [derived from assumed: `JACK_BODY`, `FUSE`]. If shorter: a piece of the red 18 AWG and one more 221-412 | the maker's family page: "red wire with 4-inch leads (total length cut to 8 inches)", 102 mm each [verified: https://www.delcity.net/store/fuses-fuse-accessories/holders-circuit-taps/atc-ato-blade/inline-without-led/, stored copy of 2026-10-20, read 2026-12-25]; the item's own page gives none. **Long enough** |
| Motor cables, `W03` to `W05` (S-064) | 2,000 mm; a four-pin XH 2.54 plug at the board; at the motor a **six-pin, 2.0 mm pitch plug that fits the socket on its body**, the four wires in the order that keeps each coil a pair | the seller calls the six-pin end "XH2.0"; the motors' pages name no socket. The fit stays `[assumed]`; the fallback is four 221-412s a motor, counted in the 39 |

Spare and unwired: motor socket EM, outputs HB and FAN2, input THB, header EXP1. Labels go A, B, C for the trays
rather than tray numbers, because the numbering moved with ADR-0027: **A is tray 10 (feed), B tray 11 (retrieved),
C tray 12 (reject)**, by pocket column, as section 3.

## Verification

- `simulation/klipper` (T-0040): the firmware config built from section 2 must load in Klipper's batch mode in CI.
- Bench: B-002 step 3 (pump and valve current), B-001 (lights), B-002 stage 2 (motor, switch and probe wiring on the lift rig).
- Bench, screen (to add to B-001, T-0146): the screen shows the desktop and answers touch on the 457 mm cable with the
  motors running; current on the Pi's supply with the screen lit and recognition running.
- `python3 lanes/elec/scripts/pi_reach.py` (`--test` in CI `cad`, T-0283; needs build123d to read cad's route):
  re-run whenever the photo station, `CAM_SLOT`, the Pi or the screen moves.
- `python3 simulation/klipper/check_pins.py` (T-0099; CI `sim-klipper` and `fw-board`, re-run on any edit of this
  file): every pin section 2 assigns is aliased in the pin file once and only once, no spare is used, each motor's
  dir and enable pins are Klipper's for its socket.
- `python3 lanes/elec/scripts/cable_runs.py` (section 4, `W01`, `W10`, `W15`; exits non-zero if one of section 6's channels is too small for its wires, T-0289, or a post's plug left apart would read as closed, T-0362, or a drawn part stands in section 4's way over the cart, T-0422), `chain_fill.py` (section 4's fill) and `python3 lanes/elec/scripts/track_current.py`
  (the track motor's currents): re-run when a motor, the loop's arm, the board or a switch moves. Since T-0243
  `cable_runs.py` reads the bases' seats, the notches, the groove and the contact seat from `cad/parts/bin_shell.py`,
  so it must also be re-run after any cad change to that file's "what stands in the bases" section.
- `python3 lanes/elec/scripts/base_access.py` (T-0300; through `check_icd02.py` in CI): section 7's table of what is reached with the machine closed.
- `python3 lanes/elec/scripts/check_icd02.py` (T-0283; CI `elec cables`, on any edit of this file, the scripts,
  `bin_shell.py` or `photo_station.py`): every wire length and cable limit stated here, and section 6's lift, is what
  `cable_runs.py`, `pi_reach.py` and `cover_sensor.py` give. Reword a line it reads and its rule there changes too.

## Open in this draft

Settled by T-0087 (ADR-0019, section 8) and closed by T-0194: the regulator (Mean Well DDR-15G-5 on FAN1, on/off; terminals, protections and two sellers read), the fuse (Littelfuse 0287004.U, 4 A; what it protects), wire sizes (18 AWG for power, 24 AWG signals, the thin bought leads named), connectors and their count (29 to 39 lever connectors since T-0400), switch polarity (`^PIN`, normally closed), the polarity check at the jack; the sensor's 3.3 V (SparkFun's board takes 1.8–3.6 V). Still open: the board's plug styles (XH 2.54 `[assumed]`, B-002 stage 1) and a 5-pin pigtail; whether the motors' leads detach at the motor, and the motor cables' flex life `[assumed]`; whether the D2F contacts stay clean at under 0.1 mA (B-002 stage 1, ADR-0019 decision 9); the board's power input taken as unprotected against reversal `[assumed]`; the controller's pull-up value; the mains cord (unpriced, ADR-0005).
The screen socket's height (T-0144 draws it at Z 70 `[assumed]`); the camera's current; the board's hole diameter.
The cover loop's channels in the bases and the plug's pocket in the post's foot are not drawn (T-0309); the plug's mated size is not measured (T-0362); the reed's release distance is not published. Whether PA1 reaches the
Z-probe header unbuffered, and the TH0 socket's pull-up and filter values (B-002 stage 1). The three 2 m motor cables
have no register row (`bom`); the track motor's socket type and the NEMA 11's lead are not read; where the track
motor's connector faces is `cad`'s (section 4 assumes its front face).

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
- 2026-12-10, T-0178: section 6 names the cover sensor (Littelfuse 59010-1-T-02-F), its sensing magnet (S-041), its place on every cover with the magnetic check, the wire's route and lengths, the joint contact's pins (outer pair out, middle pair return) and count (N + 1); `W15` gets its length.
- 2026-12-10, T-0179: the track motor is the 17HS15-1504S1 at ADR-0027 Amendment 1's place, run 0.8 A and hold 0.4 A
  (heat 3 mm under the floor); every motor's dir, enable and driver address in section 2, the lift's current one
  number (0.31 A, Klipper 0.306); trays by pocket column (10, 11, 12); the board, Pi, jack and X home route from T-0089
  (one Pi height); section 4 regenerated (loop arm at +44, wall-end switch behind the motor, beam loop R 12.5), with
  the three 2 m motor cables; `W01`, `W10`, `W15` lengths; section 5's limit X ≥ 31 and its 300 mm sentence; TH-E2 (d)
  named in 3a; four mated joints in section 6's bench line.
- 2026-12-10, T-0194: switch polarity in section 2 (normally closed, `^PIN`; the wall end `^PA1`, was `^!PA1`); input
  currents about 0.1 mA, not 1 mA; section 8: the fuse named with its curve, every power run 18 AWG (22 AWG dropped),
  the 26 AWG pigtails, the solder rule restated (parts' own lugs and leads, about 64 joints), the join rule, the meter
  check, the 0.8 m USB cable, the sensor's register rows; FAN1 on/off only; open list updated.
- 2026-12-13, T-0243: section 7 rewritten to point at cad's drawn seats (`bin_shell.py` constants and
  `components.json` ids) instead of stating positions (ADR-0021 rule 4); it keeps what the wiring needs of each: the
  board's orientation and tray, the notches at y 30 to 40 and what passes each, the floor lane, the X home groove in
  the floor (pair laid untwisted), the camera slot, the six lever-connector cells. `cable_runs.py` reads those
  places from cad: `W01` cut 1.05 m (was 0.95), `W10` 1,450 mm (was 1,300), section 4's sentence to match; the cover
  loop 12.90 m at three columns (was 12.75) after cad's contact seat moved to y 67. The fuse is named by its orderable
  part number, 0287004.U.
- 2026-12-13, T-0275: section 6 states the lift that opens a reed, 14 mm (10 mm holds only for a pull-in
  of 34.5 A or more in the 16.6 to 112 A range), and moves the lids' sensing magnets 1.5 mm toward the reed's centre and 0.8 mm up into the lid.
  `cover_sensor.py` now reads `bin_shell.py` and runs in CI `cad`.
- 2026-12-13, T-0272: the camera cable is the 200 mm one S-002 ships with, route at most 190 mm (was 150 mm); measured
  along cad's drawn route in bin00 plus a right-angle run under the floor to the CSI socket at z −38 (was a straight line
  to z −28): 165 to 182 mm (sections 3, 5, 7, 8). Section 5's box restated from that route. The Pi's place is read from
  cad's `PI_HOLES`. Section 6 sizes the loop's channels for the wires each run carries: 3.0 × 1.5 mm, the post 4.2 × 1.5 (was 1.5 mm).
- 2026-12-22, T-0283: section 6's stated lift is **15 mm, was 14**: the model now counts every other magnet, and the row
  says what the figure assumes and what the other reading of the pull-in gives; the reed's nominal activate distance
  (4.5 mm) stands beside the average (4.9). Section 7: the cart clears the tower base's floor by 5 mm, not 2, and the
  few coordinates the section repeats are named as copies. `check_icd02.py` holds the wire lengths and the lift stated
  here to the scripts, in CI (`elec cables`). This log is in date order again. No decision changes.
- 2026-12-23, T-0289: section 6 follows the drawn frame: its channels on the seam and the post's on its front face, a channel
  table counted by `cable_runs.py` and checked in CI (the post carries two wires, not three; it stays 4.2 mm), back reeds'
  leads 40 mm, a lid reed's joints taped and not sleeved, the order at the tunnel, 30 mm of slack in the strut's wires;
  13.00 m at three columns (was 12.90), `W15` unchanged. Sections 3, 5, 7 and 8: the camera cable on T-0274's route, 165 to
  181 mm (was 182), the box restated, the two folds their own case beside the 4 mm rule. Section 7: the decks are plates (T-0311).
- 2026-12-24, T-0400: section 6: BL and BR cut to the way the plug's lead leaves (300 and 100 mm, were 550 and 300), 10.75 m at three
  columns, the eight bridges counted, the floor groove ends at y 82. Section 7: the tray wires in two halves, joined in the lift
  tower. Section 8: the board's plus and minus marks, the five-pin lead's fourth wire, the switches' lugs taped, 29 to 39 lever connectors.
- 2026-12-23, T-0362: section 6: a small 2-pin plug at each post's foot joins the post's wires to the base's (three in the MVP), with
  the pocket it needs for T-0309; 23 wires and 12.10 m at three columns (was 17 and 13.00). The tower's and cap's wires stay
  unbroken. Section 4: the wall-end switch's run starts at its drawn lugs (1,053 mm, was 1,056; the cut is the same). Section 8: about 76 soldered joints, was 64.
- 2026-12-24, T-0417 (mech): section 2: the Y home switch's place, now drawn on the root block. `W11`'s length in sections 4 and 8 still takes
  60 mm from the lift to the switch; as placed the way is about 170 mm (T-0422 sets the lengths).
- 2026-12-24, T-0422: section 4: the two chains where cad draws them (track loop fixed at x 415; the mast loop a 7 × 7 mm chain beside the
  reach motor), the cables' way over the cart, the fill of the smaller chain, and every length again: `W11` 1,950 mm (was 1,550), `W12` 1,900
  (1,600), `W13` 2,050 (1,800); of the 2 m motor cables the track takes 1,100, the lift 1,300, the reach 1,650. Section 8 follows.
- 2026-12-24, T-0422's amendment (review R-20261224-2209): section 7: the tray wires' way through the input/output bin is drawn (T-0415), on the hollow's floor: `W23`'s half is cut to 600 mm (was 650); 400 and 500 stand.
- 2026-12-25, T-0445: section 4: both chains drawn as bought. Track loop: fixed mouth x 416 (was 415), moving mouth X +61, y 143.4 (was +60, 144).
  Mast loop: 217.1 mm (was 225), fixed mouth z 19.3 (was 14), moving mouth b − 31.7 (was b − 30). `W11` is cut to 1,900 mm (was 1,950); every other cut stands.
- 2026-12-25, T-0443 (cad): section 4: what holds the cables on the cart and on the lift is drawn, eight more cable ties; the slot beside the loop arm
  is 7.7 mm (was 4.7); the way on the lift is written down for the first time and goes in front of the mast chain, because behind the reach motor
  mount, where it was taken to go, the top guide rail is in the way. Lengths at ×1.3 move by 15 mm at most; every cut stands.
- 2026-12-25, T-0240: the lights are 1.2 W and 0.24 A (sections 1, 2 and 8), the 24 V budget 45.4 W (was 46). Section 2: the X home switch where cad
  draws it; why the track motor is held; the S1's figures are its own row of the maker's table. Section 4: the air tube's length as routed, 1,950 mm to
  cut at every width, cut 2.0 m; the loop arm's straps are two ties each; the X home pair follows cad's drawn way (1,190 mm at ×1.3, was 1,207; the
  cut stands). Section 7: the pump's wires go either way round; the guide's step numbers. Section 8: where joins may sit, `SW_USB` and `ZM` as printed,
  and what the 24 AWG wire, the fuse holder and the motor cables must be. No decision changes.
- 2026-12-25, T-0300: section 7 gains the table of what is reached and seen with the machine closed, by `base_access.py`: the Pi's card, pins and
  power plug from the lift tower; the control board and the USB cable only with a column opened; no light by eye.
- 2026-12-27, T-0478 (cad): `W09`: the light strips' leads are 24 AWG wires soldered at the bench (were the clips' own), 350 mm; its two 221-413s stand in two cells
  of base 1's floor comb; a lever connector stands on end in its cell. No socket, pin or label changes.
- 2026-12-29, T-0534 (mech): the pump and the valve are other parts (ADR-0002 Amendment 1): sections 2, 7 and 8 take their published currents, well inside
  the 12 W and 5 W allowed, which stand as the budget; the valve is S-089; **the pump's wires now have a way round**. No pin, output or label changes.
- 2026-12-30, T-0513: section 7, the control board's row: that no drawn piece is in the way of column 2's bins is now shown from cad and held by `bins_out.py`
  (was `[assumed]`); wires, ties and the tube stay assumed; the retriever stands left of that column for it. No name, shape or pin changes.
- 2026-12-30, T-0556: sections 2, 7 and 8: the pump has five wires, not two. `Vm` and `GND` are `W06` as before; `FG` and `NC` are insulated; `PWM` is open until B-002
  step 3 says otherwise, and is only ever joined to the pump's own two wires. No pin, output or label changes.
- 2026-12-30, T-0541 (cad): section 7: the valve stands on two screws through the deck instead of a cable tie. Its place, pin, output and label are unchanged.
- 2026-12-30, T-0552 (cad): section 7: the regulator is 58.4 mm deep over its feet and lies with its printed face to the front; the floor wire lane keeps y 0 to 6. The jack's
  hole is 11.4 mm with three ribs (was 10); the Pi's plug as its maker gives it. No pin, name or wire changes.
- 2026-12-30, T-0562 (cad): section 7: the three lever connector cells on base 2's deck stand 5 mm further left, x 233 to 276; the row said they stand at the track loop's
  fixed end, which is the deck's other end. Both tubes at the valve have an opening through the deck's ribs. No wire, cut, pin or label changes.
- 2026-12-30, T-0565 (bom): section 8: state C's resistor is register row S-091, and the row says which connectors hold it. No pin, name or wire changes.
- 2026-12-30, T-0309 (cad): section 6, as drawn: the base's floor groove, its rear-wall channel and the end corner's last part (3.0 × 1.5 mm, as stated), and the plug's
  pocket (8.0 × 4.0 × 55.0 mm, as stated) over a 3 mm sole, so z 3 to 58 where it said 0 up, with three bars across its front where it said one finger. The
  lead's bare end goes in from behind. BL's and BR's ways 2 mm shorter, their cuts the same. No pin, name, part or wire count changes.
- 2026-12-31, T-0581: section 6: BL and Return go round the deck wall's posts in the Pi's and the board's base, as the guide lays them (step 2.11). BL is cut 350 mm (was
  300, too short for a wire laid tight there) and Return 350 (was 400); 10.80 m at three columns, 13.45 at four, an add-on's 2.65 unchanged. How `W15`'s ends go into
  their lever connectors is ADR-0019 decision 3's (folded in three). No pin, name, part or wire count changes.
- 2026-12-31, T-0558 (cad): sections 4 and 7: the tee stands in a seat of its own size, so its mouth is 3 mm nearer the pump and the air tube's derived length
  4 mm more; its cut is the same. No pin, name, wire or label changes.
- 2026-12-31, T-0543: sections 4, 5, 6 and 8: prices, stock counts and shops' order numbers taken out; the bought part is named by its register id (S-042, S-051, S-056, S-061,
  S-064, S-084), and `release/bom/bom.csv` alone says who sells it and for how much. `lanes/elec/scripts/no_prices.py` keeps it so. No pin, name, part or value changes.
- 2026-12-31, T-0585 (cad): section 8: the leads that have no label at the switch are named. No pin, name, wire, length or part changes.
- 2026-12-31, T-0587: sections 4 and 8: the air tube and `W13` are counted to their ends, the stop in the head's fitting and the cup switch's lugs, along cad's own line round
  the pick head: the tube 1,893 mm at ×1.3, **cut 2.1 m** (was 2.0), `W13` **cut 2,150 mm** (was 2,050). Where the loop crosses the beam's flat is said. That `W10` has a
  label at the board end only stands since T-0585. No pin, name, part or wire count changes.
- 2027-01-01, T-0600 (cad): section 4: the clip at the pick head slopes down to the tube's bow, so the computed lengths move by 2 to 3 mm (beam loop, tube, `W13`). Both cut
  lengths stay. No pin, name, part or wire changes.
- 2027-01-01, T-0588: section 8: `W13` too has a label at its free end only. No pin, name, part, wire or length changes.
- 2027-01-01, T-0613: section 7: the four guide steps named at the tray wires are 18.8, 22.4, 22.7 and 22.10 (the assembly guide was numbered anew). Nothing else changes.
- 2027-01-02, T-0602: sections 7 and 8: `W08`'s 18 AWG pair has a cut length, 800 mm of each colour, and what all the 18 AWG adds up to is stated. No pin, name, part or way changes.
- 2027-01-01, T-0618: sections 3 and 8: `W19` gives the way's length, the two jumper wires (S-094) that lengthen the screen's own cable, and the voltage
  lost over it. Pins, colours and the socket `J1` are as they were; with the jumpers pin 4 is bare instead of covered.
- 2027-01-02, T-0614: section 7: the same guide steps are 18.8, 23.4, 23.7 and 23.10 now (a new chapter 19 in the assembly guide). Nothing else changes.
- 2027-01-02, T-0609 (demo): section 7, the control board's row: the five air tubes that stand still are in `bins_out.py` and in the collision sweep now; wires, ties and the tube
  on the retriever are in neither. No name, part, pin or way changes.
