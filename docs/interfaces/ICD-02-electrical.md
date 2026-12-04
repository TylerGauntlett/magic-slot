# ICD-02: Electrical — supplies, channels, signals, cables

Status: Draft (T-0023, 2026-12-04; frozen at G2) · Owner lane: `elec` · Consumer lanes: `fw`, `mech`, `cad`, `app`, `bom`, `docs`, `sim`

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
| Official Raspberry Pi USB-C supply | Pi 4 only | 5.1 V, 3.0 A | [verified: https://www.raspberrypi.com/products/type-c-power-supply/, 2026-12-01] via finding T-0053 |

Two wall plugs (judgment call C-05). Nothing but the Pi's own loads is powered from the Pi; the light strip never is (ADR-0012).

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
| Vacuum sensor (S-010, MPRLS) | I2C bus 1: pin 1 (3.3 V), pin 3 (SDA), pin 5 (SCL), pin 6 (GND); address 0x18 | Read by the service, not by Klipper | address [verified in ADR-0002]; 3.3 V logic compatibility [assumed] ADR-0012 |
| Trays seated | GPIO 17 (pin 11) with the Pi's pull-up, to GND (pin 9) through the three tray switches in series, each normally closed | Low = all three trays seated; high = at least one open, or a broken wire | [assumed] **chosen in this draft** (README, conflict 5) |

### 4. Moving cables

| Run | Carries | Length | Tag |
| --- | --- | --- | --- |
| Track loop, in the base beside the rail | Lift and reach motor cables, Y and Z switch wires, cup switch pair, vacuum tube | covers 649 mm of travel | [assumed] ADR-0016 |
| Mast loop, in the corridor behind the screw | Reach motor, Y switch, cup switch, tube | 10 mm chain, 20 mm radius; +50 mm per added level | [assumed] ADR-0016 |
| Beam loop, inside the 15 mm band | Cup switch pair, tube | covers 117 mm | [assumed] ADR-0016 |
| Vacuum tube, pump to cup (S-011) | — | 2.0 m, 4 mm OD | ADR-0002 |

No camera, I2C or USB cable moves (ADR-0013). The track motor is fixed in the tower's base.

## Verification

- `simulation/klipper` (T-0040): the firmware config built from section 2 must load in Klipper's batch mode in CI.
- Bench: B-002 step 3 (pump and valve current), B-001 (lights), B-002 stage 2 (motor, switch and probe wiring on the lift rig).
- To add at F2: a check that every pin in the firmware config appears in section 2 and nowhere twice.

## Open in this draft

The lights regulator and where FAN1 switches it (T-0052); whether the MPRLS board takes 3.3 V logic; the Z home
switch; connector types and wire gauges for every run (none chosen); the mains cord and barrel-jack adapter (unpriced, ADR-0005).

## Change log

- 2026-12-04, T-0023: first draft.
