# ICD-02: Electrical — supplies, channels, signals, cables

Status: Draft (T-0023, 2026-12-04; screen added by T-0142, 2026-12-05; frozen at G2) · Owner lane: `elec` · Consumer lanes: `fw`, `mech`, `cad`, `app`, `bom`, `docs`, `sim`

Drafted by `sys` from ADR-0005, ADR-0012, ADR-0013 and ADR-0016. Nothing here has been wired. `elec` owns this file
from here on. Part IDs follow ADR-0012.

## What crosses this boundary

Which supply feeds what, which board connector or Pi pin each motor, output and switch uses, and how long the moving
cables are. `fw` writes the Klipper config from it, `app` reads the Pi-side signals, `cad` routes the cables.

## Definition

### 1. Supplies

| Supply | Feeds | Rating | Tag |
| --- | --- | --- | --- |
| Mean Well GST90A24-P1M (S-018) | Control board, three motors, pump, valve, lights (through a regulator) | 24 V, 90 W; budget 55 W, 39 % spare | [derived from assumed loads] ADR-0005 |
| Official Raspberry Pi USB-C supply | Pi 4 and its own loads: camera, vacuum sensor, **touch screen** (section 3a) | 5.1 V, 3.0 A; budget about 1.9 A with the burst allowance (63 % used), 1.25 A without (section 3a) | rating [verified: https://www.raspberrypi.com/products/type-c-power-supply/, 2026-12-01] via finding T-0053; budget [derived from partly assumed loads] section 3a |

Two wall plugs (judgment call C-05). Nothing but the Pi's own loads is powered from the Pi; the light strip never is
(ADR-0012). The screen (ADR-0025) is one of the Pi's own loads: the maker powers it from the Pi's header and gives it
no other power input ("Powered directly by the host Raspberry Pi device, requiring no separate power supply"
[verified: https://github.com/raspberrypi/documentation/blob/dca9d9cedacc285d6376b89a3079dfea04a304d2/documentation/asciidoc/accessories/touch-display-2/, 2026-12-05]). No third plug.

### 2. Control board channels (BIGTREETECH SKR Mini E3 V3.0, S-017)

Connector names and pins as ADR-0005 took them from the board documentation and the stock Klipper config.

| Function | Connector | Klipper pin | Load | Tag |
| --- | --- | --- | --- | --- |
| Track X motor | XM | step PB13 | 17HS19-2004S1, 2.0 A rated, 1.0 A RMS run | run current [assumed] ADR-0005 (finding T-0015's sketch has 0.8) |
| Reach Y motor | YM | step PB10 | same | same |
| Lift Z motor | ZAM | step PB0 | same | same |
| Spare motor channel | EM | step PB3 | — | spare |
| Vacuum pump (S-007) | E0 heater | PC8 | 24 V, 12 W allowed | [assumed]; B-002 step 3 measures |
| Vent valve (S-007) | FAN0 | PC6 | 24 V, 5 W allowed | [assumed]; same |
| Camera lights (S-004) | FAN1 | PC7 | 5 V strip, about 1.6 W, through a 24 V → 5 V regulator | [derived] ADR-0006, ADR-0012; regulator not chosen (T-0052) |
| Spare outputs | HB bed, FAN2 | PC9, PB15 | — | spare |
| X home switch, at the well | X-STOP | PC0 | — | position from ADR-0016 |
| Y home switch, at the corridor end of the beam | Y-STOP | PC1 | — | same |
| Z home switch | Z-STOP | PC2 | — | position open (README, conflict 6) |
| Cup contact switch (S-015), wired normally closed | Z-probe header | PC14 | 5 V, about 1 mA | [verified: https://tickets.th3dstudio.com/help-guides/article/skr-e3-mini-v3-0v3-0-1-pinout, 2026-12-01] via ADR-0005; normally closed from B-002 |
| Spare inputs | TH0, THB, servo PA1, Neopixel, EXP1 | PA0, PC4, PA1 | — | spare |

Pump, valve and lights go **off** on any firmware shutdown (`shutdown_value: 0`, finding T-0015). A card on the cup is then dropped: that is the designed behaviour and ICD-05 section 3.6 and the service state machine handle it.

### 3. Raspberry Pi 4 (S-001)

| Signal | Pi connection | Detail | Tag |
| --- | --- | --- | --- |
| Control board | USB (Pi USB-A to the board's micro-USB) | Klipper serial | ADR-0005 |
| Camera (S-002) | CSI socket, stock 15-pin cable | Cable path at most 150 mm; nothing flexes | [assumed] ADR-0013 |
| Vacuum sensor (S-010, MPRLS) | I2C bus 1: pin 1 (3.3 V), pin 3 (SDA), pin 5 (SCL), **pin 14 (GND)**; address 0x18 | Read by the service, not by Klipper. Ground moved from pin 6 by T-0142: the screen's power plug covers pins 2, 4 and 6 | address [verified in ADR-0002]; 3.3 V logic compatibility [assumed] ADR-0012; pin 14 is a ground on the 40-pin header [assumed: the maker's pinout is a picture, not read as text; B-001 checks with a meter] |
| Touch screen, picture and touch (Raspberry Pi Touch Display 2, 5-inch, ADR-0025; register row to come, T-0143) | The DSI socket, labelled `DISPLAY` on a Pi 4; a 15-way to 15-way flat cable, metal contacts towards the Ethernet and USB-A ports | Touch travels in the same flat cable ("DSI Connector (carries video and touch data)"), so I2C bus 1 on the header is untouched. A Pi 4 has one display socket and one camera socket, so the camera keeps its own | [verified: docs source above, 2026-12-05]; one DSI and one CSI port [verified: https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/RP-008344-DS-2-raspberry-pi-4-product-brief.pdf, 2026-12-05] ("2-lane MIPI DSI display port", "2-lane MIPI CSI camera port") |
| Touch screen, power | The maker's three-pin GPIO power cable, in one plug: **pin 2 red (5 V), pin 4 covered and unused, pin 6 black (GND)**; the small end goes to socket `J1` on the screen | Plugged as supplied, never re-pinned. Pins 2, 4 and 6 are the screen's and nothing else's. "Connecting the power cable incorrectly can damage the display" | [verified: docs source above, 2026-12-05] ("the red cable connecting to pin 2 (top-right), and the black cable (ground) connecting to pin 6"; "the three-pin end of the GPIO power cable") |
| Trays seated | GPIO 17 (pin 11) with the Pi's pull-up, to GND (pin 9) through the three tray switches in series, each normally closed | Low = all three trays seated; high = at least one open, or a broken wire | [assumed] **chosen in this draft** (README, conflict 5) |

Header pins in use: 1, 3, 5, 14 (sensor); 2, 4, 6 (screen); 9, 11 (trays). Every other pin is free.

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

### 4. Moving cables

| Run | Carries | Length | Tag |
| --- | --- | --- | --- |
| Track loop, in the base beside the rail | Lift and reach motor cables, Y and Z switch wires, cup switch pair, vacuum tube | covers 649 mm of travel | [assumed] ADR-0016 |
| Mast loop, in the corridor behind the screw | Reach motor, Y switch, cup switch, tube | 10 mm chain, 20 mm radius; +50 mm per added level | [assumed] ADR-0016 |
| Beam loop, inside the 15 mm band | Cup switch pair, tube | covers 117 mm | [assumed] ADR-0016 |
| Vacuum tube, pump to cup (S-011) | — | 2.0 m, 4 mm OD | ADR-0002 |

No camera, display, I2C or USB cable moves (ADR-0013). The track motor is fixed in the tower's base.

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
190, board flat in the base at Z −55** (cad's wall frame: front face Y −3, tower X −120 to 0), turned whichever way
suits. That holds across a routing allowance of 1.15 to 1.45 times the straight line plus 10 mm at each socket, and
for the screen's socket anywhere from Z 50 to Z 120 on the tower front at X −60 [derived:
`lanes/elec/scripts/pi_reach.py`, with the camera where `demo/components.json` draws it, X 36, Y 145.5, Z 24.25].
**Where it is drawn today (X 36, Y 72) the camera's 150 mm fails at the larger routing allowances: the Pi moves
back.** The camera's cable, not the screen's, sets the box; if T-0088 moves the photo station, re-run the script.
With a 300 mm cable the box shrinks to X 30 to 50, Y 80 to 115 and fails outright at the 1.45 allowance; the
supplied cable, if it is about 200 mm `[assumed]`, cannot reach from any spot that also suits the camera.

## Verification

- `simulation/klipper` (T-0040): the firmware config built from section 2 must load in Klipper's batch mode in CI.
- Bench: B-002 step 3 (pump and valve current), B-001 (lights), B-002 stage 2 (motor, switch and probe wiring on the lift rig).
- Bench, screen (to add to B-001, T-0146): the screen shows the desktop and answers touch on the 457 mm cable with the
  motors running; pin 14 reads as ground; current on the Pi's supply with the screen lit and recognition running.
- `python3 lanes/elec/scripts/pi_reach.py`: re-run whenever the photo station, the Pi or the screen moves.
- To add at F2: a check that every pin in the firmware config appears in section 2 and nowhere twice.

## Open in this draft

The lights regulator and where FAN1 switches it (T-0052); whether the MPRLS board takes 3.3 V logic; the Z home
switch; connector types and wire gauges for every run (none chosen); the mains cord and barrel-jack adapter (unpriced, ADR-0005).
The Pi's exact spot inside the section 5 box (T-0089) and the screen socket's height (T-0144); the camera's current;
the Pi 4's socket positions on the board (`[assumed]` in the script: the maker's drawing was not read as text).

## Change log

- 2026-12-04, T-0023: first draft.
- 2026-12-05, T-0142: the touch screen (ADR-0025): DSI socket, power plug on pins 2, 4, 6, its draw on the Pi's
  supply (section 3a), a 457 mm display cable and the box the Pi must sit in (section 5). The vacuum sensor's ground
  moves from pin 6 to pin 14.
