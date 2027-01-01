# ADR-0019: Wiring and protection — one fuse, two wire sizes, plugs and lever connectors, labels from one table

Status: Proposed (T-0087, 2026-12-06; revised by T-0194, 2026-12-10)
Lanes affected: `elec` (owner), `bom` (new rows), `cad` (fuse, regulator and connector seats, a reserved hole),
`fw` (switch polarity, decision 11; lights stay on/off, decision 10), `docs` (the wiring chapter), `qa` (bench checks), `mech` (switch part, see decision 6)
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

**A 4 A ATO blade fuse, Littelfuse 0287004.U (287 series, 32 V; the successor of the 257 series' 0257004.PXPV, pink;
"0287004" is the series stem the data sheet prints, 0287004.U the orderable part, register S-062)**,
in an inline holder with 18 AWG leads, in the positive wire straight after the jack adapter (S-033) in the tower
base's left end wall, before the 1.05 m run to the board (ICD-02 section 7; 0.95 m until T-0243 routed it through the drawn notches). Any ATO/ATC 4 A 32 V blade with the same curve will do. The
holder's leads go into the jack adapter's screw terminal and a lever connector (decision 3); nothing is soldered or
crimped.

What the fuse does, from the maker's opening-time table for the 287 (and 257) series, 3 to 40 A ratings
[verified: https://www.mouser.com/catalog/specsheets/littelfuse_littelfuse_atof_datasheet.pdf (stored copy 2026-12-09) and
https://www.farnell.com/datasheets/5428.pdf (Littelfuse 257 catalogue page), both read 2026-12-10]:

| Current through a 4 A fuse | Share of rating | Opens in | So |
| --- | --- | --- | --- |
| 4.4 A | 110 % | not before 360,000 s (100 h) | carries it, in effect for ever |
| 5.4 A | 135 % | 0.75 s to 600 s | may take ten minutes |
| 6.4 A | 160 % | 0.25 s to 50 s | |
| 8 A | 200 % | 0.15 s to 5 s | |
| 14 A | 350 % | 0.08 s to 0.5 s | |

Littelfuse's own note on low overloads: "fuse behavior at these currents can be difficult to predict" and "low-value
overloads are not generally considered part of the fuse specifications" [verified:
https://m.littelfuse.com/~/media/files/littelfuse/technical%20resources/documents/application%20notes/littelfuse%20fuse%20low%20overload%20performance.pdf,
stored copy, its date not recorded, read 2026-12-10].

The adapter (S-018) goes into hiccup at 110 to 150 % of 90 W, i.e. 4.1 to 5.6 A at 24 V `[derived from verified:
GST90A datasheet, Context]`. Put together (**corrected by T-0194**; T-0087 said the fuse "opens first" between 4 and
5.6 A, which the curve does not support):

- **Between 4 and about 5.4 A the fuse does not reliably open, and the adapter may not hiccup either.** The ceiling
  there is the adapter's own limit, about 5.6 A, so **every power wire this design adds is sized to carry 5.6 A
  for as long as the fault lasts** (decision 2), and the fuse is not counted on for it.
- **The fuse protects against two things the adapter does not:** (a) **a bigger supply plugged in** (a builder's spare
  24 V 10 A brick, say): anything over 8 A opens the fuse within 5 s, and the board's own 20 A fuse protects nothing;
  (b) **a hard short that a substitute supply would feed without limit**. With S-018 itself, a hard short is ended by
  the adapter's hiccup, with or without the fuse.
- Normal draw is about 1.9 A `[derived from assumed]` (T-0052), so 4 A carries it at under half its rating with room
  for the pump's start.
- Why at the jack: everything downstream, including the 1.05 m run, is covered; the fuse is reachable by lifting the
  tower's back cover (ADR-0018) without touching the board.
- Holder: Del City 78325, "ATC/ATO Inline Fuse Holder, Black w/ Red Leads, 18 Ga, 10 Amp, 32V (1 MIN)", $1.294 at 1,
  "IN STOCK"; lead length not stated [verified: https://www.delcity.net/store/fuses-fuse-accessories/holders-circuit-taps/atc-ato-blade/inline-without-led/78325/, read 2026-12-10].
  The fuse's price is not read: `bom` prices it with two spares.
- Branches get no fuse of their own: the pump and valve are switched by board outputs (heater 8 A, fans 1 A each
  [verified in finding T-0052]), the motor drivers limit their own current, and the regulator carries "full protective
  functions" [verified: Mean Well DDR manual, decision 4], with input reverse-polarity protection [verified: RS 175-7775,
  decision 4].

### 2. Wire sizes: 18 AWG for every power run, 24 AWG for signals (revised by T-0194)

