# ADR-0019: Wiring and protection — one fuse, three wire sizes, plugs and lever connectors, labels from one table

Status: Proposed (T-0087, 2026-12-06)
Lanes affected: `elec` (owner), `bom` (new rows), `cad` (fuse, regulator and connector seats, a reserved hole),
`fw` (nothing new), `docs` (the wiring chapter), `qa` (bench checks), `mech` (switch part, see decision 6)
Tier: incremental under the elec report's decision 3, **except decision 6**, which narrows the report's "no
soldering" promise and is listed for Tyler in `human/REVIEW.md`.

## Context

The elec report (`lanes/elec/RECORD.md`, decision 3) promises five rules — no soldering or crimping, one wiring
table, labelled leads, moving wires in cable chain, wire with the power off — and no design behind them. It names
three parts that might break the promise: the vacuum sensor board, the cut light strip, and the 24 V → 5 V
regulator. ICD-02 already fixes every pin (sections 2 and 3), the moving cable lengths (section 4) and where the
board, Pi and jack sit (section 7, as T-0089 re-placed them). What was missing: the fuse, wire sizes, the connector
on each lead, labels, a stop button yes or no, and a checked no-solder route for each doubtful part. This ADR
decides them; the wiring table they produce is ICD-02 section 8.

What the protection has to work with, from lookups:

| Fact | Tag |
| --- | --- |
| The 24 V adapter (S-018, GST90A24) is rated 3.75 A; on overload, at "110 ~ 150% rated output power", it goes to "Hiccup mode, recovers automatically after fault condition is removed"; over-voltage "105 ~ 135%" shuts it down. No "Class 2" or "LPS" marking in the data sheet | [verified: https://www.farnell.com/datasheets/2547970.pdf (Mean Well GST90A-SPEC), read 2026-12-06] |
| So the most current any 24 V wire can carry for long is about 5.6 A (150 % of 3.75 A) | [derived] |
| The board's own input fuse is 20 A, far above that: it protects nothing in this machine | F1 "20 (20A)/32V" [verified in finding T-0052, V3.0 schematic, 2026-12-05] |
| Board outputs: heater E0 8 A, fans 1 A each (V3.0.1 figures) | [verified in finding T-0052] |
| Load on the 24 V side: about 46 W, about 1.9 A | [derived from assumed loads] finding T-0052 |

## Decisions

### 1. One fuse: 4 A blade fuse in the 24 V positive lead, at the jack

**A 4 A ATO/ATC blade fuse in an inline holder with 18 AWG leads, in the positive wire straight after the jack
adapter** (S-033) in the tower base's left end wall, before the 0.75 m run to the board. The holder's leads go into
the jack adapter's screw terminal and a lever connector (decision 3); nothing is soldered or crimped.

- Why a fuse at all, when the adapter limits itself: the adapter only hiccups above 110–150 % of 90 W, so a fault
  that draws 4 to 5.6 A heats a 22 AWG branch wire without tripping anything; the fuse opens first. Normal draw is
  about 1.9 A `[derived from assumed]`, so 4 A is twice it, and below the adapter's 4.1 A lowest trip point (110 %).
- Why at the jack: everything downstream, including the 0.75 m run, is covered; the fuse is reachable by lifting the
  tower's back cover (ADR-0018) without touching the board.
- Holder: Del City 78325, "ATC/ATO Inline Fuse Holder, Black w/ Red Leads, 18 Ga, 10 Amp, 32V", $1.29, in stock
  [verified: https://www.delcity.net/store/fuses-fuse-accessories/holders-circuit-taps/atc-ato-blade/inline-without-led/78325/, 2026-12-06 (stored copy)].
  The fuse itself (4 A, ATO, 32 V) is a commodity part, not looked up: `bom` prices it with two spares.
- Branches get no fuse of their own: the pump and valve are switched by board outputs rated far above them, the motor
  drivers limit their own current, and the regulator has its own short-circuit protection `[assumed]` (Mean Well
  DDR series; read in `bom`'s row task).

### 2. Three wire sizes

| Circuit | Size | Carries | Tag |
| --- | --- | --- | --- |
| 24 V supply, jack → fuse → board `POWER IN` | **18 AWG**, red and black | about 1.9 A; up to 5.6 A before the adapter hiccups | sized to the adapter's trip, not the load; 18 AWG for this [assumed] adequate, as the fuse holder's own leads |
| 24 V branches: pump, valve, regulator input; regulator output to the strip | **22 AWG** stranded | 0.50 A, 0.21 A, 0.08 A, 0.32 A | currents [assumed / derived] in T-0052; at most 4 A by the fuse |
| Switches, cover loop, every signal pair, fixed or moving | **24 AWG stranded, high-flex (silicone or PVC fine-strand)** | about 1 mA | 24 AWG is the thinnest a lever connector takes (decision 3); current [assumed] ICD-02 |
| Motors | **the bought cable's own wire**, not cut | 0.31 to 1.0 A RMS per phase | gauge not stated by sellers `[assumed]` 22–26 AWG; the drivers limit current |

No wire on the 24 V side is thinner than 22 AWG except the bought motor cables. Moving wires are the same sizes as
fixed ones, in high-flex stranding; no solid-core wire anywhere.

### 3. Connectors: the board's own plugs, pre-crimped leads, lever connectors

- **At the board**, each lead ends in the plug the socket takes: motor sockets 4-pin, fan and switch sockets 2-pin,
  the Z-probe header 5-pin, the thermistor socket 2-pin, all JST-XH 2.54 mm style `[assumed: the usual for this board
  family; the maker's sixteen V3.0 and V3.0.1 PDFs, searched as text by the same CI job, name the sockets
  ("XM、 YM、 ZAM、ZBM、 EM", "TH0、 THB") but not their housing; B-002 stage 1 confirms by eye before anything is cut]`; power input, E0 and HB are screw terminals
  `[assumed, same]`. These plugs come as **pre-crimped pigtail leads** (a plug with about 150–300 mm of wire), so no
  builder crimps.
- **Joins** between a pigtail and the run to the part are **WAGO 221 lever connectors**: 221-412 (two wires),
  221-413 (three), "0.2–4 mm² [24–12 AWG] (Solid/Stranded)", UL 600 V, up to 20 A
  [verified: https://cdn.automationdirect.com/static/specs/221serieslevernuts.pdf, 2026-12-06 (stored copy, 2026-12-05)].
  A pigtail thinner than 24 AWG is stripped twice the length and folded back on itself before it goes in
  `[assumed adequate; B-002 stage 1 adds a 10 N pull test on one folded join]`.
- **Joins sit only at fixed ends**: in base 2 beside the track loop's fixed end, in the tower base, and on the
  cart where a motor's own lead meets its extension. No lever connector rides inside a cable chain.
- **Motors**: a bought cable, XH2.54 4-pin at the board to 6-pin at the motor, 2 m, so every motor (1,100 to
  1,550 mm needed, ICD-02 section 4) is reached with one cable and the slack is coiled at the board end. The class
  exists ("Nema 17 stepper motor 6-pin connector to XH2.54 4-pin connector", "Approximately 2 meter long"
  [verified: https://partsbuilt.com/cable-stepper-motor-ph-to-xh2-54-4-pin-2-meter-clearance, 2026-12-06, but out of
  stock]); `bom` finds a stocked listing. That both NEMA 17s and the NEMA 11 have a detachable 6-pin socket on the
  body is `[assumed]`; if the NEMA 11's lead is fixed, its four wires meet the 2 m cable's cut end in four 221-412s
  on the lift carriage.
- **USB**: Pi USB-A to the board's Micro-B, 0.5 m data cable; the board's `USB_PWR` jumper stays off (T-0052).

### 4. The three doubtful parts

| Part | Route without solder | Tag | Result |
| --- | --- | --- | --- |
| **Vacuum sensor** | The Adafruit 3965 (S-010) has no plug: its guide says "Be sure to solder all pins". **Replace it with the SparkFun Qwiic MicroPressure Sensor (SEN-16476)**: the same Honeywell sensor family ("MPRLS0025PA00001A"), "two Qwiic connectors", address 0x18, "input voltage range should be between 1.8-3.6V"; its port takes "any tubing with an inner diameter of 2.5mm" (our tube S-011 is 4 mm OD × 2.5 mm ID). It reaches the Pi's header through a **Qwiic to female-socket jumper cable** (SparkFun CAB-17261, 150 mm, $1.95): four separate sockets, so they go on pins 1, 3, 5 and 14 around the screen's plug | Adafruit: [verified: https://learn.adafruit.com/adafruit-mprls-ported-pressure-sensor-breakout?view=all, 2026-12-06]. SparkFun: [verified: https://learn.sparkfun.com/tutorials/sparkfun-qwiic-micropressure-hookup-guide/all, 2026-12-06 (stored copy)]; price $37.95, in stock [verified: https://www.sparkfun.com/products/16476, 2026-12-06]; cable [verified: https://www.sparkfun.com/flexible-qwiic-cable-female-jumper-4-pin.html, stored copy 2026-10-27]. That Adafruit's Python driver reads it unchanged (same chip, same address) `[assumed]`: SparkFun publishes only an Arduino library | **Solved, by a parts swap** proposed to `bom` (+ $9.95 incl. the cable) |
| **Cut light strip** | The strip (S-004) is cut on its marks; each 100 mm piece takes a **2-pin solderless clip connector with a 15 cm lead** (S-030, already in the register, sold as the strip's accessory). The two clip leads and the regulator's output meet in two WAGO 221-413s | S-030 [verified by T-0022 in the register, 2026-12-04; the shop page could not be re-read today]. Lead gauge not stated: folded if under 24 AWG (decision 3) | **Solved, no change** |
| **24 V → 5 V regulator** | **Mean Well DDR-15G-5**: DC-DC, input 9–36 V, output 5 V 3 A, 54.5 × 17.5 × 90 mm, screw terminals `[assumed: the series' usual]`; laid flat in base 1 on a printed clip, not on a DIN rail. Inputs from FAN1's pigtail, outputs to the two 221-413s | input, output and size from DigiKey 5896-DDR-15G-5-ND [verified: https://www.digikey.com.br/en/products/detail/mean-well-usa-inc/DDR-15G-5/8681195, 2026-12-06, read through a page summary], **0 in stock, 17 weeks**; also listed by RS 175-7775 and Jameco 2275871 (pages not read) | **Solved** if stock is found at the order point. Second choice: the potted "8–35 V in, 5 V out, flying leads" class T-0052 named; the one listing read (Fruugo) contradicts itself and the Superbright LVC-12V5-3A says "Input Voltage 12 VDC" (ruled out at 24 V) [verified: both pages, 2026-12-06] |

The Mean Well part was chosen over the potted modules because its data are published by a known maker and its input
(36 V) has 50 % margin over 24 V; the potted modules found today state their limits inconsistently.

### 5. Labels: the wire's ID and its socket, at both ends

Every lead carries a wrap-around label at **both ends**, printed from ICD-02 section 8: the wire ID and the socket
it plugs into, e.g. `W03 ZAM` at the board end and `W03 ZAM` at the motor. IDs are `W01` to `W23`, one per lead,
in the order of the table. The guide's wiring step is "match the label to the socket name printed on the board".
Labels are self-laminating wrap labels `[assumed]` (any laser-printable kind; `bom` picks one). 24 V wires are
red (+) and black (−); signal pairs any colours, since the label carries the meaning.

### 6. The contact switches have solder lugs (a fourth doubt, found here)

The ten contact switches in the register (S-015, Omron D2F-01FL-D) are the **solder-terminal** version: RS lists
the family as "Hinge Lever Micro Switch, Solder Terminal, 100 mA, 125 V ac, 30 V dc, SPDT"
[verified: https://uk.rs-online.com/web/p/micro-switches/6821484, search result title, 2026-12-06]. Omron's D2F
data sheet settles it: the family comes only with "Self-clinching PCB, right-angled, left-angled, and solder
terminals"; the suffix "-D" is "Compact solder terminals"; "01" is "Micro loads (0.1 A at 30 VDC)"; body
"12.8×6.5×5.8 (W×H×D)" [verified: https://www.farnell.com/datasheets/659393.pdf, read by the CI job
`.github/workflows/elec-wiring.yml` (ladder rung 2) on this branch, 2026-12-06]. So **no D2F is pre-wired or
quick-connect**. Omron's sealed D2HW family is offered in "lead wire terminal types" [verified:
https://www.digikey.com/en/product-highlight/o/omron/d2hw-sealed-snap-switch, 2026-12-06, through a page summary],
but its datasheet (model scheme, low-current contact, size against the D2F seats cad has drawn) could not be read
from a session, and Omron's server refused the CI runner too (HTTP 403, same job); a pre-wired D2GW found at RS is normally-open only and cannot be wired normally closed as the home,
wall-end and cup switches are.

**Decided: the promise is narrowed, for now.** The builder solders two wires to each switch: up to **20 joints on
ten switches**, on large open lugs, the easiest joint there is. Every other connection stays solder-free. This is
listed for Tyler in `human/REVIEW.md` (the report's "would need re-approval" names soldering beyond the three
doubtful parts). It is undone by one register row and one seat change if a pre-wired, normally-closed-capable,
low-current switch is found: proposed as a `bom` task that reads the D2HW datasheet through GitHub Actions (rung 2).

### 7. Stop button: no, with a hole reserved

**No hardware stop button in the MVP** (C-46 stands). The ways to stop, fastest first: the Stop button on the
screen and in the app (Moonraker's emergency stop, ICD-03 section 3), any cover lifted (ADR-0018), and pulling the
24 V plug at the tower's left end, which cuts motors, pump, valve and lights at once while the Pi keeps the catalog.
**`cad` reserves a 16 mm knockout beside the jack** in the same end wall (a printed skin of 0.6 mm), so a latching
stop button wired in series after the fuse can be added later with no reprint.

## Consequences

- ICD-02 gains section 8, one table naming every lead, its socket or pin, size, current, connector, length and
  label; the guide and the firmware read from it.
- `bom` (new rows): SparkFun SEN-16476 replacing S-010, CAB-17261, Mean Well DDR-15G-5 (S-row for the regulator),
  inline fuse holder and 4 A ATO fuses (3), WAGO 221-412 (about 15) and 221-413 (2), pre-crimped XH pigtails
  (2-pin ×6: X, Y, Z home, valve, regulator, cover loop; 5-pin ×1: cup and wall-end), six female-socket jumper
  wires for the tray switches at the Pi, three 2 m motor cables, 18 AWG (1 m red, 1 m black), 22 AWG (2 m), 24 AWG
  high-flex (about 20 m in two colours), wrap labels. Nothing is ordered (ADR-0023).
- `cad`: a seat for the fuse holder in the tower base, a flat clip for the regulator (54.5 × 90 mm footprint, 17.5 mm
  tall) in base 1, a place for the lever connectors at the track loop's fixed end, the 16 mm knockout. The
  sensor must sit within 150 mm of the Pi's header (its cable length).
- `qa`: B-002 stage 1 adds: look at the board's connectors and confirm XH 2.54 before cutting anything; a 10 N pull
  test on one folded join; fuse holds with all motors moving and the pump on (no blow in 10 min).
- `docs`: the wiring chapter says "two plugs, no mains, solder only the switch wires".
- RK-20 (two supplies in either order) is unchanged by this ADR.

## Alternatives not taken

| Alternative | Why not |
| --- | --- |
| No fuse; rely on the adapter's hiccup | A 4–5.6 A fault would heat a 22 AWG wire without tripping it; the fuse and holder cost about $2 |
| Fuse at the board's input | Leaves the 0.75 m run unprotected and puts the fuse where the builder must reach past the board |
| Crimped connectors throughout | Needs a crimp tool and skill the builder does not have (R11) |
| Keep the Adafruit sensor and solder its header | Four joints on 2.54 mm pins next to a sensor die: the hardest joints in the build; $9.95 avoids them |
| A Pi GPIO screw-terminal HAT for the tray switches | Covers the screen's power pins and the sensor's; adds a part |