| Circuit | Size | Carries | Tag |
| --- | --- | --- | --- |
| Every 24 V run this design cuts: jack → fuse → board `POWER IN`; E0 → pump; the FAN0 and FAN1 extensions to the valve and the regulator | **18 AWG**, red (+) and black (−) | 1.9 A in all; 0.06 to 0.50 A per branch; at most 5.6 A in a fault (decision 1) | 18 AWG is rated 7 A in Mean Well's own table ("AWG 18 ... 0.8 mm² ... 7A") [verified: https://www.meanwell.com/Upload/PDF/DDR%20DIN%20rail%20power%20supply.pdf, stored copy, its date not recorded, read 2026-12-10]; it is above the adapter's 5.6 A |
| The regulator's 5 V output to the two 221-413s | **18 AWG** | 0.24 A (T-0208's lights); at most 3 A, the regulator's rating | same; the regulator's own limit caps it |
| Switches, cover loop's run to the board, tray switches, every signal pair, fixed or moving | **24 AWG stranded, high-flex (silicone or PVC fine-strand)** | under 1 mA (decision 9) | 24 AWG is the thinnest a lever connector takes (decision 3) |
| Motors | **the bought cable's own wire**, not cut | 0.31 to 0.8 A RMS per phase | gauge not stated by sellers `[assumed]` 22–26 AWG; the drivers limit current |

**Thinner bought leads, each behind something that limits it** (point 3 of T-0194; T-0087's "no 24 V wire thinner than
22 AWG" was not true of the pigtails):

| Lead | Gauge | Limited by |
| --- | --- | --- |
| The 2-pin XH pigtails on FAN0 and FAN1 (valve, regulator), 150 mm | **26 AWG** [verified: Pololu 1164, "two 26AWG stranded conductors", https://pololu.com/product/1164, read 2026-12-10] | the fan output's 1 A [verified in finding T-0052]; normal 0.21 A and 0.06 A. A fault above 1 A on a fan output is a failure of the board's output transistor, which the 26 AWG lead outlasts `[assumed]` |
| The light strips' leads, 350 mm (S-068; *2026-12-27, T-0478: soldered to the strips, were the clips' own 15 cm*) | 24 AWG | the regulator, 3 A, on the 5 V side only; 0.12 A each |
| Motor cables | not stated `[assumed]` | the drivers |
| The cover loop's 28 AWG (T-0178) | 28 AWG | 3.3 V through the pull-up, under 1 mA; no power |

So the rule for the guide is: **every power wire you cut is 18 AWG; the only thinner power wires are bought leads,
and none of them is longer than 150 mm on the 24 V side.** Moving wires are high-flex; no solid-core wire anywhere.
This is one gauge fewer than T-0087's three (22 AWG is dropped): one reel of red and one of black 18 AWG serve every
power run.

### 3. Connectors: the board's own plugs, pre-crimped leads, lever connectors

- **At the board**, each lead ends in the plug the socket takes: motor sockets 4-pin, fan and switch sockets 2-pin,
  the Z-probe header 5-pin, the thermistor socket 2-pin, all JST-XH 2.54 mm style `[assumed: the usual for this board
  family; the maker's sixteen V3.0 and V3.0.1 PDFs, searched as text by the same CI job, name the sockets
  ("XM、 YM、 ZAM、ZBM、 EM", "TH0、 THB") but not their housing; B-002 stage 1 confirms by eye before anything is cut]`; power input, E0 and HB are screw terminals
  `[assumed, same]`. These plugs come as **pre-crimped pigtail leads** (a plug with 150 mm of 26 AWG, ends stripped
  and tinned: Pololu 1164 for the 2-pin [verified above]), so no builder crimps. The 5-pin pigtail is not yet found
  (`bom`).
- **Joins** between a pigtail and the run to the part are **WAGO 221 lever connectors**: 221-412 (two wires),
  221-413 (three), "0.2–4 mm² [24–12 AWG] (Solid/Stranded)", UL 600 V, up to 20 A
  [verified: https://cdn.automationdirect.com/static/specs/221serieslevernuts.pdf, stored copy dated 2026-12-05, read 2026-12-06].
  A lead thinner than 24 AWG is folded before it goes in, so that the bare end is 11 mm long and thick enough (T-0581, T-0591):

  | Wire | One end's copper | Strip | Fold | In the clamp |
  | --- | --- | --- | --- | --- |
  | 26 AWG pigtails (S-055) | about 0.13 mm² | 22 mm | once, in half | about 0.26 mm² |
  | **28 AWG cover wire, `W15` (S-077)**, 7 strands of 0.127 mm | 7 × π/4 × 0.127² = 0.089 mm² | **33 mm** | **twice, in three** | **0.27 mm²**; in half it would be 0.18 |
  | **28 AWG socket jumpers at the Pi, `W21` to `W23` (S-065)**, 7 strands of 36 AWG (0.127 mm) | the same 0.089 mm² | **33 mm** | **twice, in three** | **0.27 mm²** |

  The maker's own sheet takes "Solid conductor 0.2 … 4 mm²", "Stranded conductor 0.2 … 4 mm²" and "Fine-stranded conductor
  0.14 … 4 mm²", all "24 … 12 AWG", strip length 11 mm [verified: https://www.farnell.com/datasheets/4592254.pdf, 2026-12-31;
  the same in https://netxl.com/netxl.com/docs/221-412-data-sheet.pdf]. It does not say whether seven strands count as fine, and
  it says nothing about folding, so both 28 AWG wires, W15 and the jumpers, go in at a size that is inside all three ranges
  (in half, 0.18 mm², they would be inside the fine-stranded one only). One rule for one wire: 28 AWG in three, 26 AWG in half.
  Strands [verified: register S-077, read 2026-12-11; https://adafruit.com/product/1950, 2026-12-31, "28 AWG (7 strands @ 36 AWG)"]. That a folded end
  holds is `[assumed adequate; B-002 step 36 (c) pulls S-077 folded in three at 10 N [assumed]]`; the jumpers have the same copper,
  so that pull stands for them too. A jumper reaches 11 mm less than folded in half; the tray pairs' 600 mm still covers it.
- **Where joins may sit** (restated by T-0194; T-0087 said "fixed ends only" and then put joins on the cart): **a join
  sits only where the wire is clamped on both sides and does not bend in use**: at a fixed end (base 2 beside the track
  loop's fixed end, the tower base, base 1), or **on a moving body (the cart, the lift carriage) past the end clamp of
  its cable chain**, cable-tied to that body within 30 mm on each side `[assumed]`. **No lever connector rides inside
  a cable chain** or in a wire's free span. So the fallback joins for a motor whose lead is fixed (four 221-412s on the
  cart for the track motor, on the lift carriage for the NEMA 11) are allowed, clamped this way.
- **How many** (counted by T-0194 from ICD-02 section 8, and again by T-0240 after T-0400; T-0087 said "about 15"):

  | Lead | 221-412 | 221-413 | When |
  | --- | --- | --- | --- |
  | `W01` fuse holder's far lead to the red run | 1 | | always |
  | `W07` FAN0 pigtail to the valve run | 2 | | always |
  | `W08` FAN1 pigtail to the regulator run (the 150 mm pigtail does not reach base 1) | 2 | | always |
  | `W09` regulator output to the two strips' leads | | 2 | always |
  | `W10`, `W11`, `W12` home switch pigtails to their pairs | 6 | | always |
  | `W13` + `W14` the 5-pin pigtail's four used wires to the cup and wall-end pairs | 4 | | always |
  | `W15` TH0 pigtail to the cover loop | 2 | | always (wire T-0178's) |
  | `W21` to `W23` socket jumpers at the Pi to the tray pairs | 6 | | always |
  | `W21` to `W23` the two halves of each tray pair, in the lift tower (T-0400) | 6 | | always |
  | **Always** | **29** | **2** | |
  | `W06` pump's own leads, if short | 2 | | if the pump's leads do not reach E0 |
  | `W03` track motor, if its lead is fixed | 4 | | if no 6-pin socket on the body |
  | `W05` reach motor, if its lead is fixed | 4 | | same |
  | **At most** | **39** | **2** | |

  Buy **forty 221-412** and **one 221-413 pack**: eleven spare at 29, one at 39. (Thirty and seven spare until T-0400 added
  the six in the lift tower.)
- **Motors**: a bought cable, XH2.54 4-pin at the board to 6-pin at the motor, 2 m, so every motor (1,100 to
  1,650 mm needed, ICD-02 section 4) is reached with one cable and the slack is coiled at the board end. The class
  exists ("Nema 17 stepper motor 6-pin connector to XH2.54 4-pin connector", "Approximately 2 meter long"
  [verified: https://partsbuilt.com/cable-stepper-motor-ph-to-xh2-54-4-pin-2-meter-clearance, 2026-12-06, out of
  stock]; the listing `bom` found next returned 404, T-0102); **no stocked listing is named yet** (`bom`). That both
  NEMA 17s and the NEMA 11 have a detachable 6-pin socket on the body is `[assumed]`. **These cables ride in all three
  chains and no seller states a flex rating** `[assumed adequate]`: the chains' radii are 26.5, 20 and 12.5 mm, and
  the reach cable crosses the 20 mm one *[2026-12-24, T-0422: as drawn 24.9, 15 and 12.5; the reach cable crosses the 15 mm one]*. If B-002 stage 2's lift rig or the first build shows a cable failing, the
  fallback is to cut the cable at the chain's fixed end and run the chain length in the same 24 AWG high-flex wire
  as the switches (four wires), joined at both clamped ends by 221-412s as above.
- **USB**: Pi USB-A to the board's Micro-B, **0.8 m** data cable (S-059, SparkFun CAB-15428 [verified: register row
  S-059, read by T-0143, 2026-12-09]; T-0052 had 0.5 m and the register bought what was in stock); the extra 0.3 m is
  coiled in base 1. The board's jumper printed `SW_USB` stays off (T-0052; `USB_PWR` is the
  schematic's name for it, finding T-0416).

### 4. The three doubtful parts

| Part | Route without solder | Tag | Result |
| --- | --- | --- | --- |
| **Vacuum sensor** | The Adafruit 3965 (S-010) has no plug: its guide says "Be sure to solder all pins". **Replace it with the SparkFun Qwiic MicroPressure Sensor (SEN-16476, now register S-049)**: the same Honeywell sensor family ("MPRLS0025PA00001A"), "two Qwiic connectors", address 0x18, "input voltage range should be between 1.8-3.6V"; its port takes "any tubing with an inner diameter of 2.5mm" (our tube S-011 is 4 mm OD × 2.5 mm ID). It reaches the Pi's header through a **Qwiic to female-socket jumper cable** (SparkFun CAB-17261, 150 mm, S-050): four separate sockets, so they go on pins 1, 3, 5 and 14 around the screen's plug | Adafruit: [verified: https://learn.adafruit.com/adafruit-mprls-ported-pressure-sensor-breakout?view=all, 2026-12-06]. SparkFun: [verified: https://learn.sparkfun.com/tutorials/sparkfun-qwiic-micropressure-hookup-guide/all, stored copy, its date not recorded, read 2026-12-06]; price $37.95 [verified: register S-049, read through CI by T-0102, 2026-12-09], stock not readable from the page's static text; cable $1.95 [verified: register S-050, read through CI by T-0102, 2026-12-09], stock not readable (T-0087's reading was a stored copy of 2026-10-27, partly through a page summary). That Adafruit's Python driver reads it unchanged (same chip, same address) `[assumed]`: SparkFun publishes only an Arduino library | **Solved, by a parts swap** (now in the register) |
| **Cut light strip** | The strip (S-004) is cut on its marks; each piece takes a **2-pin solderless clip connector with a 15 cm lead** (S-030, already in the register, sold as the strip's accessory). The two clip leads and the regulator's output meet in two WAGO 221-413s | S-030 [verified by T-0022 in the register, 2026-12-04; the shop page could not be re-read]. Lead gauge not stated: folded if under 24 AWG (decision 3) | **Solved, no change.** ***Changed 2026-12-27 (T-0478):** in the machine two 24 AWG wires are soldered to each strip's pads, at the bench: a clip is wider than the strip it grips and has no room beside it in bay 1, its size is on no page read, and its 15 cm lead does not reach the connectors' cells. S-030 stays for B-001* |
| **24 V → 5 V regulator** | **Mean Well DDR-15G-5 (S-057)**: DC-DC, "INPUT: 9~36VDC", "OUTPUT: 5V 2.7A (9~12Vin) / 5V 3A (12~36Vin)", **screw terminals** taking AWG 18 to 14, 6 mm strip, 4.4 lb-in; "full protective functions"; input reverse-polarity protection; "No minimum load required"; isolated output ("4KVdc I/O isolation"); 17.5 mm wide, 54.5 mm deep, 90 mm tall; DIN rail TS35, but laid flat in base 1 on a printed clip. Input from FAN1 (decision 10), output to the two 221-413s | manual: [verified: https://www.meanwell.com/Upload/PDF/DDR%20DIN%20rail%20power%20supply.pdf, stored copy, its date not recorded, read 2026-12-10]; protections, isolation, width and depth [verified: https://uk.rs-online.com/web/p/dc-dc-converters/1757775, stored copy dated 2026-09-23, read 2026-12-10]; 90 mm height [verified: DigiKey 5896-DDR-15G-5-ND, 2026-12-06, through a page summary only]. **Stock:** TRC Electronics $26.27, "304 in stock, ready to ship" [verified: register S-057, read by T-0143, 2026-12-09]; RS UK 175-7775 £23.21, 823 in stock in its copy of 2026-09-23 (second seller, date old); DigiKey showed 0 at 17 weeks on 2026-12-06 (page summary) | **Solved**: two sellers, one read this week. Fallback if both are out at the order point: the same maker's DDR-15L-5 (18–75 V in) `[assumed: same case]`, not read |

The Mean Well part was chosen over the potted modules because its data are published by a known maker and its input
(36 V) has 50 % margin over 24 V; the potted modules found state their limits inconsistently.

### 5. Labels: the wire's ID and its socket, at both ends

Every lead carries a wrap-around label at **both ends**, printed from ICD-02 section 8: the wire ID and the socket
it plugs into, e.g. `W03 ZAM` at the board end and `W03 ZAM` at the motor. IDs are `W01` to `W23`, one per lead,
in the order of the table. The guide's wiring step is "match the label to the socket name printed on the board".
Labels are self-laminating wrap labels `[assumed]` (any laser-printable kind; `bom` picks one). 24 V wires are
red (+) and black (−); signal pairs any colours, since the label carries the meaning.
*[2026-12-31, T-0585: two exceptions, at the switch only. `W10` has no label beside its switch, for want of room (T-0551), and
the switch halves of `W21` to `W23` have one only at their free ends: a label does not go through the way in the input/output bin.
2027-01-01, T-0588: a third, `W13`: none at the cup switch, because its wires go through a 2 mm hole at the pick head.]*

### 6. The contact switches have solder lugs (a fourth doubt, found here); what is soldered in all

The contact switches in the register (S-015, Omron D2F-01FL-D, ten bought, eight used) are the **solder-terminal**
version. Omron's D2F data sheet settles it: the family comes only with "Self-clinching PCB, right-angled, left-angled,
and solder terminals"; the suffix "-D" is "Compact solder terminals"; "01" is "Micro loads (0.1 A at 30 VDC)"; body
"12.8×6.5×5.8 (W×H×D)" [verified: https://www.farnell.com/datasheets/659393.pdf, Omron B036-E1-08, read by the CI
job `.github/workflows/elec-wiring.yml` (ladder rung 2), check run 146027376601, 2026-12-06, and again through a
stored copy dated 2026-12-10, read 2026-12-10]. So **no D2F is pre-wired or quick-connect**. (T-0087 also cited an RS
search result's title for this; a title is not a read page, so it is dropped as evidence.)

**A pre-wired switch does exist (RK-31, answered by T-0194):** Omron's sealed D2HW family has "molded lead wires"
models, SPDT, with a hinge lever: **D2HW-C211M** (M3-screw mount), D2HW-BL211M and D2HW-EL211M (posts), leads 30 cm,
gold-alloy contacts, minimum applicable load "5 VDC 1mA" like the D2F-01; but its hinge lever needs **0.75 N** to
operate against the D2F-01FL's **0.25 N**, and its body size could not be read from the drawings [verified:
https://www.digikey.hk/htmldatasheets/production/883792/0/0/1/d2hw-c222mr.html, Omron B105-E1-12, stored copy, its date not recorded, read
2026-12-10; D2F-01FL "0.25 N {25 gf}" from the D2F data sheet above]. Three times the force matters at the cup (a
card is pressed by it) and at the trays' grub-screw nose, and the seats cad has drawn are D2F seats; so **the D2F
stays and its wires are soldered** until a `mech` task checks the D2HW against the seats and the forces.

**Every used lug is taped, none left bare and none sleeved** (T-0400): two turns of polyimide tape a joint, the room and the reason in
ICD-02 section 8.

**Decided: the promise is narrowed.** The builder solders:

| Part | Joints (MVP) | Why | Tag |
| --- | --- | --- | --- |
| Eight D2F switches (cup, three home, three trays, wall end) | 16 | solder lugs, above | [verified: D2F data sheet] |
| Eight reed sensors (T-0178: each reed's own 30 AWG leads joined to the 28 AWG run; the five lid reeds' cut to 60 mm, the three back reeds' to 40) | 16 | T-0178's choice; lid reeds' joints taped, back reeds' under heat-shrink | ICD-02 section 6 (T-0289) |
| Three plugs at the posts' feet (Molex 2181130204, one ready-made lead cut in two), both wires of each half | 12 | the post goes on after its base (T-0362) | ICD-02 section 6 |
| Four pairs of joint contacts (Adafruit 5467), four pins used on each of eight halves | about 32 | the part is "a straight solderable connection to your PCB"; no wire version | [verified: https://www.adafruit.com/product/5467, stored copy dated 2026-10-26, read 2026-12-10]; count [derived] |
| Two light strips (S-004), two wires on the cut pads of each | 4 | a clip has no room beside the strip in bay 1 (T-0478) | [derived from CAD] |
| **In all** | **about 80 joints** (64 before T-0362, 76 before T-0478) | | |

T-0087's "every other connection stays solder-free" was wrong: it did not count the cover loop, which T-0178 (reeds)
and T-0187 (a contact pair at every joint) added after it. **Every power connection, every connection at the board and
at the Pi, and every join between a part's run and its plug stays solder-free.** The soldering is on parts' own lugs
and leads, done at the bench before the part goes into its seat, never inside the machine. The elec report says so
(`lanes/elec/RECORD.md`, Summary). This is listed for Tyler in `human/REVIEW.md` (the report's "would
need re-approval" names soldering inside the machine, soldering anything but parts' own lugs and leads, and bench joints
well past about 64; T-0362's plugs make it about 76).

### 7. Stop button: no, with a hole reserved

**No hardware stop button in the MVP** (C-46 stands). The ways to stop, fastest first: the Stop button on the
screen and in the app (Moonraker's emergency stop, ICD-03 section 3), any cover lifted (ADR-0018), and pulling the
24 V plug at the tower's left end, which cuts motors, pump, valve and lights at once while the Pi keeps the catalog.
**`cad` reserves a 16 mm knockout beside the jack** `[assumed: 16 mm is a common panel hole for latching buttons; no
part read]` in the same end wall (a printed skin of 0.6 mm `[assumed]`), so a latching stop button wired in series
after the fuse can be added later with no reprint.

### 8. Reversed polarity at the jack's screw terminals: a meter check before the board, not a part

The adapter's barrel plug cannot be reversed, but the jack adapter (S-033) has two screw terminals, and a builder can
put the red wire on the wrong one. Neither the maker's wiki nor the V3.0 user manual mentions reverse-polarity
protection on the board's power input; they say "Power input: DC 12/24V" and "The wiring must be done before
powering on" [verified: https://global.bttwiki.com/SKR%20MINI%20E3.html and
https://grobotronics.com/images/companies/1/BTT%20SKR%20MINI%20E3%20V3.0%20user%20manual.pdf, read 2026-12-10]; so
the board is taken as **unprotected** `[assumed]`. The regulator is protected (decision 4); the motors and pump are
behind the board.

**Decided:** no protective part. The guide's power step: wire the jack, fuse and run with the **board end free**;
plug in the adapter; touch a meter to the two free ends: **+24 V on red**; unplug; only then put them in `POWER IN`.
The jack's terminals are labelled `+` and `−` with the `W01` label. Cost: one step and a meter (the bench kit has
one, B-002). The alternative, a series Schottky diode in the red run, adds a part, a join and about 0.9 W of heat
`[derived from assumed: 0.45 V × 1.9 A]` and is kept for later.

### 9. Very small currents through the switches

| Input | Pull-up | Current through the closed contact | Tag |
| --- | --- | --- | --- |
| Board switch inputs (X, Y, Z, cup, wall end) | the controller's internal pull-up, switched on by `^` (Klipper) | about 0.07 to 0.1 mA | pull-up of 30 to 50 kΩ `[assumed]`; whether the board adds its own resistor is not read (T-0052, T-0071 did not find it). T-0087's "about 1 mA" had no source |
| Trays at the Pi | the Pi's pull-up | about 0.07 mA | about 50 kΩ `[assumed]` |
| Cover loop on TH0 | the thermistor socket's resistor | about 0.7 mA | 4.7 kΩ `[assumed]` (ICD-02 section 6) |

The D2F-01's **minimum applicable load is "1 mA at 5 VDC"**, gold-alloy crossbar contacts, contact resistance 100 mΩ
max., and Omron calls the minimum "the N-level reference value" (a failure-rate reference, not a hard limit) [verified:
D2F data sheet above, stored copy dated 2026-12-10, read 2026-12-10]. **All eight switches run under it**, by about ten times. The D2HW
states the same 1 mA, so swapping switches does not help.

**Decided: accept it, and test it.** Gold crossbar contacts at a few volts and tens of microamps are the usual way 3D
printer end stops are wired (Klipper's stock config for this board reads its switches through the internal pull-up,
`endstop_pin: ^PC0` [verified: Klipper v0.14.0 `config/generic-bigtreetech-skr-mini-e3-v3.0.cfg`, read 2026-12-10]),
and every input here fails safe on an open contact (decision 11). `qa` adds to B-002 stage 1: 1,000 presses of one
D2F on a board input, no missed or extra transition `[assumed threshold]`. If it fails, the fix is a **3.3 kΩ
wetting resistor** from 3.3 V to each input (1 mA), in the input's lever connector at the fixed end `[assumed: a
resistor lead fits a 221]`, with no change to the switch.

### 10. FAN1 switches the regulator full on or full off

The lights' output is a plain on/off pin: `[output_pin lights]` has no `pwm` line, and Klipper's default is "pwm:
False ... the value fields should be either 0 or 1" [verified: Klipper v0.14.0 `docs/Config_Reference.md`, read
2026-12-10; `simulation/klipper/config/machine.cfg`]. **It must stay so**: a DC-DC converter's input must not be
chopped by a PWM output. `fw`: never set `pwm: True` on `lights`. The board's fan outputs are switched transistors on
one side of the load (FAN0 "PL4009" [verified in finding T-0052]; which side, `[assumed]` the negative, as usual), so
the regulator's −Vin is switched, not ground; that is fine because its output is isolated ("4KVdc I/O isolation",
decision 4) and the strip touches nothing else. Its start-up current through a 1 A fan output is `[assumed]` within
the output's rating; B-001 switches the lights 100 times.

### 11. Every switch wired so a broken wire reads the safe way: board switches normally closed, `^PIN` (T-0194, ninth point)

Each D2F on the board is wired on its **common (C) and normally-closed (NC)** lugs, between the input and ground. At rest the
contact is closed and the input reads **low**; **pressed, or with a broken wire or a lost plug, it reads high**. In
Klipper an input with `^` and no `!` reports "triggered" when it reads high (`query_endstop` returns `pin_value ^
invert`; homing waits for `triggered ^ invert` with `triggered=True` [verified: Klipper v0.14.0 `klippy/mcu.py` lines
388 and 411, read 2026-12-10]), which is why Klipper's stock config for this board writes `^PC0`, `^PC1`, `^PC2`
[verified: same config]. So:

| Switch | Pin as configured | Pressed or broken | Rest |
| --- | --- | --- | --- |
| X, Y, Z home | `^PC0`, `^PC1`, `^PC2` | triggered | open (not triggered) |
| Cup (probe) | `^PC14` | triggered: Klipper refuses to probe ("triggered prior to movement") | not triggered |
| **Wall end** | **`^PA1`** (was `^!PA1`) | pressed: `MEASURE_WALL` refuses before the cart moves (T-0169) | not pressed |
| Cover loop | `^PA0` (unchanged) | open = a cover off, a joint apart, or a broken wire | closed = all on |
| Trays (Pi) | the Pi's pull-up; the contact that is **closed while the tray is home** (its normally-open contact, since the seated tray presses the lever; ICD-02 section 3) | high = tray out, or a broken wire: the safe reading, the tray is not used | low = seated |

**Until T-0244 (2026-12-10) `machine.cfg` had `^!` on X, Y, Z, cup and wall end** (`endstop_pin: ^!X_STOP`, `pin: ^!CUP_SWITCH`, `pin:
^!WALL_END`), which with normally-closed wiring would have read every switch as pressed at rest, and every broken wire as
"not pressed" (its own comment on the probe said the opposite of what `^!` does). `fw` took the five `!`s out. ICD-02 section 2 states the polarity per
input, and `check_pins.py` fails CI when the two part.

## Consequences

- ICD-02 section 8 is the one wiring table; section 2 now gives each switch input's polarity; the guide and the
  firmware read from it.
- `bom`: Littelfuse 0287004.U (ATO 4 A 32 V) ×3, Del City 78325 holder; **18 AWG red and black, about 3 m each**
  (replaces 18 AWG 1 m each and 22 AWG 2 m) `[derived from assumed: 0.95 m supply (1.05 m since T-0243: still inside 3 m), pump, valve and regulator runs in
  bases 1 and 2]`; WAGO 221-412 **×40** (was 30, T-0400) and 221-413 ×2; pre-crimped XH
  pigtails (2-pin ×6, S-055; 5-pin ×1, not found); six female-socket jumper wires; three 2 m motor cables (no stocked
  listing yet); 24 AWG high-flex (23.9 m in one colour since T-0587, ICD-02 section 8; was "about 20 m in two colours"); wrap labels. A second seller for the joint contacts
  (S-051): **Core Electronics** (AUD 13.95 ex GST, "We can dispatch 2 today, and up to 2 more in 8–12 days") and
  **The Pi Hut** (GBP 7.70) [verified:
  https://core-electronics.com.au/diy-magnetic-connector-straight-6-contact-pins-22mm-pitch.html (read as a stored
  copy, its date not recorded) and https://thepihut.com/collections/new-products-maker/products/diy-magnetic-connector-straight-6-contact-pins-2-2mm-pitch
  (stock partly through a page summary), read 2026-12-10]; DigiKey showed 0 in stock, 1 expected 2027-03-01 (page
  summary, same day). Nothing is ordered (ADR-0023).
- `cad`: a seat for the fuse holder in the tower base, a flat clip for the regulator (17.5 × 54.5 mm footprint laid
  on its side is 90 × 54.5, 17.5 tall; *2026-12-30, T-0552: 58.4 over its rail feet*) in base 1, a place for the lever connectors at the track loop's fixed end and
  clamp points either side of any join on the cart or lift carriage, the 16 mm knockout. The sensor must sit within
  150 mm of the Pi's header (its cable length).
- `fw`: five pins lost their `!` (decision 11, T-0244); `lights` stays on/off (decision 10).
- `qa`: B-002 stage 1 adds: look at the board's connectors and confirm XH 2.54 before cutting anything; a pull test on
  one folded join; 1,000 presses of a D2F on a board input (decision 9); the meter check of decision 8. The fuse soak
  (all motors moving and the pump on, no blow in 10 min `[assumed]`) goes to the first build (T-0161).
- `mech`: whether the D2HW-C211M fits the D2F seats at 0.75 N (RK-31's way back to fewer joints).
- `docs`: the wiring chapter says "two plugs, no mains; every power wire 18 AWG; solder only parts' own lugs and
  leads, at the bench (about 64 joints)"; the meter check before the board.
- RK-20 (two supplies in either order) is unchanged by this ADR.

## Changes

- 2026-12-06, T-0087: first version.
- 2026-12-10, T-0194: the fuse named (Littelfuse 0287004) with its real curve, and what it does and does not protect
  (decision 1); 18 AWG for every power run, 22 AWG dropped, the thin bought leads listed (2); joins allowed on a moving
  body when clamped, never in a chain; 23 to 33 lever connectors counted; motor cables' flex `[assumed]` with a
  fallback; USB 0.8 m (3); regulator's terminals, protections, size and two sellers read (4); the D2HW pre-wired
  switch named and the soldered joints counted, about 64 (6); untagged figures tagged (7); new decisions 8 to 11:
  polarity check, small currents, FAN1 on/off, switch polarity `^PIN`.
- 2026-12-13, T-0243: what review of T-0194 left: the fuse named by its orderable part number 0287004.U; the fuse and
  holder's cost tagged from the register ($1.56); the Core Electronics link without its `.plain.md` suffix; every
  stored copy whose date was not kept now says so. The run to the board is 1.05 m (ICD-02 section 7). No decision
  changes.
- 2026-12-22, T-0283: decision 6 quotes the elec report's re-approval line as T-0243 rewrote it. No decision changes.
- 2026-12-23, T-0362: decision 6's table follows ICD-02 section 6 (lid reeds' leads 60 mm and taped, back reeds' 40 mm and sleeved)
  and counts the plug at each post's foot: about 76 joints, was 64. The rule stands: nothing is soldered inside the machine.
- 2026-12-25, T-0240: decision 3 counts 29 to 39 lever connectors (was 23 to 33: six join the tray pairs in the lift tower, T-0400) and gives the
  USB jumper its printed name; decision 6 says every used lug is taped; decision 11's `^!` is past; the lights' branch is 0.06 A; the signal wire is one
  colour. No decision changes.
- 2026-12-31, T-0581: decision 3: the 28 AWG cover wire goes into a lever connector folded in three (0.27 mm²), not in half (0.18, under the 0.2 mm² for
  solid and stranded wire); the maker's ranges are quoted from his own sheet. The 26 AWG pigtails stay folded in half.
- 2026-12-31, T-0591: decision 3: the Pi's jumper wires (S-065) have the same seven strands and go in folded in three as well (were in half).

## Alternatives not taken

| Alternative | Why not |
| --- | --- |
| No fuse; rely on the adapter's hiccup | Leaves a substitute, bigger supply unlimited; the holder and one fuse cost $1.56 ($1.294 + $0.265; $3.94 with the ten-pack the fuses are sold in) [verified: register S-061 and S-062, Del City, read 2026-12-10]. (T-0087's reason, that the fuse opens first between 4 and 5.6 A, did not survive the curve: decision 1) |
| A 3 A fuse, so 135 % (4.05 A) falls below the adapter's lowest hiccup | Normal draw 1.9 A rests on assumed pump and valve loads; 3 A leaves little room for the pump's start. Revisit after B-002 step 3 measures them |
| Keep 22 AWG for the branches | No read figure says 22 AWG carries 5.6 A; 18 AWG has one (Mean Well's table) and is one fewer reel |
| Diode against reversed polarity | A part, a join and 0.9 W of heat for a mistake a meter check catches (decision 8) |
| Fuse at the board's input | Leaves the 1.05 m run unprotected and puts the fuse where the builder must reach past the board |
| Crimped connectors throughout | Needs a crimp tool and skill the builder does not have (R11) |
| Keep the Adafruit sensor and solder its header | Four joints on 2.54 mm pins next to a sensor die: the hardest joints in the build; $9.95 avoids them |
| A Pi GPIO screw-terminal HAT for the tray switches | Covers the screen's power pins and the sensor's; adds a part |
