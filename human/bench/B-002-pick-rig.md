# B-002: Pick rig — does one suction cup lift exactly one card?

Requested by: T-0010, extended by T-0054, brought into line with O-001 and the thresholds by T-0090; stage 2's parts brought to the register by R-20261205-0802-synth; steps 11b, 33, 34, the leak-down and the travel check added by T-0113; M3 fasteners added by T-0136; the pump hold, the board checks, the trip setting, steps 29b and 35 to 39 and the bench's sensor (S-049) added by T-0161; step 40 (rail readings) added by T-0146; the switch sort (41), the ride test (42), the cover loop (43, 44), the meter check at the jack, the low-current press count and the homing speed ceiling added by T-0234; register rows named, the reuse of the cover parts and the place of the press count settled by T-0277; the cover loop's marks for a 15 mm lift at each cover's own place, the 12 mm/s ceiling, step 41's 6.0 floor, step 45 (the cart plate) and the head's supports by T-0288; step 45 brought to the bridge's settled grip (nothing is drilled) and step 39 (c), the lift's push at a stall, by T-0344; steps 46 to 48 (the reach belt's weight, note and clamp), the head's own screws and the look at the clamp's ribs in the slicer by T-0411; the lift's limit at 5.8 kg, the bought lift parts read before the root block is printed (49), the machine's own sensor file and the tray switches (50), the bare tray floor (51), the restart's time (52), the floor over the track motor (53), the mast loop (54) and a stop with a card held (55) by T-0239; the touch at a pile's edge (11c), added by T-0488, taken out by T-0522; the pile off its middle (58) by T-0525; the head weighed with and without its air tube (18) and the tube's clip by T-0589; the handle and the check of the plunger's stop (setup H) by T-0568; the sloped clip, the soft link on a barb (18 c) and the weighing before the picks by T-0606; the picks past the machine's own lip (8b) by T-0578; the rig's configuration and the cycle script by T-0596; the shuttle and the tray's bay by T-0619 · Status: requested

Stages: stage 1 (hand rig) waits on bought parts (O-003, the one order) and on printed parts: the pick head and its
posts are drawn (T-0060), the test pocket (T-0528), its lip inserts (T-0579) and the handle (T-0568) too. Stage 2 (lift rig) waits on bought parts
(O-003) and on printed parts, all drawn: the lift rig (T-0580) and its shuttle (T-0619). Tyler places one order for everything, at the order point
(ADR-0023); the lines this page needs are its bench subset, marked ⚑ in `human/orders/order-03-one-order.md`.

Pass marks come from `lanes/qa/thresholds.md` (the `TH-` numbers); all are `[assumed]` until this test reports.
Prices, sellers and substitutes for every `S-` part are in `release/bom/bom.csv`, read on 2026-12-04. Design
background: `docs/decisions/ADR-0002-pick-head.md`. You do not need either file to run stage 1.

## Why

Can one suction cup lift **exactly one** unsleeved card off a stack, every time, and put it down again? The whole
storage concept (ADR-0001) depends on the answer. If the answer is no, we switch to a roller feeder per pocket.

- **Stage 1, hand rig**: the head on a hand-held handle, no motors, no control board, no firmware. 100 picks per
  variant. Answers "does the cup and post geometry separate cards at all" in an afternoon.
- **Stage 2, lift rig**: the head on the real lift axis over one pocket. 500 automated cycles and the
  measurements a hand cannot make: touch height, times, the lift holding, homing, the tray.

## Stage 1: what you need

IDs: `S-` is a bought part with a row in `release/bom/bom.csv`; `P-` is a printed part.

Delivered by O-003 (its bench subset, ⚑):

| Item | ID | Qty | Notes |
| --- | --- | --- | --- |
| Bellows suction cup, Schmalz 10.01.06.00086, silicone, M5 thread | S-005 | 2 | One spare. Lip about 10.4 mm across `[assumed: finding T-0022]` |
| 24 V vacuum pump, Kamoer KVP04-1.1-24 | S-007 | 1 | Port sizes and plug are not published: step 1 records them. **It should have five wires**: step 1 and D say what each is. **Not the 12 V version**: step 1 reads the label |
| 24 V 3-way valve, Clippard EV-3-24 | S-089 | 1 | Ports `IN` and `OUT`, #10-32; the vent is the small hole in its top |
| Push-in fitting, #10-32 thread to 4 mm (5/32 in) tube, SMC KQ2H03-32A | S-090 | 2 | Into the valve's two ports, snug by hand and a little more: its maker allows 9 in-lb (1 N·m) at most |
| Vacuum sensor with plugs, SparkFun Qwiic MicroPressure SEN-16476 (MPRLS), I2C address 0x18 | S-049 | 1 | **The machine's own sensor** (ADR-0019), so the bench tests the part that is built in. Its port takes tube of 2.5 mm inside diameter, as S-011 is `[verified in ADR-0019]`. No soldering |
| Qwiic to female-socket cable, 4-pin, 150 mm | S-050 | 1 | The sensor to the Pi's pins, no breadboard. S-049 and S-050 are machine lines of O-003, both in the bench subset (⚑) since T-0231. The Adafruit board S-010, if it was ordered, does the same job wired by the same pad names, after soldering its header |
| Polyurethane tube, 4 mm outside, 2.5 mm inside | S-011 | 1 reel | 2.1 m is used |
| Push-in fitting, M5 thread to 4 mm tube (SMC KQ2H04-M5A) | S-012 | 2 | Screws into the cup. Holding vacuum is `[assumed]`; step 4 shows it |
| Soft silicone tube, 3 mm inside, 1 m | S-013 | 2 | Sleeves, to join a tube to a port it does not fit; 45.5 mm of it for step 18 (c) |
| Barb fitting, M5 thread, for soft tube, SMC M-5AU-4, pack of 10 | S-092 | 1 | Step 18 (c), if it comes to that: it takes the place of S-012 in the plunger, and the silicone tube goes over it |
| Push-in tee for 4 mm tube (SMC KQ2T04-00A) | S-014 | 1 | The splitter, if the pump and valve ports take the 4 mm tube |
| Barbed tee assortment (Motormite 47328) | S-031 | 1 | The splitter, if the ports need soft tube instead |
| Contact switch, Omron D2F-01FL-D, solder lugs | S-015 | 2 (and 3 for step 50) | One for the head now; one for the lift's home switch in stage 2. Step 41 first sorts the whole pack of ten by where each one trips, and the stage 2 home switch is the one it picks |
| Plunger spring, Lee Spring CI 010D 13 S316 (3.05 mm across, 38.1 mm long, 0.07 N/mm) | S-016 | 2 | One spare |
| 24 V desktop power adapter, Mean Well GST90A24-P1M | S-018 | 1 | Needs a mains cord: a desktop-PC cord, or S-032 if it was ordered |
| Power jack to screw terminals, 2.5 × 5.5 mm | S-033 | 2 | Takes the adapter's plug and gives two screw terminals. One spare |
| Control board, SKR Mini E3 V3.0 | S-017 | 1 | **Not powered in stage 1.** Out of its bag only for step 36's calipers and meter |
| Digital calipers, 0.01 mm | S-034 | 1 | Optional line; any calipers reading 0.01 or 0.02 mm. Steps 18 (travel), 36, 41, 49 and the trip setting in G |
| Reach belt, GT2, 6 mm wide, 5 m | S-070 | 1 | Steps 46 to 48. **Weigh it before cutting it.** The machine uses 0.47 m of it, the bench 0.64 m |
| Cable ties, 4 in | S-076 | 4 | Steps 47 and 48: two at the foot of each test piece |
| M3 × 10 socket screws; M3 thin nuts | F-003; F-005 | 2; 2 | The head's own: cage to mount plate, from below into the plate's two larger six-sided pockets |
| M2 × 10 socket screws; M2 nuts | F-008; F-009 | 7; 7 | The head's own, 3 of each: two hold the switch, one is the third screw of cage to plate, into the small pocket at the left. The other 4 of each hold the plate to the handle (setup H) and go back into the bag afterwards |
| The cover loop's 28 AWG wire | S-077 | 0.3 m of the spool | Step 36's pull test; stage 2 uses 2 m more |
| Lever connectors, WAGO 221-412 | S-058 | 1 pack | Step 36's pull test, and step 3's state C if it comes to that; the machine's joins use the same part |
| Lever connector, three wires, WAGO 221-413 | S-060 | 1 | Step 3, states B and C: it joins `PWM` to one of the pump's own two wires. The machine then keeps it |
| Resistor, 10 kΩ, 1/4 W, bag of 20 | S-091 | 1 | Step 3, **state C only**. Brown, black, orange, gold; check one with the multimeter: 9.5 to 10.5 kΩ |
| Thread-forming screws M3 × 8; thread-cutting screws M2.5 × 6 | F-006; F-012 | 4; 2 | Step 36 (g): tried in the board's and the sensor's holes, not driven into anything. Machine lines, not in the bench subset: skip (g) if only the subset was ordered |
| Reach idler bearing, F623 | S-053 | 1 | Step 36 (i): its flange, by the calipers. As above |

Already yours:

| Item | Notes |
| --- | --- |
| Raspberry Pi 4 with its card, card reader and supply (your CanaKit kit; S-001 in the register) | Only reads the pressure sensor in stage 1. Set it up as in "Set up the Pi" below |
| Breadboard, jumper wires and the GPIO extension board with its ribbon cable (your Freenove kit) | The kit's own tutorial lists all three `[verified: https://docs.freenove.com/projects/fnk0025/en/latest/fnk0025/codes/java-lang/Stepper_Motor.html, 2026-12-04]`. Whether its jumper wires include socket ends is not stated there; the extension board makes it not matter |
| Multimeter with a current range and a continuity beep | |
| Soldering iron and solder | For the switch's lugs and perhaps the sensor's header `[assumed owned]`. If you have none, say so in Results: nothing else in stage 1 needs it |
| Kitchen scale reading to 1 g, ruler, phone camera, a desk lamp | |
| A thermometer that reads a surface: a multimeter's thermocouple if yours has one, or a kitchen probe thermometer | Steps 35 and 53. Not bought: the order page lists it under what you already own (T-0231) `[assumed owned]`. Note the room's temperature with the same thermometer |
| A 1 litre bottle of water and a loop of string | Step 36's pull test (1 kg is about 10 N) |
| Three 1 litre bottles of water, a carrier bag, string, a pencil, a tape measure, a fine marker | Steps 46 to 48: the bag with water in it is the weight. The kitchen scale weighs it; if yours stops short of 3 kg, weigh the bottles one by one and add up |
| A length of wood about 45 × 45 mm or thicker and at least 300 mm long, two small clamps, two wood screws about 3 × 20 mm with a head no wider than 6 mm | Steps 47 and 48: it holds the test plate over the edge of a table `[assumed owned]` |
| A tuner app on the phone, one that shows the note in Hz | Step 47 |
| An M5 × 0.8 tap with a tap wrench | The head's two M5 ports are printed undersize (4.2 mm) and cut with the tap before the cup and fitting go in (finding T-0060). The tap is register row **S-075** (Drill America T/AT5X.8, a tool, `bench only`); the wrench is not bought: the assembly guide's tools already include a tap wrench for its M2 tap `[assumed: one small wrench takes M2 to M5]` |
| 120 unsleeved bulk cards you do not care about: at least 20 visibly curled, 20 new from a pack, 20 well played | Non-foil; note it if any are foil |

Printed (PLA, on the A1). The head and posts are drawn (T-0060: `cad/parts/pick_head.py`, `pick_head_plunger.py`,
`pick_head_mount.py`, `peel_post_2.py`, `peel_post_2_5.py`, `peel_post_3.py`), the pocket (T-0528: `rig_pocket.py`, two on plate B7), the pocket's lip inserts
(T-0579: `rig_lip_0.py`, `rig_lip_0_5.py`, `rig_lip_1.py`, two of each) and the handle (T-0568: `rig_handle.py`), all on the same plate. The names are
this page's and may change when `cad` issues its print plan. **Supports** (`lanes/qa/supports.md`, whose limits are
`[assumed]`): turn them on in the slicer for `pick_head` (a thin flange between its walls, 9 mm up) and
`pick_head_plunger` (the feet of its two post legs, 3.3 mm up, and two edges under its hub), and clear every scrap from the
plunger's sliding faces before step 1. `pick_head_mount` prints without supports, on its wide face, clamp up, as its file
lies. The three posts need none, and neither do the pockets, the inserts and the handle: the handle stands on its stop face and an insert on its foot, as their files lie.
**Pockets from before T-0579 have no slot in the rear wall** and take no insert: print both again.

**Print `pick_head`, `pick_head_plunger` and `pick_head_mount` from one build, made after T-0600** (merged 2027-01-01). Since then the plate's
clip for the air tube slopes, and every figure of step 18 is for that clip; older ones also lack the belt clamp's ribs (T-0408), and the three pieces' stop for the plunger moved.
**A cage, plate or plunger from before T-0557 (merged 2026-12-30) is no use here, not even one of the three with two newer ones**: an old plunger runs on to 5 mm, and an old cage leaves the fitting no room. Setup H's check finds an old plunger; for the cage go by the run you took the files from.
**Look at the plate's guide, the small tower at its rear right corner.** On its top is an open channel, with two lips that close over a 4 mm tube: the clip. **Hold the plate with the clip up and look at the tower
level from its right side.** The top 6 mm of its front edge, the one over the long low block, must **lean forward**, so that the top stands about 1.7 mm further forward than the edge below, like the bow of a boat. The channel's floor
dips there too, but only by a few tenths of a millimetre, hard to see `[derived from CAD: finding T-0606]`. **A front edge that is straight upright from top to bottom is the older, level clip; no clip at all, or a slot for a cable tie, is older still. Do not
use such a plate**: step 18 and the picks would tell nothing about the machine. Files: the repository on GitHub → **Actions** →
**cad** → the newest green run on `main` → **Artifacts** → `print-files`. Write down which run they came from, and take all three from it.
**Print `pick_head_mount` twice**: one for the head, one to pull on in steps 47 and 48, which never goes into the machine.

**Before you print `pick_head_mount`, look at the belt clamp in the slicer.** It is the pair of thin walls with a slot between them.
Slice, open the preview and move the layer slider to about 6 mm up. On the slot's thicker side there must be **four small ribs, two on each
side of the post** that closes the slot in the middle. They are 0.7 mm wide at the tip, less than two lines of a 0.4 mm nozzle, and a slicer
may leave out what is too narrow for it. All four must be there, about 0.75 mm long, and the slot between post and end
must be open. If a rib is missing or only a stub: under **Process → Quality** set **Wall generator** to **Arachne**, which prints lines of
varying width `[verified: https://wiki.bambulab.com/en/software/bambu-studio/wall-generator, 2026-12-24]`, slice and look again. If
they are still not there, print it anyway for stage 1 (the head does not need the clamp), leave out steps 47 and 48, and send a picture of the
preview with the results: `cad` then draws wider ribs.

| Item | ID | Notes |
| --- | --- | --- |
| Pick head: M5 cup mount on a sprung plunger, switch seat, tube and wire exit | P-003 | "Head geometry" below gives `cad` its numbers. `pick_head_mount` twice, see above |
| Peel-post inserts, 3 variants: post tips 2, 2.5 and 3 mm behind the relaxed cup lip, 34 mm apart (T-0482) | P-004 | Swap without tools. Longest post = shortest set-back: 13, 12.5 and 12 mm long with the peg; mark each pair as it comes off the bed |
| Test pocket for a stack of 100 cards (63.5 × 88.9 mm design card), open top, with the machine's 30° lead-in round the mouth | P-005 | `rig_pocket`, plate B7: print 2. **Stage 1:** steps 5 to 8b. **Stage 2:** 10 to 17, 21, 22, 27 to 29, 32, 33 and 58, nearly all on the shuttle (P-009). **One of the two must come free of the shuttle**: step 11b tapes it down by itself. Its long sides may stand at most 40 mm from its middle (step 11b) |
| Pocket-mouth lip inserts, 3 variants: none, 0.5 mm and 1.0 mm overhang | P-006 | `rig_lip_0`, `rig_lip_0_5`, `rig_lip_1`, plate B7: print 2 of each, one per pocket. Round dents in the back tell them apart: **no dent, no lip; one dent, 0.5 mm (the machine's own lip); two dents, 1.0 mm**. **In:** from outside into the slot in the pocket's short wall, dents outward, foot down, until both ears lie against the wall; then a strip of tape across the back, short of the corners. Run a fingertip up and down the inside: it must feel flush. **Out:** cards out, tape off, push from inside. **Never use a pocket with its slot empty.** Both pockets get the same insert, and their slots point the same way |
| Hand handle that holds P-003 | P-007 | `rig_handle`, plate B7: print 1. Stage 1 only. Its lower end stands in for the machine's reach carriage: **the plunger stops against it**, after 4.0 mm |
| Ride strip for step 42: two printed bars, each about 100 × 10 × 3 mm, with a 1.0 mm × 45° lead-in along both edges of one end face (finding T-0228) | — | **Not drawn, no P- number yet** (proposed to `cad` by T-0234). Until it is, file the lead-in on two offcuts of any flat print and measure it with the calipers |

Optional lines of O-003 (the comparison cup S-006, pump S-008 and valve S-009; wire S-035) are not needed for stage 1.
The comparison parts are used in step 16.

### Set up the Pi (once; skip if B-001 already did it)

The card in the CanaKit kit comes with NOOBS, which installs an old system. Replace it: on another computer, put the
card in the kit's reader, run **Raspberry Pi Imager** (from raspberrypi.com), choose "Raspberry Pi 4", "Raspberry Pi
OS (64-bit)" and the card, and write it. Put the card in the Pi, connect a screen and keyboard (or use SSH if you set
it in the Imager), power it from the kit's supply and let it finish its first start. Then in a terminal:
`sudo raspi-config nonint do_i2c 0` and restart. Put a copy of this repository on the Pi: check B and step 50 run the machine's own files from its folder.

### Wire and plumb it

Everything here is 24 V or less and safe to touch. Make every connection with the adapter unplugged from the wall.

**A. Sensor to the Pi** (Pi switched off). Plug S-050's Qwiic end into either socket on S-049 and push its four
loose sockets onto the Pi's 40-pin header by pin number, as the machine does (ADR-0019; pin 14 is a ground, used in
the machine because the screen's plug takes pin 6). The sensor runs from 1.8 to 3.6 V `[verified in ADR-0019]`, so
3.3 V only:

| Qwiic wire | Pi pin |
| --- | --- |
| 3.3 V (red) | 1 |
| SDA (blue) | 3 |
| SCL (yellow) | 5 |
| GND (black) | 14 |

The colours are the usual Qwiic ones `[assumed]`: if the cable's own label differs, follow the label. Start the Pi
and run `i2cdetect -y 1`. It should show `18` in the grid. If it does not, re-check the four sockets.

**B. Save this as `vac.py`** on the Pi and run `python3 vac.py` (to keep a copy of what it prints, run
`python3 vac.py | tee run.log`). It prints the pressure five times a second. In open
air it should read between about 95 and 103 kPa (your local air pressure). If it reads something else, the
formula in the script is wrong for this sensor `[assumed: written from the sensor's 10 % to 90 % transfer
function, not checked on hardware]`: write down what it reads and carry on, because every pass mark below is a
difference between two readings.

The machine reads this sensor with its own file, `software/service/pi_inputs.py`, by the same method as `vac.py`; it uses no Adafruit driver
`[verified in repo: T-0395]`. Check that file too: step 50's `inputs.py`, with no tray switch connected yet. Pump off and cup open, press
Enter: it should print within about 0.5 kPa of 0 `[assumed]`, "no card", and all three trays "out". Write down what it printed, or the error.

```python
import fcntl, os, time
fd = os.open("/dev/i2c-1", os.O_RDWR)
fcntl.ioctl(fd, 0x0703, 0x18)                      # talk to address 0x18
while True:
    os.write(fd, bytes([0xAA, 0, 0])); time.sleep(0.01)
    d = os.read(fd, 4)
    raw = d[1] << 16 | d[2] << 8 | d[3]
    kpa = (raw - 0x19999A) * 25 / (0xE66666 - 0x19999A) * 6.895
    print(f"{time.time() % 1000:7.2f} s  {kpa:6.1f} kPa", flush=True)
    time.sleep(0.2)
```

**C. Power.** Plug the adapter into one S-033 and, before anything else is connected, measure across its two screw
terminals with the multimeter: about 24 V. Mark which terminal is + `[assumed: the centre pin is +]`. Unplug.

**D. Pump**: only after step 1 has read its label. Everything unplugged. Its motor is brushless, and the wrong way round may kill it.
**Go by the words on your pump's label, never by a colour alone, and never by the colours in the manual of another Kamoer pump** (its sister HDVP1 has green and yellow the other way round).

| On the label | Colour on the photographed pump | Now |
| --- | --- | --- |
| `Vm` | red | to **+** |
| `GND` | black | to **−** |
| `PWM` (speed input) | white | **to nothing, insulated.** Step 3 decides about it |
| `FG` (speed output) | yellow `[assumed: half cut off in the picture]` | to nothing, insulated |
| `NC` ("do not connect") | green | to nothing, insulated |

`[verified: https://www.electronicscomp.com/kamoer-24v-0.17a-1100ml-min-mini-vacuum-pump, 2026-12-30]`. Use jumper wires pushed into the plug if they fit; the holes you do not use then stay
empty. If not, cut the plug off, one wire at a time, and strip 6 mm of `Vm` and `GND` only (the board takes bare wire later anyway `[assumed]`). **Wrap the end of every wire
you do not use in tape by itself**, so that no two can touch. Leave the white one long enough to strip later.
**If your label differs:** other colours, same words: follow the words. Only two wires: red to +, black to −, and step 3 has only its state A. No words for the wires, words that are not in this table,
or a wire whose colour the label does not name: connect nothing, photograph the label and the wires, and stop here.

**E. Valve**: one wire, either of the two, to −. Leave the other free: touching it to + switches the valve. That is your "release" key.

**F. Air.** Pump inlet (the port that sucks) → valve `IN`, valve `OUT` → splitter → 2.1 m of S-011 → S-012 → cup. The sensor goes on the splitter's third
leg: a short length of S-011 pushes straight onto S-049's port. Leave the 2.1 m tube coiled; do not shorten it (the
machine's tube is that long). Use the push-in tee S-014 where the 4 mm tube fits a port, a barbed tee from S-031 and
a sleeve of S-013 where it does not.

**G. Switch**: solder two wires to the switch's COM and NC lugs, fit it on its shelf in the head with its two M2
screws loose, and clip the multimeter across them on the continuity range. "The switch trips" below means the beep
stops. **Set the trip** (finding T-0060): the switch sits in two slots and is worked by a 30° ramp on the plunger,
so 0.58 mm of slot is 1 mm of plunger travel. With the plunger at rest, slide the switch along its slots to the
place where the beep just stops, then back by 0.6 mm in the direction that brings the beep back, and tighten. Check:
push the plunger up slowly with the calipers' depth rod against the cup's end and read how far it has moved when
the beep stops; it should be 0.5 to 1.5 mm, aim 1.0. Write the reading down. If it is outside, move the switch and
check again.

**H. Head**: cut the plunger's two M5 ports with the M5 tap (they are printed at 4.2 mm), blow the chips out of the
2.5 mm passage, fit the spring (S-016) and the cup with its fitting (S-012) in the plunger, and put the head on the handle (P-007). **The handle goes onto the plate first**, because the cage covers its screws:

- Push one F-009 nut into each of the handle's four slots, two on each long side, until it stops under the hole; a strip of tape over the slots keeps them in.
- Hold `pick_head_mount` with its clamp and its guide up and stand the handle on it, between the clamp and the round boss. It fits either way round. Drive four F-008 from below through the plate into
  the nuts, by hand, until no gap shows. Use no longer screw.
- Now the cage with plunger, spring and switch, from below: two F-003 into F-005 nuts, one F-008 into an F-009 nut, in the plate's three six-sided pockets. Tape over the pockets keeps those nuts in.
- **Check the stop**, before the air tube is on: push the plunger up as far as it goes, and measure with the calipers' depth rod against the cup's metal how far it went. **4.0 mm, and then it is hard**: its top has met the
  handle's flat face, as it meets the carriage in the machine. Under 3.7: a gap between plate and handle, a scrap of print on the face, or the plunger rubs. Over 4.3: a piece is from before T-0557, or the
  handle stands off the plate. Put it right first: step 18's second reading means nothing otherwise. Write the figure down. `[derived from CAD: finding T-0568; the 0.3 is assumed]`

**Then the air tube, into its clip.** The tube's bow between fitting and clip pushes on the plunger, so its length matters to half a millimetre. It is set by feel, cup down, as in the machine:

- Cut the tube's end square. Mark it **53 mm** from the end (13.3 mm go into the fitting, 40.0 mm are the bow `[derived from assumed: finding T-0600]`). Push
  the end into the fitting until it stops, and lead the tube in one free bow: out to the right, up and to the rear, to the clip.
- Lay it on top of the clip, the mark at the clip's front end, where the channel slopes down toward the fitting, and hold it there with a fingertip. Pull the plunger down lightly by a peel post (push the 2.5 mm pair in first, as step 5 says) and let go. If it springs up
  again, the bow holds it. Draw the tube back a little at a time until the plunger just begins to spring up, then give 0.5 mm back, and do not leave that out: a shorter bow also bends tighter than the tube's maker allows. Now press the tube straight down into the
  clip until both lips are over it. Put a fresh mark at the clip's front end if the first is not there, and write down how far the first one is off.
- **Behind the clip there is no beam here.** In the machine the tube turns left onto the beam and lies on it. On the rig, let it go on to the left in the same round turn,
  behind the handle and round its left rear edge, bent no tighter than round a 20 mm coin (its maker allows 10 mm of radius), and tape it to the handle's left side about 50 mm after the clip, slack between clip and tape. The rest of the 2.1 m lies coiled on the table, so that no weight pulls at the clip.

This is the first way the air can take at the head. The second, a link of soft tube on a barb, goes on the same print; step 18 (c) fits it if the scale asks for it.

## Stage 1: steps

1. **First read the labels, before anything gets 24 V.** Write down every word on the pump and on the valve. The pump must say **24 V** (KVP04-1.1-**24**), the
   valve **24** (EV-3-**24**). If either says 12 V, or no voltage at all, do not connect it: write that down and stop here.
   Then, before plumbing, measure and write down the outside diameter of each port on the pump, the kind of
   plug on its wires and the wire colours. Also:
   - **The pump's underside**: is it flat, round, or ribbed? Its length and width, and a photo from below with the ruler beside it. The machine stands
     it on four rubber feet; `cad` draws the seat from this.
   - **The pump's wires**: how many (five are expected), and for each its colour and **what the label calls it**; a photo of the label. The label is partly in Chinese: 黑 black, 红 red, 黄 yellow,
     白 white, 绿 green, 蓝 blue. Setup D has what each is for. Never go by another pump's colours. **The valve's wires**: is one marked? Its maker says nothing of a plus.
   - **How long** the pump's and the valve's wires are, from the body to the plug (mm).
2. Wire and plumb as in A to H above.
3. With the multimeter in series, measure the current of the valve alone at 24 V (about 0.03 A), then of the pump alone. **The pump first has to show what its `PWM` wire
   (white) wants**: nobody publishes it, and its maker's other pumps differ. **Unplug the adapter from the wall and wait 10 seconds before you move any wire.** For A to C pull the
   tube off the pump's sucking port. In each state: plug in, does it run, the current with the port open, and how hard does it pull at a fingertip? Ten seconds each. Then the tube goes back on.
   - **A. `PWM` open**, insulated, as setup D left it. Write it down, whether it runs or not.
   - **B. `PWM` joined to the pump's `GND` wire**, at the pump, both going to −. If it stands still so, that harms nothing: a speed signal is at 0 V part of the time anyway `[assumed]`.
   - **Then choose.** Only one of them runs: that one. Both run the same (currents within a tenth): A. Both run, one harder: the harder one.
   - **C. Only if it runs in neither:** join `PWM` to the pump's `Vm` wire **through a 10 kΩ resistor (S-091), never directly**. An input made for 5 V may not survive 24 V. The pump's `Vm`, the wire to + and
     one leg of the resistor go into one S-060; the other leg and `PWM` go into one S-058. Fold a leg back on itself first if the lever does not hold it, and tape the bare legs. If it does not run in C either: stop, write it down; `elec` looks again.

   Insulate the joint and leave the wire so for every later step. The maker's 0.17 A is for the pump working at full speed (ADR-0002 Amendment 1), so it is what the **chosen** state should come near in step 4 with the cup
   blocked; with the port open it may be less `[assumed]`. A pump that is far under it and pulls weakly is running slowly: write it down. If the meter can hold a peak, write down the pump's at
   the start too. Over 0.5 A running, in any state: unplug, and write it down.
4. Pump on. Check which valve state grips (by its drawing: with its wire on +): block the cup with a fingertip and watch `vac.py` with the valve
   wire off and then on +. Write down which state gives the lower reading ("grip") and which lets it rise ("vent").
   Record three readings of each: **pump off** (the air), then gripping with the cup open, with the cup blocked, and (in step 6) with a card on the cup.
   Subtract each from the pump-off reading: the machine calls a card "held" when the line is more than 10 kPa under it (TH-P19). Then the **leak-down**: cup
   blocked and gripping, switch the pump off (unplug its + wire) and read `vac.py` at once, after 10 s and after
   60 s. Write down which tube runs from the splitter to the cup (S-011 polyurethane, or S-013 silicone where a
   sleeve was needed), its length, and whether any length flattened while gripping. No tube in the register states
   a vacuum rating `[verified: lanes/bom/findings/T-0077.md]`, so this is the only check that the tube holds.
   **Now do step 18, then come back to step 5.** It weighs the head and may change the way the air takes, and the picks count only for the head they were done with.
5. Fit the **2.5 mm** posts, the pair the machine is drawn with. The tip does not stand under its peg but 2 mm to one side: turn both so that
   the tips point **away from the cup**, and check with the ruler that they are 34 mm apart, middle to middle (26 means that both are the
   wrong way round). Put the insert **without** a lip (no dent) into both pockets. Stack 100 cards face down in one of them.
6. One pick: valve in "grip"; press the cup on the top card until the switch trips; lift 50 mm; hold 2 s; move over
   the second pocket; lower; valve to "vent"; lift. Count the cards that moved. Do it 100 times, refilling from the
   second pocket when the first runs low.
7. Tally each pick as one of: single, double (two or more came up), no pick, dropped in transit, did not release.
   After the first 100, before you touch the head: **does the clip still hold the tube?** Is the tube down in the channel over the clip's whole length, and how far is the mark from the clip's front end (mm)?
   If it came out or moved more than 0.5 mm, write that down and set it again as in H before you go on: half a millimetre changes the push at the trip by about 30 g with the 4 mm tube `[derived from assumed: finding T-0600]`.
   With step 18's soft link it is only about 6 g; there look also whether the silicone still sits up to the barb's six-sided part and the 4 mm tube 5 mm deep in the silicone, and set it again as in step 18 (c).
8. If there was any double or drop, repeat steps 6 and 7 with the other posts, still without a lip: after **doubles** the 2 mm posts first (they can bend the card
   harder, but let it hang lower), after **drops only** the 3 mm posts first (they pull at it less). Stop at the first pair that gives 100 picks with no double and no drop. If none does, the best pair is the one with the fewest doubles and drops together. Either way, go on to 8b.

   8b. **100 picks past the machine's own lip: always, also when everything passed without one.** Every pocket in the machine that stores cards has a 0.5 mm lip on one short wall, which is meant to scrape a second card off. Steps 5 to 8 tried a wall without it.
   **These 100 decide TH-P9** (T-0578).
   - *Set up.* The best posts of steps 5 to 8. The insert with **one dent** (0.5 mm) in both pockets, flush and taped. Run a fingertip along the lip's edge: cut off any string or blob of plastic.
   - *Which way round.* The line through the two posts runs across the card's short side. The small tower with the tube's clip, at the rear of the head, is on the **lip's** side, as in the machine.
   - *Put the pile under the lip.* Raise the pocket's other end until all the cards slide against the wall with the lip, tap it, and set it down level. Do it before the first pick, after every ten, and after each refill.
     A pile in the middle can pass the lip without touching it, by 0.2 mm or more, and would show nothing. In the machine up to about one card in three lies under the lip `[derived from assumed: finding T-0578]`; here every one should.
   - *Pick* as in step 6, 100 times, lifting **straight up**: do not steer the card round the lip, the machine cannot. Tally as in step 7, and count also the cards that stay lying on the lip of the second pocket.

   **No double and no drop: TH-P9 is met.** Go on to step 9; leave these posts and this insert in.

   **A double or a drop, although it passed without a lip:** first look for the plain causes: the insert is not flush, plastic hangs on the lip's edge, or the lift was not straight. Put that right and do the 100 again. If it fails again, go down this list and stop at the first that
   gives 100 with no double and no drop:
   1. **Other posts, same lip**: after doubles the 2 mm pair first, after drops only the 3 mm pair. Passes → only the posts change, and they are printed already. TH-P9 is met.
   2. **Another lip**, with the posts that did best in 8b. After **doubles**, with or without drops: the insert with two dents (1.0 mm), the pile under the lip as above. After **drops only**: no lip, whose 100 picks you have already if you tried these posts in steps 5 to 8; if not, do them now.
      Passes → the head is good and **the bins' lip changes**: `cad` draws it with the overhang that passed (`LIP_OVERHANG` in `cad/parts/pocket_study.py`; every bin has it). TH-P9 is met with that lip. **Print no bin for the wall until `cad` has done so.** Stage 2 goes on with that insert.
   3. **Nothing passes:** TH-P9 is missed. `mech` changes the head, and stage 1 runs again.

   **It failed without a lip too, and fails here:** the same list. **It failed without a lip and passes here:** the lip does its work, and TH-P9 is met.

9. Photograph the face and back of the 10 most-handled cards under the lamp at a low angle, beside 10 untouched cards.
18. **Head contact force, with the air tube and without.** Do it after step 4, before the picks. One weighing: the kitchen scale under the cup, pump off. Press the head down slowly until the switch trips
    and read the scale at that moment. Then press until the plunger stops hard against the handle's face (4 mm) and read it again **just as it stops**: past that the scale shows your hand, not the spring. Three times each.
    The marks are the same each time: **30 to 80 g at the trip, at most 150 g at full travel**.
    - **(a) With the 4 mm tube in the clip**, set as in H. **Expect a miss:** the calculation says about 115 g at the trip and 259 g at full travel, over both
      marks, with a stiffness of the tube that nobody has measured `[derived from assumed: E 45 MPa, finding T-0600]`.
    - **(b) Without a tube.** Press the fitting's ring, draw the tube out, and lift it out of the clip. Weigh again. Expected: about 76 g and 98 g, inside both marks `[derived: finding T-0600]`.
    - **(c) With the soft link, only if (a) missed and (b) passed.** A piece of silicone tube on a barb takes the place of the bow. Fit it in four steps (finding T-0600):
      1. Turn S-012 out of the plunger's side and keep it. Turn the barb fitting S-092 into the same port by hand until its seal meets the plastic, then a sixth of a turn more. No further: the thread is plastic.
      2. Cut **45.5 mm** of S-013, both ends square. Push one end over the barb, up to the fitting's six-sided part.
      3. Put a new mark on the 4 mm tube **6 mm** from its end, and push that end 5 mm into the silicone, so that 1 mm stays bare before the mark. Do not cut the tube shorter: (a) may need it again.
      4. Lead the silicone in one free bow to the right, up and to the rear, and press the 4 mm tube into the clip with the new mark at the clip's lower, front end.

      Behind the clip the 4 mm tube goes the same way as in H. About 47 mm more of it are now behind the clip, so take the tape off, draw the tube back, and **tape the 4 mm tube, not the silicone,** to the handle's left side again, about 50 mm after the clip, slack
      between clip and tape. Push the cup up and let go, five times: the plunger falls all the way by itself.
      Here the length is set by the cut and the mark, not by feel. Keep both to half a millimetre: 1 mm too long, and the head is just over the mark at the trip; 1 mm too short, and the silicone bends tighter than it should `[derived from assumed: finding T-0606]`.

      Weigh it: about **72 g and 117 g** expected, inside both marks `[derived from assumed: E 2.5 MPa, finding T-0600]`. Then pump on, valve in "grip", a fingertip on the cup: push the plunger up and down through its whole travel and
      watch the silicone's bend. **Does it flatten?** Read `vac.py` beside step 4's reading with the cup blocked. Last, pull lightly at the barb, at the joint of the two tubes and behind the clip: do all three hold?
      The link stays clear of a pocket's walls by about 3.4 mm `[derived from CAD: finding T-0600]`, so the head can pick with it.

    **What it means, and which head you go on with.**
    - **(a) inside the marks:** the head stays as it is, with the 4 mm tube. Put the tube back as in H. (c) is not needed.
    - **(a) outside, (b) inside:** the tube's bow is too stiff; the spring and the switch are right. **Change nothing at the spring.** Go to (c).
    - **(c) inside the marks, not flat, its reading within 2 kPa of step 4's, all joints hold: the link is the head's way.** Leave it on. **Do the picks of steps 5 to 8b with it**, and steps 9 and 35 and stage 2 as well. If you did picks
      with the 4 mm tube before this, do step 8b's 100 again with the posts and the lip that passed. `cad` then makes the link the machine's first way; the printed pieces stay the same.
    - **(c) misses in any of these:** write down which, and send a picture. Turn S-092 out and S-012 in, and put the 4 mm tube back as in H. Go on with step 5: the picks still show whether cup and posts separate cards, but they are done again when `cad` has
      found the air another way.
    - **(b) outside,** whatever (a) says: the spring, the switch's ramp or a plunger that rubs. Check the trip setting (G) and that the plunger falls by itself, and weigh once more. If it stays so, `mech` looks at the head; go on with the 4 mm tube as in the line above.

35. **The pump holds a card for a night** (TH-P15). When a fault stops the machine with a card on the cup, the pump
    keeps running until you come (finding T-0149): this step finds out whether it can. Run it last, after step 18,
    on a day you can leave it overnight. Tape or clamp the handle to the desk's edge so the cup faces **down**
    with one card held under it, about 20 mm over a folded cloth (cup up, the card would stay without vacuum); valve
    in "grip", pump on, `python3 vac.py | tee hold.log` running. Tape the thermometer's tip to the side of the pump's
    case under a square of tape (and to the valve's, if "grip" is the state with the valve wire on +). Read and write
    down at the start, 15 and 30 min, then every 30 min to 4 h: pump case temperature, valve case temperature if it
    is powered, the `vac.py` reading, and the room's temperature. At the start and at 4 h, also the pump's current as
    in step 3. Then leave it running and read once more after at least 10 h from the start: is the card still on the
    cup, is the pump still running, what does `vac.py` read? Stop at once if anything smells hot, a case passes
    60 °C, or the reading climbs toward the open-cup value (the card has gone): write down when.
36. **Parts on the table, with the calipers.** Nothing is powered.
    (a) The control board (S-017), component side up: the diameter of each of its five mounting holes, and the
    centre of each from the board's left and bottom edges. The drawing gives (23.39, 67.03), (85.55, 67.23),
    (5.53, 32.05), (37.34, 29.41), (101.22, 2.56) mm `[verified in ICD-02 section 7]`; the diameter is not on it
    (M3, about 3.1 mm, `[assumed]`).
    (b) The board's plug sockets by eye: are the motor (XM, YM, ZAM, ZBM, EM), thermistor (TH0, THB) and fan sockets
    2.54 mm JST XH, the kind the pigtails S-055 fit? Photograph them with the ruler beside.
    (c) Pull test, with the cover loop's own wire, **S-077** (28 AWG, stage 2's spool; about 0.3 m). Strip 33 mm of one end, fold
    the bare part twice, in three, to 11 mm (ADR-0019 decision 3), push it into one WAGO 221 (S-058) until it stops and
    close the lever. Hang the 1 litre bottle from the wire on the string for 10 s. Did it pull out? Three times, with a
    fresh end each. The Pi's jumper wires have the same seven strands and go in the same way, so this pull stands for both.
    If the wire tears instead of slipping, write that down.
    (d) Only if `cad`'s T-0202 has not already read them from a drawing (look in `cad/bought/mgn7.py` for a
    `[verified]` tag on each): the reach rail's (S-045) counterbore depth at one of its screw holes, by the depth
    rod, and the usable thread depth of one of its carriage's four tapped holes (screw in an M2 screw until it stops
    by hand and measure how far it went in).
    (e) **How thick the control board is**, at an edge clear of parts, three places. 1.6 mm is drawn, `[assumed]`. **Under 1.0 mm its four screws come out
    through the tray and press on the base's floor** (finding T-0412): `cad` then changes the tray.
    (f) **The board's power marks**, adapter unplugged. What is printed at the big screw terminal and at the two fan sockets? Expected: only `POWER` at the terminal,
    no + and no −; `+ FAN0 −` and `+ FAN1 −` at the sockets `[verified: ICD-02 section 8, from the maker's drawing]`. Then the check that tells plus from minus: nothing plugged into
    `X-STOP`, the meter on its beep, one tip in `X-STOP`'s **left** contact. Touch the other to each screw of `POWER`. **The front screw, nearest the board's corner, must beep (minus);
    the rear one must not (plus).** A short chirp that stops is the board charging and counts as silence. Anything else: write it down, and do not wire `POWER` in setup J until `elec` has answered.
    (g) **Do the machine's screws pass?** An F-006 through each of the board's four outer holes, and an F-012 through two opposite corner holes of the sensor
    (S-049): by hand, not forced. Does the head cover a part or a solder joint?
    (h) **The Pi supply's plug and cord**: the USB-C plug's body, width × thickness at its thickest and its length (12 × 6.65 × 30 mm by its maker's drawing), and the cord's diameter (4 mm drawn,
    `[assumed]`). They size the slot in `bin_tower_base` (15 × 9 mm) and its bung `bin_cord_bung`: over 14 × 8, or a cord over 4.5 or under 3.5, and `cad` redraws both before that base is printed `[assumed: half a millimetre a side to pass]`.
    (i) **One idler bearing** (S-053): the flange's diameter and thickness (11.5 × 1.0 mm drawn; its page does not give them).
    (j) **A tee nut in the rail.** Drop one F-001 into a slot of the S-023 bar, slide it, and pull it tight with an M5 × 20 screw (F-020) through the kit's plate and its two plain 6 mm spacers (S-024), which leaves 5 mm of screw in the slot, as in the machine: does it go in from the front, turn, and hold? Try this before the column is built.
    (k) **The power jack** (S-033), **before `bin_tower_base` is printed**: the round socket end's diameter and how long it is round; the body behind it, length × width × height. No page gives them:
    10 to 11 mm for the end is read off the seller's pictures and 38 × 14 × 12 mm for the body is a guess, both `[assumed]` (findings T-0535, T-0552). The hole is 11.4 mm with three ribs that leave 10.0. **An end under 9.9
    or over 11.2, one round for less than 3 mm, or a body over 38 × 14 × 12, and `cad` redraws the hole or the cradle first.**

Added by T-0234 (finding T-0228; ADR-0016 D4):

41. **Sort the switches by where they trip.** The D2F's operating position (OP, the lever tip's height over the line
    through its two mounting holes when it clicks) is 6.8 ± 1.5 mm `[verified: https://www.farnell.com/datasheets/659393.pdf,
    2026-12-10, in finding T-0228]`, and the lift's home switch needs **a measured OP of 6.0 mm or more**: below a true 5.9, the case's
    top comes closer to the ceiling at the trip than the over-travel budget allows `[derived from verified: finding
    T-0228]`, and this measurement is good to about ±0.1 mm (two caliper readings and a click found by hand)
    `[assumed: finding T-0255]`. For each of the ten switches in the S-015 pack, numbered with a marker: (a) measure the case from its
    base to its lever face with the calipers (C). (b) Clip the meter across COM and NC on continuity (it beeps). Put
    the case's base on the calipers' fixed outside jaw and close the moving jaw slowly onto the lever's tip until the
    beep stops; read (L). Three times; write down each. (c) Open the jaws until the moving jaw just touches the tip
    with the lever free; read (F). OP is L − C + 5.0 mm (the lever face is 5.0 mm over the holes' line `[verified:
    same datasheet, in finding T-0228]`), so OP ≥ 6.0 means L − C ≥ 1.0 mm. Fit the switch with the **highest** OP as
    the lift's home switch in stage 2. If none reaches 6.0 mm, fit the highest anyway (the rig's flat stop has room for it), write it down in Results, and stop before
    any bin is printed for the wall: `mech` and `fw` then choose between another switch and a lower band.
    (d) On the switch chosen, **where the lever hinges**, record only: from the case's lever face up to the hinge's middle, and from the case's end in to it.
    1.25 and 1.16 mm are drawn, `[assumed]`. Under **0.64 mm** up, the tray switches' seat no longer works (ADR-0016 Amendment 4; finding T-0297): tell `mech` before `bin_shell_io` is printed.
42. **The home lever rides a seam** (findings T-0228, T-0287). On the machine, the home switch's lever is pressed up against
    the bins' undersides at travel height and drags along them as the cart moves, across the seam between two bins. Usually it stays short of its trip. **Under a
    loaded lid it may be pressed past it, by 0.55 mm at most**, which is all the maker promises the lever takes; the design's margin inside that is 0.003 mm on `[assumed]`
    terms (ICD-01 section 4), and nothing else tests it. The maker gives the lever's figures for a push along its normal
    direction only, so a sideways ride is for the bench. Take the switch step 41 chose. Stand it on the table, lever
    up, between two stacks of cards; lay the ride strip's two bars end to end across the stacks, lead-ins facing each
    other with a 1 mm gap, over the lever. Meter on continuity. Two rides:
    - **(a) Short of the trip.** Adjust the stacks until the bars press the lever to **1.0 mm short of its
      trip**: the stacks' height over the table is L + 1.0 from step 41, measured with the calipers (if F − L is under
      1.0 mm, use F − 0.2 and write that down). The meter beeps. Slide the bars
      by hand along the stacks so the lever crosses the seam, 500 times one way and 500 the other. Then raise one bar
      with one sheet of paper (a step of about 0.1 mm `[assumed]`), and 100 more each way. Count any catch (the bar
      stops or jumps) and any break in the beep (the switch tripped).
    - **(b) Past the trip.** Lower the stacks to **L − 0.5** (0.45 to 0.55 under L, never more: past that the lever may bottom, and this is the switch the lift
      will use). The meter is now **silent**, and must stay silent: a held trip that beeps, even once, has let go. 500 times one way and 500 the other, both bars level, no paper.
      Count catches and beeps.

    Measure F and L again at the end.

Added by T-0411 (ADR-0016 Amendment 3 C9): the belt that moves the head in and out. Two things about it are guesses until these steps: what the belt weighs,
which sets the note it is tuned to, and whether the printed clamp holds it. No motor and no power is needed, only the parts named above.

46. **Weigh and measure the new belt.** Before anything is cut: take the whole belt out of its packing and any tie off it, and weigh it in grams
    (W), three times, lifting it off between. Lay it flat and straight along a tape measure and read its length in metres, to the
    centimetre (L). **w = W ÷ L**, in grams per metre. About 8.4 is expected, so about 42 g for 5 m `[assumed: ADR-0016 C9 item 5]`.
    Now find the note for your belt. The table is for the 174 mm of belt that swing freely in the machine; with it the belt pulls 11 to
    16 N `[derived: thresholds_calc.py section 15]`.

    | w (g/m) | Lowest note (Hz) | **Aim (Hz)** | Highest note (Hz) |
    | --- | --- | --- | --- |
    | 6.5 | 119 | **125** | 136 |
    | 7.0 | 115 | **121** | 132 |
    | 7.5 | 111 | **116** | 127 |
    | 8.0 | 107 | **113** | 123 |
    | 8.4 | 105 | **110** | 120 |
    | 9.0 | 101 | **106** | 116 |
    | 9.5 | 99 | **103** | 113 |
    | 10.0 | 96 | **101** | 110 |
    | 10.5 | 94 | **98** | 107 |

    Between two rows, or outside them: aim = 319 ÷ √w, lowest = 304 ÷ √w, highest = 348 ÷ √w.
47. **Hear the note under a known pull.** This checks step 46 with your own belt.
    - *The holder.* Clamp the wood on the table so that 100 mm of it stands out over the edge, with nothing under it down to the floor. On its
      side, near the end, screw the **spare** `pick_head_mount` with two wood screws through its two larger screw holes, wide face to the wood,
      clamp outward, **the edge with the belt clamp down** and level with the wood's lower edge. Drill small holes for the screws first. Turn
      them only until the plate cannot turn: the print is thin under their heads.
    - *The belt.* Cut two test pieces of 160 teeth (320 mm) from the belt's end, each cut in the middle of a groove. Hold one with its teeth
      toward the ribs and press it into the slot's lower half from the front, down to the slot's floor, its end against the post in the
      middle. Three teeth sit between the ribs. The slot is open to the front: press with the small flat screwdriver, not a blade.
    - *The foot.* Lay the pencil across the belt's lower end, fold the belt up round it, teeth into teeth, and pull two cable ties tight round the
      doubled part, one just above the pencil and one at its upper end. **From the clamp's lower edge to the upper tie the belt must be 174 mm long**,
      ± 2 mm: shift the fold until it is. Snip off what is left over. Tie the bag to the pencil's two ends with the string.
    - *The weight.* Fill the bag until it, the string and the pencil weigh **1.26 kg** together (±0.02). Lower it gently and let it
      come to rest, hanging free of wood and table. That is a pull of 12.4 N, the pull the machine's belt should have.
    - *Listen.* Pluck the belt in the middle of the 174 mm, sideways (along the wood, the way it bends easily), and hold the phone's
      microphone a few centimetres from it. Read the note in Hz, five times; write down the middle one. A tuner sometimes shows twice the note:
      if it reads near 220, halve it.

    **It should be within 5 % of step 46's aim** (±6 Hz at 110). **Either way the note you heard is the better one, and it becomes the machine's:** aim
    for it, and allow from 0.95 to 1.09 times it `[derived: thresholds_calc.py section 15]`. If it is more than 5 % off, first check the 174 mm, the 1.26 kg and
    step 46's two readings, and listen again; if it stays off, write down both: `mech` looks at why, and the heard note still counts.
48. **Hang 3 kg from each end of the clamp.** 3 kg is 29 N: twice what the belt pulls standing still, and what the motor asks for a moment when it stalls
    (30 N) `[derived from assumed: ADR-0016 C9 item 3]`.
    - *Mark.* With step 47's weight still hanging, draw a fine line across the belt exactly at the clamp's lower edge.
    - *Load.* Put a cushion under the bag. Fill it to **3.0 kg** (weighed; 3.0 to 3.1), on a string that will carry it, and lower it slowly: do not
      let it drop. Keep your feet and face away from under and in front of it. Leave it **10 minutes**.
    - *Look*, with the weight still on, by the phone camera's zoom: the line, the belt's upper end at the post, the thin wall.
    - *The other end.* Take the weight and the belt off, turn the plate round so its other end is down, and press the **second** test piece into the
      other half, with a foot like the first one's. On this side the belt first runs 25 mm across the plate; measure and mark from the clamp's edge. Hang 1.26 kg, mark, then 3 kg for 10 minutes, as before. No listening here.
    - *Afterwards* take the belt out and look at all four ribs, the post and both walls under the lamp.

    **Pass, at both ends:** the line still touches the clamp's edge (it moved out less than about 0.3 mm, a fine marker's width); the belt still touches the
    post and lies on the slot's floor; no rib is torn, bent over or white; the thin wall stands straight, with no crack or white line at its foot.

    **If it fails**, do not put a belt in the machine with this clamp. Write down which end and what gave, and photograph it:

    | What you see | What it means | What to do |
    | --- | --- | --- |
    | A rib was missing, stubby or loose before the test | The print, not the design | Print the plate again as "Printed" above says and repeat this step once |
    | The belt jumped or crept, but the ribs are whole | It was not down on the floor, or the thin wall gave way | Press a fresh piece in fully and repeat once. The same again: `mech` stiffens the wall |
    | Ribs torn off or bent over | 0.7 mm of print does not hold a tooth | Do not repeat. `mech` settles more teeth or a clamping piece, `cad` redraws |
    | The thin wall or the post split along a layer | The layers did not bond, or the wall is too thin | Repeat once with a fresh print, 10 °C hotter. The same again: `mech` and `cad` as above |
    | A test piece slipped at the pencil, or the plate moved on the wood | Not the clamp | Tighten it and start the 10 minutes again |

    A fail holds up the reach only: stages 1 and 2 of this page go on, because neither moves the head by the belt.

Added by T-0239: two things to read before anything big is printed or cut.

49. **The lift's bought parts, with the calipers.** They need no power. **Do this before the beam root block (P-028) is printed**: the arm that holds the lift nut is one print with
    it, so a nut that does not fit costs the whole block (ADR-0016 Amendment 3 C8).
    (a) **The nut** (S-021). The flange: diameter and thickness. The barrel: its diameter, and how far it stands out on **each side** of the flange. The four holes: threaded M3? How far apart, across?
    (b) **The motor** (S-026): how high the raised ring round its shaft stands over the face, and how long the shaft is from the face.
    (c) **The coupler** (S-025): its length, and from each end to the middle of the nearest set screw. Are there two set screws at each end?

    **Do not cut the motor's shaft or the lift screw for this rig.** The machine needs both cut (shaft to 15.5 mm, screw to 175 mm), but a cut motor cannot go back to its seller, and
    this rig decides whether the lift is right. On the rig the coupler stands higher: push the shaft 12 to 13 mm into it, stand the lift screw on the shaft's end, and tighten the
    screws. The rig's foot (P-010, `rig_foot`) leaves that room: its shelf holds the motor 8.5 mm lower than the machine's does, so the coupler, the screw's foot and the lift's whole stroke stand where they do in the machine, with 13.2 mm of shaft in the coupler.
50. **The machine's own inputs: the tray switches and the sensor** (finding T-0395). Take three more switches from the S-015 pack, sorted in step 41, and solder two wires to each: lugs **C** and **NO**, so that it
    is closed while its lever is pressed, as when a tray is home. With the Pi off, connect one switch to each tray's pins on the header (ICD-02 section 3): pins **11 and 9** are tray 10's,
    pins **13 and 20** tray 11's, pins **15 and 25** tray 12's. The sensor stays as in A. Start the Pi. In the repository's folder, save this as `trays.py`:

    ```python
    import sys, time
    sys.path.insert(0, "software/service")
    from gpiozero import InputDevice
    import pi_inputs
    pins = {tray: InputDevice(gpio, pull_up=True) for tray, gpio in pi_inputs.TRAY_PINS.items()}
    was = {tray: pin.value for tray, pin in pins.items()}
    print("work a switch; Ctrl+C ends")
    while True:
        for tray, pin in pins.items():
            if pin.value == was[tray]:
                continue
            start = last = time.perf_counter()
            now, changes = pin.value, 1
            while time.perf_counter() - last < 0.05:
                if pin.value != now:
                    now, changes, last = pin.value, changes + 1, time.perf_counter()
            print(f"tray {tray}: {'home' if now else 'out'}, {changes} changes in {(last - start) * 1000:.1f} ms")
            was[tray] = now
    ```

    `python3 trays.py`: press and let go each lever by hand 20 times, as slowly and as briskly as a tray would. Each line is one change, with how often the contact bounced and for how long.
    Then save this as `inputs.py`, which asks the machine's own code:

    ```python
    import sys, time
    sys.path.insert(0, "software/service")
    import pi_inputs
    i = pi_inputs.PiInputs()
    input("pump off, cup open: Enter ")
    i.zero()
    while True:
        trays = " ".join(f"{t}:{'home' if i.tray_seated(t) else 'out '} {i.tray_pulls(t):3d}" for t in (10, 11, 12))
        print(f"{i._sensor.kpa() - i._air:+6.1f} kPa  {'HELD' if i.vacuum_ok() else 'no card'}   {trays}", flush=True)
        time.sleep(0.2)
    ```

    `python3 inputs.py`, pump off and cup open: Enter. For each tray, press the lever, wait a second, let go, **20 times**. The number beside the tray must have gone up by exactly 20: that count is
    how the service knows that a tray was pulled while it was busy. Then pull one of its wires off: the tray must read "out". Last, the pump on in "grip" and a card on the cup: "HELD"; let it go: "no card".

(Step 18 keeps its old number; steps 10 to 17, 19 to 34, 37 to 40, 43 to 45 and 51 to 55 belong to stage 2. Steps 35, 36, 41, 42 and
46 to 50 are stage 1's and are numbered after stage 2's so that nothing else moves.)

## Stage 1: record

| ID | Measurement | Pass mark | Result |
| --- | --- | --- | --- |
| — | **The words on the pump's and the valve's labels: 24 V on both?** Pump port outside diameters (mm); its plug; **how many wires, and each one's colour and name on the label**; the pump's underside (shape, size, photo); a plus on the valve's wires?; length of both pairs of wires (mm) | record only: `cad` draws the pump's seat, `elec` settles the valve's plus and the two leads `W06`, `W07` | |
| — | Pump current, running and at the start; valve current at 24 V (mA) | record only; about 170 (in the chosen state of `PWM`, cup blocked) and 28 expected, the board allows 500 and 210 | |
| — | Step 3: the pump with `PWM` open (A), on its `GND` (B), and, only if neither runs, on its `Vm` through 10 kΩ (C): runs or not, current (mA), pull; which one you chose | record only: `elec` writes the chosen one into ICD-02 section 8, `docs` into the guide | |
| — | Which valve state grips | record only | |
| — | Setup H: how far the plunger goes up before it stops hard on the handle, without the air tube (mm) | 3.7 to 4.3 `[assumed]`; outside it, put right before step 18. If it will not come right: `cad` (T-0568) | |
| — | `vac.py` in open air (kPa) | record only; 95 to 103 expected | |
| TH-P19 | Sensor reading, pump off; then how far under it: cup open / cup blocked / card on cup (kPa, three each) | cup open **at most 5 kPa** under the pump-off reading; blocked and card-on **at least 20 kPa** under it, every reading. A miss: `app` moves the machine's 10 kPa line to midway between the two; under 10 kPa apart, `mech` looks at the head | |
| — | Leak-down (step 4): reading at pump-off, after 10 s, after 60 s (kPa); which tube, how long; any tube flattened | record only | |
| TH-P9 | **Step 8b, the machine's 0.5 mm lip, pile under the lip. This row decides.** Posts used (mm); singles / doubles / no pick / dropped / did not release, out of 100; cards left lying on the lip. One line for each pair of posts tried | **0 doubles and 0 drops** with one pair of posts. Missed with every pair: the row below | |
| TH-P9 | Step 8b, only if the row above was missed: another lip (none or 1.0 mm), posts (mm); the same counts | 0 doubles and 0 drops: met with that lip, and `cad` draws it into the bins before any is printed for the wall. Missed: `mech` | |
| — | Steps 5 to 8, without a lip: the same counts for each pair of posts tried | record only: chooses the posts for step 8b. A pass here alone does not meet TH-P9 | |
| TH-P8 | Card condition after the runs: creases, edge damage, cup or post marks (step 9) | none visible on the 10 most-handled cards beside 10 untouched | |
| TH-P10 | Step 18 (a), **4 mm tube in the clip**: scale reading when the switch trips, and at full plunger travel (g, three each) | 30 to 80 g at the trip; at most 150 g at full travel; every reading. 115 and 259 expected, a miss. With (b) inside: the bow is too stiff, do (c) | |
| TH-P10 | Step 18 (b), **no tube**: the same | the same marks; 76 and 98 expected. A miss: the spring, the ramp or friction, `mech` | |
| TH-P10 | Step 18 (c), **the soft link on the barb S-092**, only after a miss of (a) alone: the same; with the pump on and the cup blocked: does it flatten, `vac.py` (kPa); do the three joints hold a light pull | the same marks; 72 and 117 expected; not flat at any place of the travel, within 2 kPa of step 4's blocked reading, all joints hold `[assumed]`. **All met: the link is the head's way**, the picks are done with it, and `cad` makes it the machine's. Any missed: `cad` | |
| — | Which way the air took during the 100 picks and step 35: 4 mm tube or soft link | record only: the one step 18 chose | |
| — | The tube in the clip (H or step 18 (c), then step 7): where the first mark stood after setting; after the first 100 picks: tube still down in the clip, how far the mark moved (mm); with the link, both its joints | still in over the clip's whole length, moved **0.5 mm or less** `[derived from assumed: finding T-0600]`; joints as fitted. A miss: `cad` draws the clip tighter | |
| — | Switch trip setting (G): plunger travel when the switch trips, by the depth rod (mm) | 0.5 to 1.5 mm, aim 1.0 (finding T-0060) | |
| — | The machine's own sensor file (B): what `inputs.py` printed with the pump off (kPa) | record only: within about 0.5 kPa of 0 expected, or the error | |
| TH-P15 | Step 35: pump case (and valve case, if powered) temperature at 0, 15, 30 min and every 30 min to 4 h; room temperature; `vac.py`; pump current at 0 and 4 h; after ≥ 10 h: card held, pump running, reading | at 4 h case ≤ 50 °C and rising ≤ 2 °C over the last hour; after 10 h card held, pump running, reading within 5 kPa of the 4 h reading | |
| — | Step 36 (a): five hole diameters and centres (mm) | record only: `cad` and `mech` set the standoffs from them (M3 `[assumed]`) | |
| — | Step 36 (b): socket kind, photographed | record only: the pigtails S-055 fit, or what does | |
| — | Step 36 (c): S-077 folded in three in a WAGO 221 under 10 N, three times | holds every time (ADR-0019 decision 3 `[assumed adequate]`), or `elec` changes the join, at the cover loop and at the Pi's jumpers | |
| — | Step 36 (d): rail counterbore depth; carriage thread depth (mm), or "read by T-0202" | record only: `cad` checks the M2 × 5 rail screws against them (finding T-0168) | |
| — | Step 36 (e): the control board's thickness, three places (mm) | **1.0 mm or more** (1.6 drawn `[assumed]`); under it `cad` changes the board tray (finding T-0412) | |
| — | Step 36 (f): what is printed at `POWER`, `FAN0` and `FAN1`; which screw of `POWER` beeps against `X-STOP`'s left contact | the **front** screw beeps, the **rear** one does not (ICD-02 section 8); the printing is record only | |
| — | Step 36 (g): F-006 through the board's four outer holes, F-012 through two of the sensor's; what a head covers | record only: they pass by hand, or `elec` and `bom` choose another screw | |
| — | Step 36 (h): the Pi supply's plug, width × thickness × length, and its cord's diameter (mm) | record only: 12 × 6.65 × 30 by its maker, cord 4 drawn `[assumed]`; over 14 × 8, or a cord outside 3.5 to 4.5, and `cad` redraws the slot and the bung before `bin_tower_base` is printed | |
| — | Step 36 (i): an S-053 flange, diameter and thickness (mm); (j): an F-001 nut in the bar's slot | record only: 11.5 × 1.0 drawn; the nut goes in from the front and holds, or `bom`'s second source is ordered | |
| — | Step 36 (k): the power jack's round end, diameter and length; its body, length × width × height (mm) | record only: 10 to 11 and 38 × 14 × 12 `[assumed]`; an end outside 9.9 to 11.2 or round for under 3, or a larger body, and `cad` redraws `JACK` or `JACK_BODY` before `bin_tower_base` is printed | |
| — | Step 41: for each of the ten switches, C, three readings of L, F (mm); OP = L − C + 5.0; which one is the home switch | the home switch's measured OP ≥ 6.0 mm, so L − C ≥ 1.0 (5.9 mm `[derived from verified: finding T-0228]` plus 0.1 for the measurement `[assumed: finding T-0255]`); the rest record only | |
| — | Step 41 (d): the lever's hinge on the chosen switch, up from the case's lever face and in from its end (mm) | record only: 1.25 and 1.16 drawn `[assumed]`; under 0.64 up, `mech` before `bin_shell_io` is printed | |
| — | Step 42 (a), 1.0 mm short of the trip: catches and breaks in the beep in 500 + 500 passes over the seam, and 100 + 100 over the 0.1 mm step; the stacks' height used | no catch, and it beeps all the way `[assumed]` | |
| — | Step 42 (b), 0.5 mm past the trip: catches and beeps in 500 + 500 passes; the stacks' height; F and L before and after both rides (mm) | no catch, and **silent all the way** (a beep is a held trip that let go); F and L within 0.1 mm of step 41's `[assumed]`. A miss: `mech` and `fw`, before any bin is printed for the wall (ICD-01 section 4) | |
| — | Which `cad` run `pick_head`, `pick_head_plunger` and `pick_head_mount` came from; the clip on the plate's guide and its leaning front edge; the clamp's four ribs in the slicer's preview; wall generator used | one run for all three, made after T-0600; the clip is there and its front edge leans; all four ribs there, before printing | |
| — | Step 46: the belt's weight W (g, three readings), length L (m), w = W ÷ L (g/m); aim, lowest and highest note from the table (Hz) | record only: 8.4 g/m expected `[assumed]`; `docs` puts the note for w in the guide | |
| TH-P18 | Step 47: the note heard at 1.26 kg on 174 mm (Hz, five readings, the middle one) | within **5 %** of step 46's aim. In or out, the heard note is the one the machine is tuned to | |
| TH-P17 | Step 48: 3 kg for 10 min at each end of the clamp: how far the line moved (mm); belt at the post and on the floor; ribs, post and thin wall afterwards | at both ends: moved **less than 0.3 mm** (the line still touches the edge); belt still at the post and on the floor; nothing torn, bent, white or cracked | |
| — | Step 49 (a): the nut's flange, diameter and thickness; barrel's diameter; how far it stands out on each side of the flange; holes (mm) | thread M3, holes 16 mm apart across; the **long side at most 10.2 mm** beyond the flange, its barrel **at most 10.4 mm** across; the flange **at most 4.0 mm** thick; flange and short side together **at most 9.7 mm** `[derived from assumed: ADR-0016 Amendment 3 C8; 10.4 is its 10.6 hole less 0.2 assumed]`. Flange diameter 22 expected, record only. **Outside any of them: do not print P-028.** `mech` settles whether the arm is redrawn round this nut or the nut is changed | |
| — | Step 49 (b): the motor's ring over its face; its shaft's length; (c): the coupler's length, its set screws' distance from the ends (mm) | ring **at most 2.2 mm** (2.0 drawn); ring + coupler **at most 27.2 mm** (25.0 drawn), which with the 0.3 mm card is C8's 27.5 `[derived from assumed]`. Set screws 3.5 from the ends and shaft 24, record only. Over: `mech`, before P-028 is printed | |
| — | Step 50: longest bounce of each switch, of 40 changes (ms); the count after 20 pulls; the wire pulled off; HELD and no card | the count goes up by **exactly 20** on each tray; "out" with the wire off; HELD and no card right. Bounce: **under 20 ms** (the service wants three looks alike, 10 ms apart `[assumed]`); over it `app` raises `STEADY` | |
| — | Anything that did not fit or had to be improvised | record only | |

What stage 1 decides: TH-P9 met in step 8b with the machine's 0.5 mm lip → the head goes on the lift rig with those posts and that lip, and the bins stay as drawn. Met only with another lip → the same, with that lip, and `cad`
changes the lip of every bin before one is printed for the wall. Met only without a lip and step 8b not done → not decided: do step 8b. Not met with anything step 8b asks for
→ `mech` changes the head (cup, vacuum level, post shape) and stage 1 runs again. 0 doubles in 100 only
shows a rate below 3 % `[derived: thresholds.md section 8]`: it is a go-ahead, not a result. TH-P10 missed with the 4 mm tube and met with the soft link → the link decides the head: the
100 picks count only if they were done with it, because a softer push changes how the cup meets the stack; missed with the link as well → `cad` finds the air another way, and the picks are done again with it; missed without a tube too → `mech` changes the head first. TH-P17 met → the reach belt may be
fitted with the clamp as printed; missed → the clamp is redrawn first. Step 49 inside its limits → the beam root block (P-028) may be printed; outside → it waits. Ten minutes does not show what the print does under load for months:
the guide has the builder listen to the belt again the next day.

## Head geometry (numbers for `cad`, set in T-0054, spring re-sourced in T-0022)

All `[assumed]` unless tagged; each is a starting range for the printed head, to be narrowed by stage 1.

| Quantity | Value | Range `cad` may use | Why |
| --- | --- | --- | --- |
| Plunger travel, total | 5 mm | 4 to 6 mm | Room for the head to overrun a stack that is higher than the catalog says |
| Plunger travel before the switch trips | 1 mm | 0.5 to 1.5 mm | Early enough to stop the lift with travel in hand |
| Spring preload with the plunger fully down | 0.3 N | 0.2 to 0.4 N | S-016 pressed 4.3 mm (0.07 N/mm × 4.3); fitted length about 33.8 mm `[derived: finding T-0022]` |
| Push on the stack when the switch trips | about 0.75 N (76 g), without the air tube; about 1.13 N (115 g) with the 4 mm tube, 0.71 N (72 g) with the soft link `[derived from assumed: finding T-0600]`, step 18 | 0.3 to 0.8 N | plunger weight 0.1 N (0.115 N as drawn) + preload 0.3 N + spring over the 1 mm before the trip 0.07 N + the switch's 0.25 N `[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-01]` through the 30° ramp, 0.27 N `[derived from assumed μ 0.3: finding T-0060]`; was 0.72 N with the bare 0.25 N |
| Push at full travel | 1.0 N (102 g) at 5 mm; as drawn, 4 mm: 0.96 N (98 g), 2.54 N (259 g) with the 4 mm tube, and 1.15 N (117 g) with the soft link `[derived from assumed: finding T-0600]` | at most 1.5 N | 0.1 + 0.3 + 0.07 × 5 + 0.25 `[derived]` |
| Spring bore | about 3.5 mm | — | The spring is slender and buckles unless it runs in a bore or on a pin |
| Peel-post tip set-back behind the relaxed cup lip | 2.5 mm (T-0482; 2 before) | 1 to 3 mm (the three P-004 variants are 2, 2.5 and 3) | The cup's 4 mm stroke `[verified: ADR-0002, cup C1]` pulls the card up onto the posts: bow = stroke used − set-back. The same bow turns the card's long edges down, so a short set-back also makes the card hang lower (step 38) |
| Peel-post spacing, tip centre to tip centre, either side of the cup | 34 mm (T-0482; 30 before) | 24 to 40 mm; 34 is the most inside the head's 40 mm | Further apart the card's long edges hang less and the same pull bends the card harder. A 1.5 mm bow across 34 mm is a 96 mm bend radius; 2 mm is 72 mm; 1 mm is 145 mm |
| Peel-post tip | 3 mm radius dome, smooth | 2 to 4 mm | Must not mark the card (ADR-0002 condition 4) |

Three things the drawing must respect:

- **Posts ride on the plunger**, not on the fixed part of the head, so their position against the cup does not change as the plunger moves.
- **The plunger must not push the switch lever end-on.** The lever tolerates little travel past its trip point (0.55 mm is
  all the datasheet guarantees `[verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-01]`), far less than the
  plunger's 5 mm. Work the lever from a ramp on the side of the plunger so that it rides onto a flat after it trips.
- **Wire the switch normally closed**, so that a broken wire reads as "touching" and stops the lift rather than letting it drive on.

## Stage 2: what it needs (not orderable from this page)

Stage 2 needs the bought parts below and the printed rig. Its software is in the repository (T-0596): Klipper's configuration for the rig,
`simulation/klipper/config/rig.cfg` (setup L puts it in), and the script that drives the cycles and writes the log, `lanes/fw/pick_cycles.py` (step 12).

Bought. Every ID below has a row in the register (`release/bom/bom.csv`) with its seller, price, link and the date
it was read; they are lines of O-003 (`human/orders/order-03-one-order.md`; T-0086 first listed them as O-002). The
rig uses the machine's own lift parts (C-142), so nothing here is bought for the bench alone except the fallback screw:

| Item | ID | Notes |
| --- | --- | --- |
| T8 lead screw, 8 mm lead (4-start), 200 mm, no nut | S-020 | The machine's screw (trimmed to 175 mm for the machine, ADR-0016 Amendment 3 C8); the rig uses it untrimmed (step 49) |
| Lift nut: a plain brass flange nut, M3 threads in its flange (Pololu 2688) | S-021 | **Not an anti-backlash nut** (too long to fit, ADR-0016 Amendment 3 C8). Step 49 reads it with the calipers, step 37 its play |
| T8 lead screw, 2 mm lead, 400 mm, with nut | S-022 | The fallback if step 19 or 20 fails. Optional line. What it needs is under "Travel" below |
| 2020 V-slot, 1.5 m bar; the column is the machine's **236 mm** mast, cut from bar 1 | S-023 | Cut by hand (C-127; whether the guides allow a saw is T-0115's). The second bar's offcut gives a taller column with no purchase |
| V-slot gantry kit, 20 mm: plate and wheels (the lift carriage) | S-024 | VXB's kit, in stock on 2026-12-29 (T-0533); its page gives no wheel size and no hole places, so step 45 measures them |
| Flexible coupler, 5 mm to 8 mm | S-025 | |
| Stepper motor, StepperOnline 17HS19-2004S1 | S-026 | One piece, for the rig and then the machine, whose lift is its only motor of this kind. Its shaft is not cut before the rig (step 49) |
| Drop-in tee nuts M5, 25 pack | F-001 | Four: two for the foot, two for the stop |
| M5 × 20 socket screws, 50 pack | F-020 | The machine's own; two are used there. The rig takes four, two in the foot and two in the stop, each on an M5 washer: 14 mm of part and the washer leave 5 mm in the slot |
| M5 washers, 50 pack; M3 washers, 50 pack | F-023; F-022 | 4 and 8: under those four; under the motor's four, the root block's two and the bracket's two |
| M4 × 10 button heads; M4 nuts | F-024; F-025 | 2; 2: the root block's lip to the lift plate |
| M2.5 × 10 countersunk; M2.5 nuts | F-017; F-018 | 2; 2: the reach motor mount on the root block's side, for step 54 |
| M3 × 10 socket screws, 50 pack | F-003 | Twelve: four for the lift nut, two for the bracket (P-008), two for the shuttle's key, and four hold the motor to its printed mount: the motor's holes are "4-M3 DEPTH 4.5MIN" `[verified: https://static.maritex.eu/file/display/5sXxpHH1SP-JwnhJEZ0lhfX-xdYKZRi3/17HS19-2004S1_Full_Datasheet.pdf, 2026-12-05]`, so the mount's flange is 6 mm thick and leaves 4 mm of thread `[assumed: C-220]` |
| M3 × 16 socket screws, 50 pack | F-004 | Four: two hold the root block to the lift plate's own threads, two the deck to the foot |
| M3 thin hex nuts, 100 pack | F-005 | Six: two in the root block's column under the bracket, two in the shuttle's key, two pressed into the back of the foot's front wall for the deck `[assumed: C-220]` |
| Control board; 24 V adapter | S-017, S-018 | |
| USB cable, A to Micro-B | S-059 | The Pi to the board. The board's USB power jumper (printed `SW_USB`, `USB_PWR` in the schematic) stays off (ADR-0005): the board's logic runs from 24 V |
| microSD card | S-028 | The machine's Pi card. Used first, empty and FAT32, to flash the board (setup J), then written with the Pi's system (setup K). The register has no second card for the board alone (finding T-0117) |
| Pigtails, 2-pin JST XH-style | S-055 | The valve to FAN0 and the regulator to FAN1, after setup M; the pump goes to HE0's screw terminal |
| Track motor, StepperOnline 17HS15-1504S1 | S-047 | Step 53 only: it stands still and gets warm |
| Motor cable; small cable chain; switch wire, 24 AWG | S-064; S-083; S-068 | Step 54, the mast loop. The machine's own: 13 links of the chain, one motor cable, three pairs cut to the machine's lengths. Cable ties: S-076, already in stage 1's table |
| Contact switches: a third S-015 piece | S-015 | For setup P (the wall-end input). The pack has ten |
| Home switch: a second S-015 piece | S-015 | **On top of the carriage, lever up**, meeting a fixed printed stop at the top of the column (ADR-0020). Not at the bottom, as this page used to say |
| Comparison cup, pump and valve (optional, step 16) | S-006, S-008, S-009 | The pump and valve need a 5 to 6 V source, not chosen (T-0052) |

Every bought item of stage 2 now has a register row (T-0136 added the M3 fasteners F-003 to F-005). Their counts
are in the table (T-0580); one pack of each covers the rig and the machine, and nearly all of them go on into the machine.

**Travel (checked by T-0113).** The rig's lift has the machine's own stroke, because home stop, coupler, screw foot and pocket
floor stand where the machine's do `[derived from CAD: finding T-0580; was "about 150 mm", assumed]`. The machine's lift uses 144.3 mm
(0 at the home switch to −144.3 at its lowest limit, ICD-03 section 5 `[derived from assumed]`), so
every step fits:

| Steps | Travel the step uses | Fits 144 mm? |
| --- | --- | --- |
| 11, 11b, 12 to 17, 21, 22, 27, 28, 32, 33 | From clear of a pocket's rim down to its empty floor: about 45 mm (the machine's plunge from travel height to an empty floor is 41.3 mm, `machine.cfg` `_CC`) | Yes: on the deck with the shuttle's 4 mm plate under it a pocket stands as high as in the machine's bottom bins |
| 19 | Mid travel, about 70 mm from either end | Yes |
| 20 | A full-speed move down from the top, stopped at mid travel: about 70 mm. At 50 mm/s and 300 mm/s² the lift is at full speed after 4.2 mm `[derived: 50² ÷ (2 × 300)]` | Yes: about 65 mm at full speed before the stop |
| 23 to 25, 31 | None: the bay stands on a table, see "The tray's bay" (step 26 is withdrawn) | The lift is not used |
| 29, 29b, 34 | The home switch at the top; full-stroke moves | Yes: the machine's own 144.3 |
| 37 | Mid travel, ±5 mm | Yes |
| 38 | 30 mm above the shuttle's plate, as step 21 | Yes |
| 51 | The tray's floor, 1.8 mm over a pocket's, then up to travel height | Yes, as a pocket: the bay stands in pocket A's place |
| 54 | The full stroke, slowly, then at speed | Yes: the machine's own |
| 39 | (a) within 30 mm of the bottom, 20 mm moves; (b) the full stroke, as step 34; (c) a few mm, low, then 20 mm up | Yes. (c): **take the deck off** (two screws) and clamp the foot to the table; the scale, board and block stand on the table in its place; pack them until the carriage meets the block 5 to 50 mm above its lowest position |

**If the fallback screw S-022 is fitted** (steps 19 or 20 failed): it is 400 mm against the 236 mm column. Let it
stand about 200 mm proud of the 200 mm one's end (an open rig has room, and the stop leaves it a clear path; the rig has no top bush, as the machine has none), or cut it to about 200 mm and deburr the end so its nut threads on `[assumed]`; cutting is
cheaper to live with, standing proud cheaper to undo. Klipper's `rotation_distance` for the lift becomes 2 (1600
steps/mm at 16 microsteps). The same motor speed then moves the lift a quarter as fast: 50 mm/s on the 8 mm lead is
375 rpm, which on the 2 mm lead is 12.5 mm/s `[derived]`. Repeat steps 19, 20, 29, 34 and 39 (c) with it (a finer screw pushes
harder at the same current: 39 (c)'s limit may well be passed `[derived: push goes as 1 ÷ lead]`), and re-time
filing on the twin (`simulation/twin/times.py` with the new `max_z_velocity`) before TH-T1 is judged.

The short alternative spring this page used to list has no seller and is not used (its retired ID is no longer named, T-0204).

**Printed for the lift rig** (T-0580, `cad/parts/_rig_column.py`): the machine's own prints wherever there is one, so that the lift you try is the one you build.

| Print | ID | Plate | What it does |
| --- | --- | --- | --- |
| `beam_root` | P-028 | R2 | **The machine's root block**, and it goes on into the machine: lift nut, home switch and lift plate sit in it as there. Print it once stage 1's step 49 is inside its limits; supports and a brim as the print plan says |
| `rig_bracket` | P-008 | B9 | Lies on the root block where the machine's beam does and holds the head where the rail's carriage does |
| `rig_foot` | P-010 | B9 | Holds the column and the lift motor; on its right a post for the mast loop's foot. **Supports under the motor's shelf only** |
| `rig_stop` | P-010 | B9 | On the column's end: what the home switch's lever meets, as high as the machine's ceiling |
| `rig_deck` | P-010 | B8 | The table for the shuttle, in front of the foot. The shuttle's key runs in its slot, and the slot's two ends are the stops |
| `rig_shuttle`, `rig_key`, seven spacers `rig_spacer_…` | P-009 | B10 | Two test pockets side by side, slid by hand under the cup; see "The shuttle" below |
| `rig_bay`, `rig_bay_tail`, `rig_tray` | P-009 | B11 | One tray bay of the input/output bin; see "The tray's bay" below |
| `reach_motor_mount`, `mast_loop_foot` | P-029, P-035 | B5 | The machine's own, for step 54 |

**Put it together**, adapter unplugged:

- **(a)** Lift motor up into the foot from below, its leads out through the hole in the back wall; four M3 × 10 on M3 washers from above. Press two M3 nuts into the six-sided pockets in the back of the foot's front wall.
- **(b)** Two M5 tee nuts in the column's front slot. Column down into the socket **until it stands on the bottom**; two M5 × 20 on M5 washers through the two deep holes from the front. Clamp the foot to the table by its floor, at the left end or right of the column.
- **(c)** The lift plate with its wheels, and on it the root block: first read step 45 (a), a wheel's thickness, because the M4 screws end near the wheels. Two M3 × 16 on M3 washers above, two M4 × 10 with nuts behind the plate below. The lift nut on its arm with four M3 × 10. The home switch in its cradle, lever up, low in its slots. All as in the assembly guide's chapter on the lift.
- **(d)** Carriage onto the column from the top. Coupler on the motor's shaft, 13 mm deep; lift screw through the nut until it stands on the shaft's end; tighten the set screws.
- **(e)** Two M5 tee nuts in the column's **back** slot, the stop down onto the column's end until it touches, two M5 × 20 on M5 washers from behind. Nothing may hold it off the column: its height is the home height.
- **(f)** The head: take the handle (P-007) off and put the bracket in its place, with the same four M2 × 10 and nuts. The plate goes on before the cage, as in setup H. Repeat setup H's check of the plunger's stop (3.7 to 4.3 mm).
- **(g)** Two M3 nuts into the slots in the root block's left column. Bracket onto that column, its narrow part between the two cheeks, **pushed back until it stands against the column**; two M3 × 10 on M3 washers from above.
- **(h)** The air tube from the head's clip turns to the **right** and runs to the post behind the right column, where a cable tie holds it. It must not pull on the head.
- **(i)** The deck last, its back against the foot: two M3 × 16 from the front.

**Where this rig is not the machine** `[derived from CAD: finding T-0580]`, and what that means for the readings:

- No beam, rail, carriage or belt: a stiff bar stands for them. Steps 11, 27, 29 and 37 read the lift, the screw and the head **without the play and the spring of the reach**; the machine will read somewhat worse.
- The cup stands over the rear row of pockets, 69 mm in front of the lift plate. At the front row it is 97 mm further out, and a push on the cup tips the lift more there.
- The lift screw is 25 mm longer and ends in free air, as in the machine. Steps 20, 34 and 39 (b) may find a whip or a noise here that the cut screw would not have, not the other way round.
- The foot stands on a table and is clamped. The machine's stands on a cart with wheels.

**The shuttle (P-009, T-0619, plate B10).** A plate that carries the two test pockets along the deck, by hand, from one stop to the other. Pocket **A**, the "first", stands on the left; **B**, the "second", on the right.
The plate at its **right** stop has A under the cup, at its **left** stop B `[derived from CAD: finding T-0619]`.

- **(j)** An M3 nut into each six-sided pocket in the key's underside. The key under the plate, its nuts downward, two M3 × 10 from above. Their heads sit half sunk in the plate.
- **(k)** Set the shuttle on the deck with its key in the slot. It must slide from stop to stop without sticking; if it sticks, file the slot's sides, **not its ends**: slot and key set how far it travels.
- **(l)** Pocket A in the left place, B in the right, both with the insert's side to the back. The **three thick spacers (3.5 mm, no notch in the top)**: one in front of A, one in front of B, one to the right of B, each with its small tongue down in the notch of the fence.
  Each pocket must now stand without play you can feel, and still lift straight out.
- **To slide it:** take the grip in front, push it **away from you, toward the lift,** while you slide, until it stops. Always push the same way: the key has 0.25 mm of air on each side, which is about 0.2 mm at the cup `[derived from assumed clearance]`. Only with the head up.
- **To move B** (steps 22 and 58): lift B out and put these in. The notches in a spacer's top say which it is: one 1.0 mm, two 1.5, three 2.0, four 2.5. Check its thickness with the calipers.

  | B moves by | To the right, away from A: left of B / right of B | To the front: behind B / in front of B |
  | --- | --- | --- |
  | 1.0 mm | 1.0 / 2.5 | 1.0 / 2.5 |
  | 1.5 mm | 1.5 / 2.0 | 1.5 / 2.0 |
  | 2.0 mm | 2.0 / 1.5 | 2.0 / 1.5 |
  | 2.5 mm | 2.5 / 1.0 | 2.5 / 1.0 |

  The other direction keeps its 3.5 mm spacer. No spacer, in the steps' words, means both directions have it.
- **The flat plate** of steps 21, 38 and 58 is the shuttle's own floor: lift the pocket out of its place, with its front spacer, and tape the paper down there. The lift comes down far enough `[derived from CAD: finding T-0619]`.

**The tray's bay (plate B11, T-0619).** One bay of the machine's input/output bin, cut out of its drawing in two pieces: `rig_bay`, with the tray's opening, magnet seat, switch window and the wires' way out at its left end, and `rig_bay_tail`, the two
tunnels behind it in which the tray's long runners slide. **Supports for `rig_bay` under the top of its opening, as the print plan says.**

- **Steps 23 to 25 and 31: on the table, not on the lift.** No motor takes part in them, and behind a tray that is home its runners reach 59 mm further back, where this rig has its column. Stand `rig_bay` on the flat table, its open front at the table's edge so that the tray can come right out;
  `rig_bay_tail` close behind it, tunnels in line. Put the **whole** tray (`bin_tray`) in through both. Then tape `rig_bay` down along the foot of both sides, and lay a full filament spool on `rig_bay_tail`: only its weight keeps the runners down when the tray is out.
  Both pieces stand on the same table, so bay and tunnels are as high to each other as in the machine.
- **Steps 32 and 51: on the shuttle.** Lift pocket A out, and its front spacer. `rig_bay` goes in its place, opening to the front, pushed back: its floor is then as high as in the machine, and the fences hold it. In it goes the **short** tray, `rig_tray`: the same tray, its runners
  ended at the bay's back, so it passes the column. It comes free when you pull it right out: hold it by its lip and below. The tray's opening is in front, left of the shuttle's grip.

For steps 23 to 25, 31, 32 and 51: one printed tray in its
bay with runners, lip, magnet pair (two 6 × 3 mm N48 disc magnets, from the S-041 pack) and seated switch (an S-015)
in its window, pressed by the tray's nose, an **M2 × 8** cup-point grub screw (ISO 4029; register row
**F-010**, a pack of 100 of which the machine uses 3) (`cad/parts/bin_tray.py`, `bin_shell_io.py`). A 0.15 mm
feeler blade for step 31
(not bought; on the assembly guide's tool list), and 300 mm of 1.75 mm filament. Print plates B11 (the bay and the short tray, above) and B4, whose
`bin_tray` is one of the machine's: the three trays are one print, so this one stands for the feed, retrieved and reject trays. The short tray takes a 6 × 3 mm magnet of its own, the same way round; it needs no grub screw.

For step 53: **SJ-02 of B-005** (`shelf_upper`), if that test is done with: its floor is a bin's own printed floor. Without it, any flat PLA print 3 mm thick and at least 80 × 80 mm.
Cardboard and tape for a box, two books or blocks, and stage 1's thermometer (no register row: already yours).

For step 54 (the mast loop): the mast loop's foot, **P-035** (`mast_loop_foot`), and the reach motor mount, **P-029** (`reach_motor_mount`), whose tongue holds the chain's other end. Both from one
`print-files` of the newest green **cad** run, made after T-0445 (merged 2026-12-25). They go on where they go in the machine: P-029 on the root block's right side with two M2.5 × 10, P-035 on the foot's post with two M2 × 10 and nuts (F-008, F-009).

For steps 43 and 44 (the cover loop, ICD-02 section 6): the machine's **eight cover reeds**, Littelfuse
59010-1-T-02-F (chosen by T-0178; register row **S-042**, ten on the order, eight in the MVP), each with its 300 mm leads; **eight
magnets from the S-041 pack**, the covers' own sensing magnets, used loose; the **four S-051 contact pairs** (the
machine's own, N + 1 for three columns, none spare: step 44 says how they are joined so they still go in); about
2 m of thin hook-up wire for the bench: the loop's own 28 AWG wire **S-077** (a 27 m spool `[verified: register
S-077, 2026-12-11]`; the machine uses about 11.0 m, bridges included `[derived from assumed route: ICD-02 section 6]`) or any you own (its resistance at the
machine's lengths is computed, not measured here); solder and insulating tape for step 44's bench joints (the machine's heat-shrink S-080 is not
used here: those joints are cut off); the 120 bulk cards as spacers.

Also: the Pi running Klipper with the sensor on its I2C pins as in stage 1; calipers reading 0.01 mm (S-034 or your
own); about 1.5 kg of anything that can be strapped to the carriage; for step 39 (c) the stage 1 kitchen scale, if it reads to 5 kg or more,
a stiff straight board about 300 mm long (18 mm wood will do), two pencils and some wood blocks (**no register row**, `[assumed owned]`); ten sheets of ordinary printer paper (a 1.0 mm
feeler, about 0.1 mm each `[assumed: 80 g/m² paper]`; measure the stack with the calipers); a lump of modelling clay
or Blu-Tack (step 29b; **no register row**, `[assumed owned]`).

**On the rig, `HOME` is the lift's part of the machine's `HOME`**: up onto the home switch, then 1 mm down, with the machine's own values. `G28 Z` does the same. `rig.cfg` is the
machine's `machine.cfg` with a few things changed for a rig without track and reach. **Never send `GOTO_POCKET`, `PARK` or `MEASURE_WALL` here**; the rig's own `RIG_POCKET` brings the head to travel height over the pocket.

### Set up the board (stage 2, once)

Stage 1 never powers the board; these checks need it powered and running Klipper, so they are here and not in stage
1 (where T-0099 and T-0159 placed some of them). Make every connection with the adapter unplugged from the wall.

**J. Flash the board** (finding T-0117). Erase S-028 to FAT32 (Raspberry Pi Imager's "Erase" choice does it). Copy
`firmware.bin` from <https://github.com/TylerGauntlett/magic-slot/releases/tag/firmware-20261227> onto it, named exactly
`firmware.bin`. Check it first: `sha256sum firmware.bin` must print `FIRMWARE_SHA256` from
`release/firmware/versions.env`. Put the card in the board's slot. **First the meter check at the jack** (ADR-0019
decision 8: the board's power input is taken as unprotected against a reversed supply `[assumed]`): wire S-033's
two screw terminals to the red and black wires that will go to the board, and leave their board ends free. Plug in
the adapter, touch the meter (DC volts) to the two free ends, red probe on the red wire: it must read **+24 V**, not
−24 V. Unplug. Only then put the two ends into the board's power input, red to +. Plug in, wait 30 s, unplug, take
the card out. The bootloader renames the file it flashed
(`FIRMWARE.CUR`) `[assumed: not stated in Klipper's notes for this board]`: write down what the card holds now.

**K. The Pi's system.** Write the Raspberry Pi OS Lite image named in `versions.env` onto S-028 with Raspberry Pi
Imager, setting a user name, Wi-Fi and SSH in its settings (`release/firmware/README.md` step 1). Boot the Pi from it
and put a copy of this repository on it. The sensor stays on pins 1, 3, 5 and 14 as in stage 1; `vac.py` and the
machine's sensor file (B) run here too, after `sudo raspi-config nonint do_i2c 0`.

**L. Install, with the flashed board plugged in** (finding T-0158). Board to Pi by S-059; 24 V on. Run
`release/firmware/install.sh` as the user you set in K. It must print a line beginning
`board: /dev/serial/by-id/usb-Klipper_stm32g0b1xx_`; if it prints a warning that no board was found instead, check
the cable and the 24 V and run it again. Then the versions: `curl -s http://127.0.0.1:7125/printer/info` must show
`"software_version": "v0.14.0-0-gc9559fa"` (the Pi's half) and `curl -s
'http://127.0.0.1:7125/printer/objects/query?mcu'` must show `"mcu_version": "v0.14.0-0-gc9559fa"` (the board's half)
`[measured: finding T-0546, on a simulated board; not yet against a real one]`. A different board version means J did not
flash. Then put the rig's configuration in the machine's place. In the repository's folder:

```
cp simulation/klipper/config/rig.cfg ~/printer_data/config/rig.cfg
sed -i 's/^\[include machine.cfg\]/[include rig.cfg]/' ~/printer_data/config/printer.cfg
curl -s -X POST http://127.0.0.1:7125/printer/firmware_restart
```

From here on, "in `rig.cfg`" means the copy in `~/printer_data/config/`. What you may have to change there stands in it already, behind `#set `: take those five characters away, write this page's value, save, `FIRMWARE_RESTART`.
Put `#set ` back and the machine's own value holds again. **Running `install.sh` again puts the machine's configuration back**: do that when stage 2 is over, and repeat the three lines if you run it before.

**How to send Klipper a command.** There is no screen for it: you type it at the Pi's login. From here on, a command in capitals (`QUERY_ENDSTOPS`, `G1 …`,
`SET_…`) goes through `gc`, and `said` shows what Klipper answered. Paste these lines once after each login:

```
gc() { curl -s -G http://127.0.0.1:7125/printer/gcode/script --data-urlencode "script=$1"; echo; }
said() { curl -s "http://127.0.0.1:7125/server/gcode_store?count=${1:-10}" | python3 -c 'import json, sys; print(*(m["message"] for m in json.load(sys.stdin)["result"]["gcode_store"]), sep="\n")'; }
```

`gc "QUERY_ENDSTOPS"` prints only `{"result":"ok"}`, or a long line that starts with `{"error":` and has the reason in it. Then `said` prints the last ten lines, yours and
Klipper's; `said 60` prints sixty. **A mistyped command is answered `ok` too, and nothing happens: `said` then shows `Unknown command`.** So look at `said` after every command whose result you write down.
`gc "G1 …"` answers at once, while the lift still moves; `gc "M400"` waits until it stands. Where a step gives several commands, each is a `gc` of its own.
After `gc "FIRMWARE_RESTART"` wait about ten seconds before the next one; an answer with `Klippy Disconnected` in it means wait a little more.

**M. Which lead the outputs switch** (finding T-0052), before the valve, pump or regulator is connected. Nothing on
HE0, FAN0 or FAN1; 24 V on; Klipper ready. Multimeter on DC volts. For each of HE0 (`pump`), FAN0 (`valve`) and FAN1
(`lights`): (i) red probe on the output's contact marked +, black probe on the − screw of S-033: write down the
reading with the output off, then after `SET_PIN PIN=<name> VALUE=1`, then `SET_PIN PIN=<name> VALUE=0`.
(ii) Both probes across the output's two contacts, the same three readings. Expected: (i) about 24 V in both states
(+ is fixed at 24 V); (ii) about 0 V off and 24 V on (the board switches the − lead). Only then connect the pump (its `PWM` wire as step 3
chose, still on the pump's own `GND` or `Vm` wire: **never on a ground of the board**, because HE0 switches the pump's minus) to
HE0, the valve to FAN0 and (if B-001's strips are on the bench) the regulator to FAN1, + to +. The light strip never
goes on a fan output directly (finding T-0052).
If the strips hang on FAN1 through the regulator and B-001's stand and camera are beside them, one more look: does the machine's camera program wait long enough
for the lights (`LIGHTS_S`, 0.3 s `[assumed]`)? With an ordinary card in the stand, save this as `lit.py` in the repository's folder and run
`python3 lit.py <ExposureTime> <AnalogueGain> <best>` (B-001's figures). `lit0.jpg` to `lit4.jpg` must be as light as `lit_steady.jpg`, over the whole card:

```python
import sys, time, urllib.request
sys.path.insert(0, "software/service")
import cv2, pi_camera
exposure, gain, lens = map(float, sys.argv[1:])
cam = pi_camera.Picamera2Camera({"exposure_us": exposure, "gain": gain, "lens_position": lens})
def lights(value):
    url = f"http://127.0.0.1:7125/printer/gcode/script?script=SET_PIN%20PIN=lights%20VALUE={value}"
    urllib.request.urlopen(urllib.request.Request(url, method="POST")).read()
cam.capture()
for n in range(5):
    lights(0)
    time.sleep(3)
    lights(1)
    cv2.imwrite(f"lit{n}.jpg", cam.capture().image)
time.sleep(3)
cv2.imwrite("lit_steady.jpg", cam.capture().image)
```

**N. Motor direction** (finding T-0099). Carriage at mid travel, motor on. `FORCE_MOVE STEPPER=stepper_z DISTANCE=5
VELOCITY=5`: the carriage must go **up** (Klipper's Z is 0 at the top and negative below, ICD-03 section 5). If it goes
down, set `dir_pin: !Z_DIR` in `rig.cfg` and write it down: `machine.cfg` takes the same
change. X and Y cannot be checked here (no motors); Klipper's stock file for this board inverts both and
`machine.cfg` does not, which the first build checks the same way. That difference is not a pin error.

**O. The cover loop input and its pull-up** (findings T-0099, T-0071). Klipper reads TH0's pin as the machine's cover loop, the button
`cover_loop`. With nothing in the TH0 socket, `QUERY_BUTTON BUTTON=cover_loop` must read `PRESSED`; then with its
two contacts joined by a short wire, again: `RELEASED`. Ten times each way, unplugging and replugging the wire. Then, wire out:
DC volts across the two contacts (expected about 3.3 V); then the meter on its mA range across the two contacts
(the current a closed loop draws). The pull-up is the volts divided by the current (about 4.7 kΩ, 0.7 mA,
`[assumed]`: no page read gives it). **Put the wire back in and leave it there**: as on the machine, `HOME` and the cycle script refuse with `E_COVER_OPEN` while the loop is open, and after
it was open they want a `HOME` first.

**P. The wall-end input** (findings T-0071, T-0099, T-0244). Wire a spare S-015 normally closed to the Z-probe header:
COM to its GND contact, NC to the PA1 contact (the header's third pin from the PC14 end, `[verified in ICD-02 section
2]`). Klipper reads it as the button `wall_end`, `pin: ^WALL_END`, with no `!`: since T-0244 the firmware reads
every switch on the machine `^PIN` (ICD-02 section 2), and so does every switch on the rig, the home switch included.
(a) `QUERY_BUTTON BUTTON=wall_end` with the lever free (off the striker), then held down (on it): ten times each.
Expected `RELEASED` free and `PRESSED` held. Then pull the plug off the header and ask once more: expected
`PRESSED`, as a broken wire must read. If free reads `PRESSED` and held `RELEASED`, the wire is on the switch's
normally-open lug: move it to NC and start again.
(b) **1,000 presses at the input's own current** (ADR-0019 decision 9: the D2F's gold contacts are rated down to
"1 mA at 5 VDC" and the board's pull-up passes about 0.07 to 0.1 mA `[assumed: 30 to 50 kΩ]`). `rig.cfg` counts them, and `PRESSES` prints the count
(`[measured: finding T-0546]`: it counts on a simulated board, not yet on a real switch).
Press the lever all the way and let it go, at about one press a second, in ten rounds of 100 counted by
hand; type `PRESSES` after each round. Each round should add exactly 100 to both counts: write down any round that
does not, and by how much. 1,000 presses take about 20 minutes. If the counts slip, ADR-0019's fix is a 3.3 kΩ
resistor from 3.3 V to the input (1 mA; three S-091 side by side are 3.3 kΩ): fit one at the header and run the ten rounds again.
ADR-0019 decision 9 put this count in stage 1. It sits here because stage 1 never powers the board, and the count is
only worth having at the board's own pull-up current (finding T-0277, judgment call). It needs nothing from stage 2
but the flashed board, so it can run as soon as J to L are done, before the lift is built.

## Stage 2: steps

10. Mount the head on the lift carriage over the pocket ("Put it together" above, (f) and (g)), with the posts and the lip that met TH-P9 in step 8b, the same insert in both pockets.
    Then do step 38 before step 11: it may change the posts.
11. **Touch repeatability.** 50 touches on the same stack without picking, cup empty; then 50 with one card held
    on the cup: `PROBE_ACCURACY SAMPLES=50` each time (without `SAMPLES` Klipper makes ten). `said 53` prints the height of each switch trip and, last, the standard deviation. Report the standard deviation of each 50.
    This is at the configured touch speed, 5 mm/s. Then 50 more, cup empty,
    at 10 mm/s and at 20 mm/s (`PROBE_ACCURACY PROBE_SPEED=10 SAMPLES=50`, `PROBE_ACCURACY PROBE_SPEED=20 SAMPLES=50`; Klipper silently
    ignores `SPEED=`, so the old wording ran all three at 5 mm/s `[measured: T-0137, Klipper v0.14.0 batch mode]`),
    and report those two as well: the fastest speed that still meets TH-H2 becomes the configured speed, which sets
    how long every touch takes (TH-T1). 20 mm/s is also the speed every `TOUCH` first finds the surface at
    (ICD-03 section 1, T-0137): note any knock or a card pushed down, and whether the 5 mm/s touches taken straight
    after the 20 mm/s ones read the same as before them (a lift that slips steps stopping on the switch would not).
    11b. **Touch on a slope** (calibration touches the 30° lead-in of every pocket, ICD-03 section 6). It needs a pocket whose mouth slopes:
    one of the two test pockets (**P-005**), empty, off the shuttle, and the shuttle off the deck. (The B-003 coupon will not do: its pocket has straight walls.)
    - *Set up.* Stand the pocket by itself on the rig, nothing beside it, and turn it as for a pick: the line through the two peel posts runs
      across its short side. Tape it down at its foot, so that the cup's lip comes down on the middle of the slope of one **long** wall.
    - *Look before you touch.* The cup now stands so close to the wall that the **outer peel post** hangs beyond it. It must pass outside the wall:
      a post that lands on the wall's top trips the switch too, and you would measure the post. Lower the head in small steps (`G1 Z`) until the lip
      just meets the slope. Cut five bulk cards down to about 44 mm, so that they reach **3 mm above the wall, not over 5**, and hold them together, upright, against
      the wall's outer face where the post is: **nothing of the head may touch them.** (Five cards are 1.5 mm. With the lip at mid-slope and a wall that ends 40 mm from
      the pocket's middle, the post leaves 1.7 to 2.5 mm. Whole cards would stand so high that they meet the leg above the post, which does no harm
      `[derived from assumed: finding T-0527]`.)
    - *If they are touched:* first see that the lip is at mid-slope and the pocket is not askew, and look again. Then measure the pocket's outside across its
      short side: more than 80 mm is too wide. Too wide, or still touching: **use the two short walls instead**, the cup over the middle of the wall. There both
      posts hang inside the pocket, however thick the wall is `[derived from assumed: finding T-0527]`. Write down that you did. Do not file the wall or take a post out.
    - *Touch.* 30 touches, cup empty: `PROBE_ACCURACY SAMPLES=30`, then `said 33` for each height. Move the pocket, without turning it, so the lip lands at the same place on the
      opposite slope. **Look again: it is the other post now.** Then 30 more.
    - *Report* the standard deviation of each 30, and the difference between the two
      walls' mean heights (the switch's give on a slope, both sides). Note if the cup slid along the slope, and which pair of walls it was.
    *(There is no step 11c. It tried touches at the edge of a pile of cards; since T-0516 the calibration makes none there, so T-0522 took it out.)*
12. Run the 500-cycle script: pick from pocket A, lift, place into pocket B; when A is empty, swap. In the repository's folder, sensor connected, setup L to O done:
    `python3 lanes/fw/pick_cycles.py --cards 100 --cycles 500`.
    - *It asks, you slide.* The lift moves by itself, the shuttle does not. The script says which pocket belongs under the cup; slide it there, **take your hands away**, press Enter. Nothing moves while it waits.
      It begins with both pockets empty (their floors), then one card (what a held card reads), then the whole pile.
    - *To end it:* `q` and Enter at any question: the head goes up, pump off. **Ctrl-C while the lift moves stops it at once**, as Stop now does: the motor lets go and a held card falls; then `FIRMWARE_RESTART`, `HOME`.
      After three picks without vacuum, a dropped card, or something in a pocket's mouth it waits for you and says what to look at. After an error of Klipper's or of the sensor it switches pump and valve off and ends.
      A run that was ended is not taken up again: start a new one and add the two logs' numbers.
    - *The log* is `picks-<date>-<time>.csv`, one line a cycle; the numbers for the record are printed at the end and kept beside it in the `.txt`. A pick that
      shows no vacuum is tried again, up to three attempts in all. For every cycle the script logs: touch height (`touch_z`),
      attempts, time from valve switch to vacuum threshold (`grip_s`), the weakest vacuum while it held the card (`held_kpa`, under the air), time to vent (`vent_s`: until the line is within 2 kPa of the air), cycle time (`cycle_s`, **your sliding left out**), and the
      height the touch was expected at (`expected_z`: the number of cards in the pocket × the card's thickness, 0.305 mm, above the floor height
      touched with the pocket empty). `flags` names what it noticed: `double`, `drop`, `pile` (not as high as the last move left it), `no vacuum`.
    - *For TH-T4*, from the lines the script prints at the end: the typical cycle, less the typical "valve switch to grip", less what the typical "to vent" is over 0.3 s. About 9.1 s is expected with
      100 cards, 11.2 with nearly empty pockets (step 15: no mark) `[computed from assumed: lanes/qa/cycle_time.py]`. That is the lift and Klipper alone: a figure over 9.5 s means the lift runs slower than `machine.cfg` says, not that the head is bad.
      For the worst, take the longest `cycle_s` among the log's lines with `attempts` 1: the script's own "worst" counts picks that were tried again. A line about 4.3 s longer than its neighbours had a touch that was taken again.
13. Watch or film the run. After every 100 cycles the script asks: count the cards in each pocket by hand, put them back as they lay, and type the two numbers. It compares them with its own
    count. A difference the log did not flag is an **unflagged** double pick or drop, and the log says `UNFLAGGED`.
14. Repeat 100 cycles with the curled cards on top of the stack: `python3 lanes/fw/pick_cycles.py --cards 100 --cycles 100`.
15. Repeat 100 cycles with the pocket nearly empty (10 cards: `python3 lanes/fw/pick_cycles.py --cards 10 --cycles 100`) and 100 with it full (100 cards, the command of step 14).
16. If S-006, S-008 and S-009 were bought: repeat 100 cycles with the 16 mm cup, then 100 with the small pump and valve, each with the command of step 14.
17. Photograph cards as in step 9.
19. **Lift holds unpowered.** Strap weight to the carriage until carriage plus load weighs 0.8 kg on the scale.
    Raise it to mid travel. Measure from the base to the carriage with the calipers' depth rod. Turn the motors off
    (`M84`), wait 1 minute, measure; wait until 10 minutes have passed, measure. Rap the column with a knuckle five
    times and measure again. Repeat the whole step at 1.2 kg.
20. **Lift stops when power is cut mid-move.** At 0.8 kg and from the top, start a full-speed downward move and stop it at about mid travel, all in one line:
    `gc "G1 Z-140 F6000"; sleep 1.8; gc "M112"` (less far than -140 if the rig's lift ends higher). Record how far the carriage travels after the stop and whether it
    then stays put. `FIRMWARE_RESTART`, wait, `HOME`. Three times. If step 19 or 20 fails, fit the 2 mm-lead screw (S-022), change the lift to 1600
    steps/mm, and repeat both.
21. **Where a released card lands.** Take pocket B and its front spacer out and tape paper to the shuttle's floor in its place. Push one card into the corner of
    the first pocket so it starts from the same place each time. Pick it, slide the shuttle to its other stop, lower
    to 2 mm above the paper, vent, lift. Trace two corners of the card with a sharp pencil. Thirty times with the
    same card, then measure the spread of the pencil marks across and along the card.
22. **What the lead-in will swallow.** Pocket B back in. Fit the 1.0 mm spacer so the second pocket is off-centre by that much (to the right; "The shuttle" says which spacer goes on the other side). Push
    the card in the first pocket hard against the wall on the side the second was moved away from. Pick, slide,
    place, 20 times; count the cards that land flat without help. Repeat with the 1.5, 2.0 and 2.5 mm spacers, then
    all four again with the second pocket shifted along the card's long side instead (to the front; push the card against the first pocket's **rear** wall then). **Leave the spacers out: step 58 uses
    them next.**

Trays (need the printed tray and bay; steps 23 to 26 are ADR-0016's. **Rewritten by T-0069 for ADR-0016
Amendment 4**: a tray is held shut by one magnet pair and a lip on its face, with no hook, spring or pop, and has its
own seated switch in a pocket above its opening. Numbers are unchanged; step 26 is withdrawn, not reused. **Steps 23 to 25 and 31 are done on a table**, `rig_bay` and `rig_bay_tail` end to end: "The tray's bay" above):

23. **Tray seat.** Shut the tray 30 times with 50 cards on it, then 30 times with 100. Each time measure, with the
    calipers' depth rod, from the bin front to the tray face at the same mark, and from the bin's top edge down to
    the tray floor at the same mark.
24. **Hold and pull-out.** With the tray shut, hook the kitchen scale's pan edge (or a loop of string to it) behind
    the lip at its middle and pull straight out slowly; record the largest reading before the tray moves, three times
    each with 0, 50 and 100 cards. Then push the tray to about 2 mm from shut and let go: does it pull itself home?
    10 times each with 0 and 100 cards.
25. **Droop.** Pull the tray fully out with 100 cards. Measure the drop of its front edge against the shut
    position. Push it shut without lifting it.
26. *Withdrawn by T-0069 (ADR-0016 Amendment 4): the head does not release a tray; there is nothing to release.*
    *The number is kept so nothing else moves.*

Added by T-0090:

27. **One card or two?** Hold one card on the cup and touch the same stack 20 times, logging each height. Put a
    second card under the first by hand so the cup carries two (pick from a stack of two loose cards), and touch 20
    more times. Report the difference for each of the 20 pairs.
28. **Wear.** 10 marked cards and nothing else: `python3 lanes/fw/pick_cycles.py --cards 10 --cycles 2000`, so that each is picked 200
    times (about 6 to 7 hours at 11.1 to 12.7 s a cycle `[computed from assumed: lanes/qa/cycle_time.py]`, and your sliding on top; it can be done in parts, each with fewer `--cycles`). Photograph them as in step 9
    beside 10 untouched cards.
29. **Homing repeats.** `HOME` ten times. After each, `PROBE_ACCURACY SAMPLES=10` on the same fixed surface (the
    empty pocket floor): ten touches, and Klipper prints their average. If step 11 read above 0.030 mm, use
    `SAMPLES=30`. Report the ten averages. Then switch the motors off (`M84`), push the carriage down a few
    millimetres by hand, `HOME`, and take one more average the same way. (One touch per home, as this step used to
    say, cannot pass: touch noise alone spreads ten single touches about 0.09 mm, `lanes/qa/thresholds.md` TH-H4.)
    29b. **Home over-travel** (TH-H6; finding T-0129; ICD-03 calls this "step 29"). Klipper stops a homing move
    without slowing down, so the carriage runs on past the switch's trip. This step measures how close it comes to the
    stop, with a witness that keeps the closest point: a dab of modelling clay squashed by the carriage. (A feeler
    gauge after the carriage has stopped cannot see it: the lift and its parts spring up past where they settle, and a
    full `HOME` steps back 1.0 mm before you can measure.)
    **Set the switch first, from the open side.** Raise the carriage (`G1` moves) until the gap between its top and
    the printed stop takes the ten-sheet paper stack (about 1.0 mm; write down the stack's measured thickness) with a
    light drag. Start with the switch low in its slots and raise it until `QUERY_ENDSTOPS` first reports `stepper_z:TRIGGERED` in place of `stepper_z:open`;
    tighten. If you go past, drop it well below and raise it again: never lower it until it releases. Lower the
    carriage 10 mm and take the paper out. (The rig's printed stop stands in for the machine's ceiling. On the
    machine the same setting is made **under column 0's top-level lid, from the open side**, judging the band's
    1.9 mm with a 1.0 + 0.9 mm feeler stack; then the stop tab in the well is set against column 0 with the same
    stack, ADR-0016 D4 and finding T-0198. The assembly guide carries that; this step only proves the method.)
    (a) In `rig.cfg` set `homing_retract_dist: 0` and `homing_speed: 10` (one approach, no second) and restart. Put two
    fresh cones of clay, each about 3 mm tall, on the carriage top: one beside the switch lever, one at the carriage's
    highest point under the stop. `G28 Z`. Lower the carriage 10 mm, lift each dab off and measure its squashed
    thickness with the calipers: that is the closest gap. Write down any message Klipper gives and any click or crunch
    from the switch. Ten times, fresh clay each time.
    (b) The same ten times with `homing_speed: 20`. This is past the budget's ceiling on purpose: the lift's first
    homing approach may be at most **12 mm/s** (12.56, rounded down; ICD-03 sections 4 and 5 `[derived from assumed:
    lanes/fw/home_overtravel.py with mech's 0.37 mm relief, finding T-0249]`), and the machine uses 10. At 20 the carriage
    runs on far enough past the trip for the clay to show how the overrun grows with speed. It is safe for the switch: at
    worst 0.32 mm of the lever's 0.55 `[derived from assumed: same script]`. A gap under (a)'s mark is expected here and fails nothing.
    (c) Back to the machine's values (`homing_speed: 10`, `second_homing_speed: 2`, `homing_retract_dist: 2`) and
    `HOME` ten times, clay as in (a) each time.
    (d) Step 29's ten `HOME`s again with `second_homing_speed: 5`: report the spread of the ten averages beside step
    29's at 2 mm/s. If 5 mm/s is no worse, the second approach goes to 5 mm/s (finding T-0129, judgment call 2).
    Fail of (a) or (c): `fw` lowers the first approach and this step runs again before any bin is printed for the wall.
30. **Two supplies, either order** (risk RK-20). (a) Pi on, wait for it to start, then the 24 V adapter: does
    Klipper report ready by itself, and does `HOME` run? (b) Everything off; 24 V first, then the Pi: the same two
    questions. (c) Pi on, 24 V off, USB cable connected, 5 minutes: do the pump, valve or motor do anything, and is
    any part of the board warm to the touch? (d) 24 V on, Pi off: do the outputs stay off?
31. **Tray play and switch.** First fit the switch the way the assembly guide does (steps 21.4 to 21.8 and 21.10 of its chapter "Input/output bin: tray switches and trays"; ADR-0016 Amendment 4, D3), because the machine's trays rest on it:
    push the filament in at the window until it shows at the bin's end, tape the switch's two wires to its tail and pull them through. **Did the filament find its way, and did
    it pull the pair through** without the tape letting go? The switch then sits in its window by its fit alone: **no glue here**. Set it by the **tray's grub screw**, not by moving
    the switch, which has no slots: slide a **0.15 mm** feeler down between the lip and the bin
    face, press the lip onto it beside the screw, turn the screw slowly in from the tray's front with a 0.9 mm hex key and stop at the first beep; take the feeler out: it must still beep. Not 0.25 mm: at the
    switch's worst movement differential that leaves it closed until the tray is 0.53 mm out, past TH-Y4's 0.5
    `[derived from verified: finding T-0228]`. With no 0.15 mm blade, use one sheet of printer paper (about 0.1 mm)
    and write down that you did.
    Then, with the tray seated, push its front left and right and measure the movement. Pull
    it out slowly and note, with the depth rod, how far out it is when the switch changes. Last, pull the tray right out and push it home **50 times**: is the switch's case
    still against the back of its window, or has it crept forward? Read the change once more. (The guide has a drop of glue for a case that slides; this says whether every machine needs it.)
32. **Picking from a tray.** `rig_bay` with the short tray in pocket A's place on the shuttle ("The tray's bay"). 100 pick-and-place cycles with the tray as the source pocket, opening and shutting the
    tray by hand every 10 cycles, when the script asks: `python3 lanes/fw/pick_cycles.py --cards 100 --cycles 100 --tray`. Pocket B and the tray take turns under the cup. Tally as in step 7, and count by hand as in step 13.

Added by T-0113:

33. **Clearing a lodged card with the cup** (ADR-0018, `JAMMED`). In the lead-in pocket on the shuttle, stand one
    card half in the mouth, tilted on one edge, the way a place that caught the lip would leave it. Lower the head
    onto it once with a touch (no vacuum) and lift. Did the card drop flat into the pocket? 20 times, varying the
    tilt. Then 20 times setting a held card down onto the lodged one, as a place would, and venting. Record each as
    seated, still lodged, or worse (bent, pushed further in).
34. **How fast the lift can go.** Touch the fixed surface once (`PROBE_ACCURACY SAMPLES=10`). At the configured
    limits (`max_z_velocity` 50 mm/s, `max_z_accel` 300 mm/s², `machine.cfg`), with the 0.8 kg load of step 19
    strapped on, run the carriage over its full stroke and back 20 times (`G1 Z… F6000`), then touch again. **Keep the `F6000`** (100 mm/s): Klipper never goes over its own limit, but without an `F`
    a move runs at the last one given, 25 mm/s to begin with, and then the limit is not tried at all. A change
    of more than 0.05 mm, or a knock or grinding sound, is a missed step. If clean, raise the pair in `rig.cfg` to 75 mm/s and
    500 mm/s², then 100 mm/s and 800 mm/s², with a `FIRMWARE_RESTART` and `HOME` each time, and repeat; if not, halve them until clean. Report the fastest clean
    pair. The configuration takes it less 20 % `[assumed]`, and `variable_f_z` in `machine.cfg` with it (mm/min, 3000 now): LIFT asks for that speed, so without it only the acceleration helps. A faster lift is worth 0.3 to 0.8 s a cycle
    `[computed from assumed: lanes/qa/cycle_time.py]`. The track and the reach cannot be timed on this rig; the
    first build times them the same way. This runs at the configured `run_current`; step 39 (b) asks the same question
    at the lift's starting current.

Added by T-0161:

37. **Lift nut backlash** (TH-H7; finding T-0094). Carriage with the head, no added load. Pick a target at mid travel.
    (a) Come to it from 5 mm above (`G1 Z<target+5>` then `G1 Z<target>`), wait 2 s and read base to carriage with the
    calipers' depth rod at a marked spot. Then from 5 mm below (`G1 Z<target-5>`, `G1 Z<target>`), read again. Ten
    pairs. Report the ten differences and their mean. (b) At the target, motor on, push the carriage up by hand,
    firmly but without forcing it, and read the depth rod while pushing: gravity keeps the nut loaded on one side, and
    this shows the play it hides. Three times.
38. **How far a held card hangs below the cup** (TH-P16; findings T-0094, T-0471). Do this straight after step 10: a miss changes
    the posts, and then the 500 cycles would have to be run again.
    - *The lip.* Bring the head to 30 mm above a flat plate. Pump off, cup empty: measure from the plate up to the cup's lip
      with the depth rod.
    - *The card.* Hold a card on the cup (valve in grip, as in a pick) and measure from the plate up to the card's
      **underside** at its four corners and at the middle of each long edge. Take the lowest. The hang is the lip reading less
      that reading. It includes the card's own 0.3 mm, so a flat card that is not bent reads about 0.3, or less when the
      cup draws it up.
    - *Under the middle.* Hold the rod under the card's middle as well. That reading less the lip's, plus 0.3 mm, is how far the bellows closed
      (at most 4 mm): the one figure the choice of the posts had to guess (`lanes/mech/peel_posts.py`, T-0482).
    - *Which cards.* Ten new, flat cards. Then ten of the visibly curled cards from stage 1, each turned so that it lies on the
      table as an arch, ends down, and picked that way up. That is the way that hangs furthest.
    - *What it means.* **1.2 mm or less: passes on any machine.** Over 1.2 and up to 1.5 mm: passes only if the finished machine's
      lift tower stands level enough, which its first calibration shows (the Record table says how). Over 1.5: a miss.
    - *If flat cards miss*, the posts are doing it: the cup draws the card up between them and its long edges bend down. Put in
      the posts with the next longer set-back (2, then 2.5, then 3 mm), do this step again, and if they pass repeat
      steps 6 and 7 with them, because they also pull less hard at a second card. *If only curled cards miss*, write down each one's
      hang and the height of its arch on the table, and carry on with step 11.
39. **The lift's current** (finding T-0052; T-0099, T-0122). Strap weight on until carriage, head and load weigh
    1.1 kg on the scale (the machine's lift load `[assumed: finding T-0052]`). Work low: put a folded towel on the
    base and keep the carriage within 30 mm of the bottom, because a stalled lift may slide down (step 19).
    (a) **Lowest current that lifts.** Touch the fixed surface (`PROBE_ACCURACY SAMPLES=10`). `SET_TMC_CURRENT
    STEPPER=stepper_z CURRENT=0.31`, then move up 20 mm and back down at 10 mm/s (`G1 Z… F600`) three times, and touch
    again. A change of more than 0.05 mm, a knock or a buzz is a stall. If clean, lower the current by 0.025 A and
    repeat; stop at the first stall. Report the lowest current that was clean three times out of three, **as Klipper
    printed it** (`said`). It prints two decimals, and the driver has only certain steps: `0.31A` is 0.306 A set, `0.28A` 0.275, `0.24A` 0.245, `0.21A` 0.214, `0.18A` 0.184. The same figure twice running is the same step: go on down. `fw` sets the lift's `run_current`
    to twice this (finding T-0052).
    (b) **Top speed at the starting current.** Step 34's first pair (50 mm/s, 300 mm/s²) over the full stroke and back,
    20 times, with this 1.1 kg, at 0.31 A (as `mcu-skr-mini-e3-v3.cfg` stands) and again at 0.337 A (proposed in `fw`
    T-0201). Touch before and after each as in step 34. Clean or not, for each current. Then `SET_TMC_CURRENT
    STEPPER=stepper_z CURRENT=0.31` to put it back.
    (c) **How hard a stalled lift pushes** (TH-H8, added by T-0344; ADR-0016 Amendment 3 C7 items 8 and 9). If the cup's switch ever
    fails, the lift drives down until its motor gives up, and that push comes back up through the cup into two bought plates and the
    printed parts on them. About **51 N (5.2 kg)** is expected `[derived from assumed: lanes/elec/scripts/lift_current.py, screw efficiency 0.4]`.
    Keep the 1.1 kg on and the current at 0.31. The push is read under the carriage, not under the cup: that is the most that
    can reach the cup, and it spares the cup, the plunger and the bracket.
    - *Set up.* `G28 Z`, then touch the fixed surface (`PROBE_ACCURACY SAMPLES=10`) and write down the average. Take the deck off (two screws) and clamp the rig's foot to the table: the push lifts it. Stand the scale on the
      table in front of the column, where the deck stood. The board runs from front to back to the right of the column and over the foot's 37 mm front wall: pack scale and block alike until it clears that wall by a few millimetres.
      The fixed surface stands on the deck, so first learn how well the deck comes back: mark its feet on the table, touch, take it off, put it back against the foot, screw it, touch. What the two averages differ by is not the lift's fault later on. Lay one pencil across the scale's pan and the other on a block of the same height, 240 mm away, and the board across both:
      the scale now carries half of what presses on the board's middle, so a 5 kg scale is enough. Mark the middle between the pencils and stand a wood block on
      it, under the carriage plate's lower edge and as near the column as it goes. Nothing else, the strapped weight included, may touch the
      block or the board. Set the scale to zero with the board and block on it. Fingers stay clear of the block from here on.
    - *Stall it, gently.* `G91`. Come down until the block is all but touched. Then `G1 Z-0.1 F60`, wait 2 s, read the scale; repeat to
      1.5 kg on the display. From there use `G1 Z-0.02 F60`, one at a time. The reading climbs, then stops climbing or drops back, perhaps with a click: the motor
      has slipped, and that is the stall. **Stop after the first slip.** Never hold it there, never send one long move into the block, and stop anyway
      at **4.0 kg on the display** or at the scale's own limit, if that is lower.
    - *Let go.* At once `G1 Z20 F300`, take the block, board and scale out, `G90`, then **`G28 Z` before any other move**: a slipped motor
      leaves Klipper's height wrong. Touch the fixed surface again: the average must be within 0.06 mm of the first (TH-H4). If it is not,
      find what moved (nut, bracket, plate) before you go on.
    - *Three times.* The push is **twice the highest reading**, the 1.1 kg included. Write down all three, in kg.

    **5.2 kg (51 N) or less**: the lift stays as it is. **Over 5.2, up to 5.8 kg (57 N)**: the current may stay, and `fw` brings the lift's travel speed down from
    50 to 30 mm/s (`_CC.f_z` 3000 to 1800), because a stop at full speed adds to the push (finding T-0358). **Over 5.8**: the current comes down before the machine is built. `elec`
    works out the new one and `fw` sets it: new current = 0.306 A × (5.8 − 1.1) ÷ (reading − 1.1), then the next of the driver's steps below (they are 0.031 A apart).
    Example: 6.5 kg gives 0.266, so 0.245 A. If that is under twice what (a) found, the lift is asked for more than the plates can take:
    write it down, and `elec` and `mech` settle it (a thicker plate, or less weight). If (a) asks for **more** than 0.31 A, `fw` checks it the same
    way first: the motor's part grows in step with the current.

    *Afterwards, two quick looks*, because a stall loads the motor's shaft and the coupler the way a crash does. Power off, adapter unplugged. The coupler's length with the calipers: within **0.1 mm** of step 49's
    (longer: loosen its two upper set screws, let the lift screw down onto the shaft, tighten, read again). And turn the lift screw by hand
    through a few turns: it must run smoothly, with **no grinding or catching** at the motor.

Added by T-0146:

40. **Three readings of the bought rail** (ADR-0016 Amendment 2: the mast's roller runs in the top rail's slot and
    bears on its lips; `lanes/mech/findings/T-0126.md`, call C-158). Use the S-023 bar's cut end from the column cut,
    deburred, so the profile can be read end-on. With the calipers, on one of the four slots: (a) the slot's opening,
    between the two lips' edges, at the cut end and, with the inside jaws, 100 mm in from it; (b) the lip's
    thickness, from the outer face to the lip's underside; (c) the width of the flat on the lip's edge, above the V-shaped
    chamfer that leads into the cavity: the roller runs on it (if the edge is rounded with no flat, say so and give
    the rounding's size by eye against the calipers' jaws). Also (d) the cavity behind the slot, across, if the
    jaws reach. Photograph the cut end square on with the ruler beside it.

Added by T-0234 (the cover loop: ADR-0018, ICD-02 section 6, finding T-0178). Every cover of the machine carries a
magnet over a reed in the wall, near its middle under a lid and over one end behind a back cover; all eight reeds and the four joint contacts are one ring on the board's
`cover` input, which reads closed (`RELEASED`) only while every cover is on and every column joined. The reed's
release distance is not published, so these two steps measure what the design rests on. Keep every reed at least
50 mm from any magnet but its own while you work, the contacts' included `[assumed: ICD-02 section 6 keeps 10 mm]`.

43. **Where each reed closes and opens** (TH-V2 (a) to (c)). Tape one reed flat on the table, its leads to the meter
    on continuity. The two kinds of cover hold their magnet at different places, so **number the reeds 1 to 8 and give
    each its own place**, then mark its body there, from the middle toward one end `[derived: ICD-02 section 6, "Sensing
    magnet" and "Lift that opens a reed", from lanes/elec/scripts/cover_sensor.py]`:

    | Reeds | For | Mark, from the middle | Seated stack for (c), (d) and step 44 | Opening gap that still shows a 15 mm lift |
    | --- | --- | --- | --- | --- |
    | 1 to 5 | the five lids: tower, three bins, cap | **3.0 mm** | **1.6 mm** (1.1 mm as drawn + 0.5 high) | **14.6 mm** or less |
    | 6 to 8 | the three back covers | **4.5 mm** (over the end) | **2.5 mm** (2.0 mm as drawn + 0.5 high) | **15.7 mm** or less |

    Lay about ten cards either side of the reed so their top is level with the reed's top, and build a stack of cards
    across the three, so the stack lies flat on the reed. One S-041 magnet goes flat on top of the stack, its centre
    over the mark (its axis toward the reed, as in a cover). The gap is the stack's thickness over the reed: measure
    it with the calipers each time; do not count cards (a card is about 0.3 mm `[assumed]`; B-004 measures it).
    (a) **Coming down**: start with about 25 mm of stack (the meter silent) and take cards off, a few at a time and
    then one at a time, until it beeps. Measure: the closing gap. (b) **Going up**: add cards one at a time until the
    beep stops. Measure: the opening gap. Three times each way, then once each way with the magnet turned over.
    An opening gap above the table's figure is **not a build fault** and nothing is to be redone: write it down and carry
    on. The gaps go to `elec`, which moves the magnet's seat to suit the real reeds. It may well happen: the 15 mm rests
    on an assumed magnet inside the maker's test actuator, and the other way to read the reed's rating has some
    covers opening their reed only at 18.2 mm of lift `[derived from verified and assumed: finding T-0283]`.
    (c) **Seated out of place**: the reed's own seated stack from the table (no thinner), the
    magnet's centre moved 1 mm along the reed each way, then 1 mm across it each way: does it beep every time?
    Do (a) to (c) for each of the eight reeds with its own magnet, at its own place; keep each reed with its magnet.
    (d) **How fast the board sees it.** Wire one reed to TH0 in place of setup O's short wire. In a second login run
    `tail -n0 -f ~/printer_data/logs/klippy.log | grep --line-buffered "cover open"`: it waits, and prints a line each time. Magnet on the reed's seated stack: `QUERY_BUTTON BUTTON=cover_loop` reads `RELEASED`. Lift the magnet straight up and
    away in one movement, 20 mm or more, ten times: does "cover open" appear there within about half a second, by eye?
    (ICD-02 section 6's bench row: within 0.5 s of a cover lifting 15 mm `[assumed]`.)
44. **The loop through four joints** (TH-V2 (d); ICD-02 section 6's bench row: under 100 Ω over 20 mates of each
    joint). The four S-051 pairs and the eight reeds are **the machine's own** (four pairs on the order, none spare; ten
    reeds, two spare `[verified in repo: register rows S-051 and S-042, 2026-12-22]`), so every joint made here must let them go into the machine
    afterwards unchanged:
    - **Contacts.** Solder each S-051 half as ICD-02 says: the out leg on pins 1 and 6 joined, the return on pins 3
      and 4 joined, 2 and 5 left free. Those two bridges are the machine's and stay. Solder one bench tail of thin
      wire, about 100 mm, to pin 1 and one to pin 3 of each half. On the machine each tail is unsoldered from its pin
      and the run's 28 AWG wire soldered on in its place, so the machine's loop has no joint ICD-02 does not count.
      Keep the iron on a pin no longer than about 3 s each time `[assumed]`: the pins sit in a plastic body.
    - **Reeds.** Leave every 300 mm lead whole: **do not cut it** to the machine's 60 mm (ICD-02 section 6 cuts each
      lead to 60 mm when the reed goes into its seat, then splices it under S-080). Join the bench wires only to the
      last 20 mm of each lead: strip, twist, solder and tape. The machine's cut at 60 mm then takes every bench joint
      off with the offcut, and the reed goes in as if new. Untinned leads take solder after a clean strip.

    Lay the eight reeds out with their leads and the bench wires in the MVP's ring, left to right: the tower's lid
    reed joins joint 1's out pins to its return pins; each of the three columns runs its out leg from its left joint through its lid reed and its back
    reed to its right joint, and its return leg straight through; the cap's lid reed joins joint 4's out pins to its
    return pins; break the return leg in column 1 for the two ends that go to the board. Close every reed with its
    magnet at its own mark, on its own seated stack (step 43's table). (a) Meter on its lowest ohms range across the two ends: the loop's resistance. Then
    part and re-mate each of the four joints 20 times, measuring the loop after every mate; write down the highest
    reading for each joint. (b) Wire the two ends to TH0: `QUERY_BUTTON BUTTON=cover_loop` reads `RELEASED`; part each
    joint in turn and lift each magnet in turn, 20 mm or more: `PRESSED` every time, and `RELEASED` again when it is put back. Afterwards setup O's short wire goes back into TH0, and a `HOME`.

Added by T-0288, rewritten by T-0344 (ADR-0016 Amendment 3 C7 item 9; finding T-0336):

45. **The cart plate, before the cart bridge is printed. Nothing is drilled.** The machine's cart is the second S-024 kit; the rig does not use it.
    The printed cart bridge (`cad/parts/cart_bridge.py`) grips its plate by a stem that passes between two wheels and one M5 screw
    through a hole the plate already has. S-024 is VXB's kit, and its page gives no hole places; the figures here are from another seller's drawing of the same pattern
    `[verified: https://handsontec.com/dataspecs/linear%20motion/V-Slot%20Gantry%20Plate-20mm.pdf, 2026-12-22]`. VXB's pictures show that pattern, but that S-024 matches it is `[assumed]` until you measure it (finding T-0539).
    **Do not print the cart bridge until these readings are in.** A reading outside its limit costs a changed drawing, not a new plate: the Record table says who changes what.

    Start with the **bare plate**. Its wheel holes stand in two rows of five. In one row three of the holes are wider (about 7.2 mm, for the eccentric spacers);
    in the other all five are 5.1 mm. The plate's edge beside the row of five equal holes is the **rear edge**, and that row takes the two plain
    spacers. Photograph the plate square on, with the ruler beside it.
    (a) **Where the rear wheels stand.** In the rear row, from the middle hole to each of the two outer holes, centre to centre: measure between the holes' near sides and between their
    far sides, and take the average. **20.0 mm** each expected. Measure a wheel's diameter too (23.9 expected), and its thickness, side to side across the
    whole wheel but not its bearings (10.2 expected). Both are `[assumed]`: VXB gives neither. Write down what the wheel is made of, if the bag or the wheel says so; if nothing says so, write "not stated".
    (b) **Thickness**, at three places: **3.0 mm** expected. And **the side**, both ways: 65.5 (VXB's page) or 65.5 (the drawing), which agree. The page says "3mm x 65.5mm x 65.5mm"
    `[verified: https://vxb.com/products/black-2020-aluminum-extrusion-v-slot-gantry-suppor, 2026-12-29]`.
    (c) **The middle hole** of the rear row. Does an M5 screw drop through it? Its diameter (5.1 expected), and from the rear edge to its
    centre (to its near side, plus half its diameter): **12.9 mm** expected.
    Then the plate's **middle row**, the five holes across the plate from one wheel row to the other: the plate's centre hole has one more hole on each side of it. Their diameter
    (5.1 expected), and from the centre hole to each, centre to centre: **10.0 mm** expected `[assumed: read off the seller's pictures]`. Say if either is not there. Nothing is screwed into them.
    (d) **On the bar.** Fit the four wheels as the kit's maker says, plain spacers in the rear row, and put the plate on a piece of the S-023
    bar. Read the clear gap between the two rear wheels: **16.1 mm** expected. Then the gap between the bar's top face and the plate's
    underside: the kit's 6 mm spacers should give 1.5 mm `[derived from verified and assumed: finding T-0286]`.
    Last, with the bar lying flat on the table (it is what the rail stands on): the height from the table up to the **underside** and up to the **top** of the plate's **left edge** (the edge toward the lift tower, with the rear edge away from you),
    at its middle, with the wheels run down without play. **21.5 and 24.5 mm** expected `[derived from assumed: 20 mm of bar, 1.5 of gap, 3.0 of plate]`. On the machine that edge is what presses the cart's home switch, and the lever is
    only 0.3 mm of height away from missing it or rubbing (finding T-0373).

    *If there is no hole in the middle of the rear row:* measure and photograph the rest first. Then, if the place midway between the two rear wheel holes and 12.9 mm
    in from the rear edge is at least 6.8 mm from the edge of every other hole or slot, drill **one 5.1 mm hole** there, not
    countersunk, and deburr it. If something is nearer, do not drill; the photo goes to `mech`.

Added by T-0239. Steps 52 and 53 need the flashed board (setup J to L) and no lift, so they can run early.

51. **Does the cup take hold of a bare tray?** (findings T-0346, T-0342, T-0382.) At the end of a load the machine cannot tell the last card from the tray's floor by height, so it tries to pick: vacuum after the lift means a card. That works only if
    the cup finds **no** hold on the printed floor. Bay and short tray stand on the shuttle as in step 32. Tray home and **empty**. Touch its floor, valve to "grip", wait 1 s, lift to travel height as in a pick, wait 1 s, read `vac.py`; then vent. **20 times**, at five places round the middle, four each.
    Each time: how far under the pump-off reading is it after the lift? Did the tray lift, shift or click against its magnet? The three trays are the same print, so this one answers for the feed, the retrieved and the reject tray.
52. **How long the controller takes to come back** (TH-E3; finding T-0184). After a fault or Stop now the service restarts the board's firmware and waits for it, and you stand there meanwhile. In the repository's folder or anywhere on the Pi, save this as `restart.py`:

    ```python
    import json, sys, time, urllib.request
    def ask(path, post=False):
        try:
            with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:7125" + path, method="POST" if post else "GET"), timeout=5) as r:
                return json.load(r)["result"]
        except OSError:
            return {}
    def state():
        return ask("/printer/info").get("state", "no answer")
    for n in range(10):
        if "stop" in sys.argv:
            ask("/printer/emergency_stop", post=True)
            time.sleep(3)
        before, t, left = state(), time.monotonic(), None
        ask("/printer/firmware_restart", post=True)
        while time.monotonic() - t < 180:
            now = state()
            if left is None and now != before:
                left = time.monotonic() - t
            if now == "ready" and left is not None:
                break
            time.sleep(0.1)
        print(f"{n + 1}: {before} -> {now}, old word gone after {left or 0:.1f} s, ready after {time.monotonic() - t:.1f} s", flush=True)
        time.sleep(5)
    ```

    `python3 restart.py` restarts a healthy board ten times; then `python3 restart.py stop` stops it first each time, as Stop now does. Nothing should move; keep clear of the lift all the same, because its motor lets go (step 19).
    Write down the slowest "old word gone" and the slowest "ready" of each ten. A line that ends in anything but `ready`: copy it, and `curl -s http://127.0.0.1:7125/printer/info`.
53. **How warm the track motor makes a bin's floor** (TH-E4; finding T-0179). In the machine this motor stands 3 mm under the bottom bins' printed floor and holds the cart with 0.4 A through every pick and place, for hours.
    - *Set up.* 24 V **off**, adapter unplugged. Lower the lift to its lowest position by hand and unplug its motor from `ZAM`; plug the track motor (S-047) in there. Never plug a motor in or out with the power on. Stand
      the motor on two books, shaft down in the gap between them, its flat back up. Lay five cards (1.5 mm) along each of two opposite edges of its back, and five more on each: **3 mm**. Tape the thermometer's tip to the **underside** of SJ-02's
      floor, where the middle of the motor will be, and lay SJ-02 on the cards, pockets up. A probe too thick for the gap goes on top, inside the pocket: write that down. Tape a cardboard box round the motor,
      closed on all four sides, about 20 mm off it, up to SJ-02's underside: in the machine the air there hardly moves.
    - *Hold.* Power on. With `gc`: `SET_IDLE_TIMEOUT TIMEOUT=14400` (else the motors let go after 10 minutes), `SET_TMC_CURRENT STEPPER=stepper_z CURRENT=0.4 HOLDCURRENT=0.4` (it answers `Run Current: 0.40A Hold Current: 0.40A`; 0.398 is set),
      `SET_STEPPER_ENABLE STEPPER=stepper_z ENABLE=1`. The shaft must now resist your fingers.
    - *Read* the floor and the room, with the same thermometer, at the start and at 10, 20 and **30 minutes**. If the floor rose more than 1 °C in the last ten, go on, every 10 minutes, until it does not, two hours at most.
      Then once, quickly, the motor's own case. **Stop at once** if the floor passes 50 °C or anything smells.
    - *Put back.* `M84`, power off, adapter unplugged, the lift's motor back in `ZAM`, power on, `FIRMWARE_RESTART` (it also puts the lift's own current and the idle time back).
54. **The mast loop** (findings T-0406, T-0422, T-0445). The lift's cables and the air tube hang in a small chain that stands free, as a narrow arch, beside the lift: the only part of the wiring that nothing guides.
    - *The chain in your hand* (S-083), before anything goes in, by the calipers: a link's outside, height × width (10 × 13 mm expected), and ten links' length ÷ 10, the pitch (16.7 expected). Take it down to 13 links; from the pin of
      one end link to the pin of the other, laid straight: **180.5 to 188 mm** `[derived from CAD: finding T-0445, 183.7 drawn and the room its foot has either way]`. Shorter, and it is pulled tight with the lift up; longer, and its bend meets the end cap.
    - *Fill it.* One wire of the motor cable S-064 (the reach motor's) by the calipers: **1.45 mm or less** leaves the ten per cent of play its maker asks for, 1.51 only five `[derived: ICD-02 section 4]`. Press the tube S-011 first, then the cable's four wires and three pairs
      of S-068 side by side, not twisted, through the slits into all 13 links (guide step 16.4). Use the machine's own: motor cable as bought, and the pairs `W11`, `W12` (1,900 mm) and `W13` (2,150 mm) cut as the guide's step 0.1 says, so that they go into the machine afterwards. Did all go in? Do they slide when you bend the chain? Did a slit tear a wire's skin?
    - *Tie it.* The reach motor mount (P-029) on the root block's right side, its tongue down; the loop's foot (P-035) on the post of the rig's foot. Its plate then stands **30 mm** from the tongue, in line with it, as in the machine: look that it does. With the lift at its lowest the tongue's lower end is
      about 9 mm **below** the level of the foot's mouth, and with the lift at the top about 132 mm above `[derived: ICD-02 section 4]`. Two cable ties (S-076) at each end, as guide steps 16.5 and 16.9. Lead the cables up **in front of** the chain to the carriage, not behind the mount (steps 16.6 and 16.8).
    - *Run it.* The lift by hand first, end to end. Then shuttle and pockets off the deck, and the full stroke at 10 mm/s five times, `python3 lanes/fw/pick_cycles.py --strokes 5 --speed 10`, then **500 times** at 50 mm/s and 300 mm/s² (about 50 minutes):
      `python3 lanes/fw/pick_cycles.py --strokes 500 --speed 50`. At the end it says how far off the lift came home.
      Watch the first ten and the last ten; film one. Does the arch stand upright through the stroke, or lean, and to which side? What does it touch: the carriage, the lift screw, the column, itself? Do the ties hold, or has an end link slid or turned? Is the tube
      kinked anywhere? Does step 4's cup-blocked reading still come up at the top and at the bottom?
55. **Stop with a card in the air** (finding T-0352). Pick a card and start a slow move up (`G1 Z… F300`). While it moves, from another terminal: `curl -s -X POST http://127.0.0.1:7125/printer/emergency_stop`, which is what the app's **Stop now** sends. **The motor and the
    pump must stop at once and the card must fall.** Three times; restart with `FIRMWARE_RESTART` and `HOME` after each. The rig has no track and no reach, so the machine's service cannot home it and the app's own button cannot be tried here.
    **On the first build, a later visit:** the same with the app. File a few cards, hold Stop now for a second while the head carries one along the track: track, lift, reach and pump stop at once, the card falls, and the app says so. Then answer its questions:
    does it restart, home, and count the card as missing? Do it with the lids on, once, over the bottom level and once over the top.
56. **How well plastic grips the kit's plate** (finding T-0372). Lay a small printed piece, flat side down, on the lift kit's anodized plate, and raise one end of the plate slowly until the piece slides. Measure the height of the raised end and
    the plate's length: height ÷ length is the sine of the angle, **0.174** at 10°. Three times, from three places.
57. **How deep the reach motor's screw holes are** (finding T-0372). With the calipers' rod, the depth of each of the four holes in the motor's face: 4.0 mm by the sheet. The motor is the machine's own; if it is not here yet, do this at step 11.10 of the assembly guide.

Added by T-0525 (the "held cart"):

58. **A pile off its middle: does the card hang where it was picked, or does the cup drag the pile?** (findings T-0493, T-0494.) When something holds the machine's cart, its track motor loses whole pole pairs, 1.25 mm each `[derived]`, and says nothing. From then on
    every card is picked that far off its middle. The design counts on the pile lying still: the card then hangs just as far off the cup the other way, so it still goes into its next pocket, and nobody notices.
    This rig has no track, so no cart can be held here. The spacers of step 22 stand in for one: 1.0 and 1.5 mm lie either side of one pole pair, 2.5 mm is two. **Do it straight after step 22**, while they are out.
    - *Set up.* 20 cards in the **second** pocket, the one the spacers move. Take the first pocket and its front spacer out and tape paper to the shuttle's floor there, as in step 21 on the other side. No spacer yet.
    - *Each pick.* Push the whole pile against the wall on the side **toward which the spacers move the pocket**: the same wall every time, also without a spacer. That leaves it about 1.4 mm to be dragged `[derived from assumed: ICD-01 section 1]`.
      Pick the top card, slide, lower to 2 mm above the paper, vent, lift. Trace two corners of the card, then put it back. Before the next push, look at the wall: does the pile still touch it, or is there a gap? Measure a gap with the ruler.
    - *How many.* Ten picks without a spacer, then ten each with 1.0, 1.5 and 2.5 mm, shifted across the card's short side: that is the way the cart runs.
    - *Read.* The average place of each ten marks against the ten without a spacer: how far it moved, and which way.
    - **The card hangs where it was picked**: the marks moved the way the pocket did, by the spacer's size within 0.3 mm `[assumed]`, and the pile kept to its wall. Then the simulated machine is right and a stall stays quiet: only a search for it finds it.
    - **The cup dragged the pile**: the marks moved clearly less and a gap opened. Then every card after a stall is set down off its pocket's middle, and a stall of two pole pairs jams nearly every filing (finding T-0420).
    - *What it settles.* How often the machine looks for a stall on its own: `HOME_EVERY`, 100 cards, in `software/service/pickplace.py`, and `_TRACK.look_every`, every 5th level change, in `simulation/klipper/config/machine.cfg` (`variable_look_every`), both `[assumed]`.
      Hangs: both stay until step 4.3 of B-007 shows how often a cart really stalls. Dragged: `sim` takes the hang out of the twin (`Twin.hang_mm`) and runs `simulation/e2e/stall_study.py` again, and `app` and `fw` set the two from its tables.

## Stage 2: record

| ID | Measurement | Pass mark | Result |
| --- | --- | --- | --- |
| TH-H2 | Step 11: standard deviation of 50 touch heights at 5 mm/s, cup empty; with one card on the cup (mm) | ≤ 0.030 mm each. 0.030 to 0.050 mm: passes only if every touch is a three-sample touch and the firmware accepts one at that noise (since T-0137 it refuses 0.7 % of them at 0.050 mm, `[derived from assumed]`). Above 0.050 mm: fail | |
| — | Step 11: standard deviation at 10 mm/s and at 20 mm/s, cup empty (mm) | record only: the fastest that meets TH-H2 becomes the touch speed | |
| TH-H5 | Step 11b: standard deviation of 30 touches on each lead-in slope (mm); difference of the two walls' means (mm); did the cup slide; long or short walls of P-005; was the outer post clear of the five cut cards, both times | ≤ 0.050 mm each: **0.050 mm is the line calibration rests on** (ICD-03 section 6 (b); finding T-0522: worst pocket 0.42 mm of 200 builds at 0.050, 0.46 at 0.070, against 0.5 `[computed from assumed: lanes/fw/calibration_sim.py]`). 0.050 to 0.070 mm: passes only if `lanes/fw/calibration_sim.py` at the measured sd and give leaves no pocket over 0.5 mm in 200 builds. Above 0.070 mm: fail. The difference is record only | |
| — | Step 12: largest distance between where a touch tripped and where it was expected (mm) | record only: how far the service's expectation is off. It no longer sets a firmware value (T-0137 removed `touch_margin`) | |
| TH-P1 | Doubles or drops **not flagged** by the sensor or the touch height (hand count against the log) | 0 in the 500 cycles and 0 in the 300 condition cycles (steps 14, 15) | |
| TH-P2 | Double picks, all, flagged or not | ≤ 10 in 500; ≤ 2 in each 100-cycle condition run | |
| TH-P3 | Picks that missed on the first try and succeeded on a retry | ≤ 25 in 500 | |
| TH-P4 | Picks still failing after three attempts | ≤ 1 in 500 | |
| TH-P5 | Cards dropped in transit | 0 in 800 | |
| TH-P6 | Cards that did not release on vent | 0 in 800 | |
| TH-P7 | Time from valve switch to grip threshold; time to vent (s, typical and worst) | typical ≤ 1.0 s each; worst ≤ 2.0 s. The typical figures replace the twin's 0.3 s waits (TH-T1) | |
| TH-T4 | Lift-rig cycle time, step 12: touch, grip, lift, lower, vent, lift (s). Typical less the pump, as step 12 works it out; the longest with `attempts` 1, pump and all | typical less the pump ≤ 9.5 s; worst ≤ 24 s | |
| TH-P8 | Card condition after steps 17 and 28: creases, edge damage, cup or post marks | none visible, against 10 untouched cards | |
| TH-P11 | Step 19: carriage sink with motors off at 0.8 kg: after 1 min, 10 min, after rapping (mm) | ≤ 0.5 mm in every case; 1.2 kg is record only | |
| TH-P12 | Step 20: travel after emergency stop (mm), and whether the carriage then holds | holds every time; travel is record only | |
| TH-P13 | Step 21: spread of 30 releases, across and along the card (max − min, mm) | ≤ 0.5 mm each way | |
| TH-P14 | Step 22: cards landing flat out of 20, at 1.0 / 1.5 / 2.0 / 2.5 mm, each direction | 20 of 20 at 2.0 mm and below, both directions; 2.5 mm is record only | |
| TH-H3 | Step 27: touch height with two cards on the cup minus with one, 20 pairs (mm) | between 0.20 and 0.40 mm in 20 of 20 | |
| TH-H4 | Step 29: spread of the ten averages after ten homes (max − min, mm); the average after the pushed-down home | ≤ 0.06 mm. 0.06 to 0.10 mm: passes only with the datum touch after every `HOME` (ICD-03 section 6 (a)). Above 0.10 mm: fail. The eleventh average inside the same spread | |
| TH-H6 | Step 29b (a) and (c): squashed clay at the lever and at the highest point, ten each (mm); the paper stack's thickness; lever bottomed?; Klipper's messages | every gap at least **the stack's thickness less 0.43 mm** (0.57 mm with a 1.00 mm stack; why: `lanes/qa/thresholds.md` TH-H6); the gap at the lever never below the stack's thickness less 0.55 mm; never "still triggered after retract" | |
| — | Step 29b (b) at 20 mm/s, past the 12 mm/s ceiling on purpose: the same gaps; (d): spread of ten averages at a 5 mm/s second approach against step 29's | record only: (d) decides the second approach speed | |
| TH-E1 | Step 30 (a) to (d) | (a), (b): ready by itself and `HOME` runs. (c): nothing moves, nothing warm. (d): outputs off | |
| TH-Y1 | Step 23: tray face position over 30 closings, 50 cards and 100 cards (mm) | every reading within ±0.7 mm of the first; within ±0.3 mm is the design target, noted | |
| TH-Y3 | Step 23: tray floor height over the same closings: the largest difference between any two (max − min, mm) | **at most 0.55 mm** (`SEAT_MM` in the service) | |
| TH-Y7 | Step 24: pull-out force at the lip (g) at 0, 50, 100 cards; pulls itself home from 2 mm, out of 10 | **pass mark being restated by `qa` for ADR-0016 Amendment 4** (proposed: 200 to 1,000 g; 10 of 10). The old marks (release under 150 g, pop at least 10 mm, 20 of 20 by the head) no longer apply | |
| TH-Y5 | Step 25: front-edge droop fully out with 100 cards (mm); shuts without lifting | under 1.5 mm; yes | |
| TH-Y2 | Step 31: sideways play when seated (mm) | within ±0.25 mm | |
| TH-Y4 | Step 31: how far out the tray is when the switch changes (mm), before and after the 50 pulls; the feeler it was set with | changes before 0.5 mm both times, set with the 0.15 mm feeler | |
| — | Step 31: did the filament find the bin's end, and pull the pair through; is the switch's case still at the back of its window after 50 pulls, without glue | record only: a case that creeps makes the guide's drop of glue (step 21.7) the rule, and a filament that sticks goes to `cad` | |
| TH-Y6 | Step 32: tally of 100 cycles from the tray; unflagged doubles or drops | 0 unflagged; ≤ 2 doubles; ≤ 5 first-try misses; 0 failing after three attempts; 0 dropped; 0 stuck | |
| — | Step 33: lodged card pressed once: seated / still lodged / worse, out of 20; the same with a held card set down on it | record only: it decides whether the service tries one press before calling you (ADR-0018) | |
| — | Step 34: fastest clean lift speed and acceleration (mm/s, mm/s²), 0.8 kg | record only: sets `max_z_velocity`, `max_z_accel` and `variable_f_z`, and with them TH-T1 on the twin | |
| TH-H7 | Step 37: ten from-above minus from-below differences and their mean (mm); the hand-push movement, three times (mm) | mean ≤ 0.23 mm, and each hand-push movement ≤ 0.23 mm | |
| TH-P16 | Step 38: posts fitted (set-back, mm); the lip's reading; each card's largest hang, ten flat and ten curled (mm); how far the bellows closed with a flat card (mm); for a curled card over the mark, its arch's height | **≤ 1.2 mm every card.** Over 1.2 and up to 1.5 mm: passes only on a machine whose calibration left every level's offset under 0.9 mm. Until that machine is calibrated, write "1.5, waits for the levels". Then read `level_cal` at `http://<the machine>/api/v1/calibration`: each `dz` under 0.9 passes; a `dz` of 0.9 was cut short and does not | |
| — | Step 39 (a): lowest clean lifting current at 1.1 kg, as Klipper printed it (A) | record only: `fw` sets `run_current` to twice it | |
| — | Step 39 (b): 50 mm/s and 300 mm/s² clean at 0.306 A? at 0.337 A? | record only: decides the lift's current with (a) (`fw` T-0201) | |
| TH-H8 | Step 39 (c): twice the scale's highest reading at a stall, 0.31 A, three times (kg); the fixed surface's average before and after (mm) | **≤ 5.8 kg (57 N)** every time; about 5.2 expected. At 63 N the lift plate yields, at 141 the cart plate; a stop at homing or touch speed adds 2 to 4 N `[derived from assumed: section_check.py blocks "T-0318", "T-0336" and "T-0358"]`. Over 5.8: the lift's current comes down (`elec`, `fw`), as step 39 (c) says. **5.2 to 5.8: passes, and `fw` sets `_CC.f_z` to 1800.** Averages within 0.06 mm | |
| — | After step 39 (c): the coupler's length against step 49's (mm); the lift screw turned by hand, power off | within 0.1 mm; smooth, no grinding `[assumed]`. A miss: `mech` (ADR-0016 Amendment 3 C8, "What the shaft and the coupler carry") | |
| — | Setup J: the meter at the free ends before the board (V, sign); what the card holds after flashing | **+24 V on red** before the ends go into the board (ADR-0019 decision 8); the card record only | |
| — | Setup L: the `board:` line `install.sh` printed; `software_version`; `mcu_version` | both versions `v0.14.0-0-gc9559fa`; the board line names `usb-Klipper_stm32g0b1xx_` | |
| — | Setup M: for HE0, FAN0, FAN1: + to supply − (off / on); across the contacts (off / on) (V) | + about 24 V in both states; across about 0 V off and 24 V on | |
| TH-R11 | Setup M, if the strips are on the board: `lit0.jpg` to `lit4.jpg` against `lit_steady.jpg` | as light, over the whole card, all five; darker: `vision` raises `LIGHTS_S` | |
| — | Setup N: which way the carriage went; whether `Z_DIR` was inverted | record only | |
| — | Setup O: `cover` open and joined, ten each; volts open; current closed; pull-up (V, mA, kΩ) | open and joined read differently ten times of ten; the pull-up is record only | |
| — | Setup P (a): `wall_end` lever free and held, ten each; plug pulled | `RELEASED` free and `PRESSED` held, ten times of ten; `PRESSED` with the plug pulled (finding T-0244) | |
| — | Setup P (b): the ten rounds' `PRESSES` counts; whether the 3.3 kΩ resistor was fitted | every round adds exactly 100 presses and 100 releases (ADR-0019 decision 9, `[assumed]` threshold) | |
| — | Step 40: rail slot opening at the end and 100 mm in; lip thickness; flat at the lip's edge; cavity across (mm); photo | record only: replaces the `[assumed]` slot 6.0, lip 1.8, edge 0.35 and cavity 11 mm in `lanes/mech/section_check.py` part 11, which `mech` re-runs (contact stress on the lip, the rail's room to move on the roller) | |
| TH-V2 | Step 43 (a), (b): for each of the eight reeds, the closing gap and the opening gap, three each and once turned over (mm) | every opening gap **≤ 14.6 mm** for reeds 1 to 5 (lids) and **≤ 15.7 mm** for 6 to 8 (back covers): then a cover lifted 15 mm is seen (ICD-02 section 6) `[derived from verified and assumed: python3 lanes/elec/scripts/cover_sensor.py]`. Above it: not a build fault; the gaps go to `elec`. Noted, not marked: ≤ 10.1 and ≤ 11.3 mm would show a 10 mm lift. Every closing gap at least the reed's seated stack (1.6 or 2.5 mm) | |
| TH-V2 | Step 43 (c): each reed at its seated stack (1.6 mm for 1 to 5, 2.5 mm for 6 to 8) with its magnet 1 mm off along and across, four ways | closed every time | |
| TH-V2 | Step 43 (d): "cover open" after a lift, ten times | within about 0.5 s every time | |
| TH-V2 | Step 44: loop resistance through eight reeds and four mated joints (Ω), highest after 20 mates of each joint; `cover` with each joint parted and each magnet lifted | **under 100 Ω** every reading; `PRESSED` for every part and lift, `RELEASED` when whole | |
| — | Step 45 (a): middle hole to each outer hole of the rear row, centre to centre; a wheel's diameter; (d) the clear gap between the rear wheels (mm) | each **19.95 to 23.5 mm**, and the gap **≥ 16.0 mm** `[derived from assumed: section_check.py block "T-0336", rows "stem beside the rear track wheels" and "rail left past the axle at the hard stop"]`. Gap 15.2 to 16.0: `mech` narrows the stem (`GR_X`) by half the shortfall, its nut's pocket allowing 0.4 a side (row "print beside the nut's pocket"). Under 15.2, or over 23.5 mm: `mech` settles the grip again. `cad` redraws; the bridge's print waits | |
| — | Step 45 (a): a wheel's thickness (mm); what it is made of | thickness **at most 11.6 mm**: over it the root block's M4 tips come within 1 mm of the lift's wheels (row "M4 x 10: its tip in front of the wheel", `lanes/mech/section_check.py`), and `mech` picks a shorter screw. The material is record only | |
| — | Step 45 (b): cart plate's thickness, three places; its side, both ways (mm) | thickness **2.9 to 3.05 mm**: the bridge's slot is 3.1 (`GR_SLOT`; 2.9 `[assumed]`). Outside: `mech` sets `GR_SLOT` to the reading + 0.1 and re-runs block "T-0336" (the plate bends as 1 ÷ thickness²); `cad` redraws. Side **65.0 to 66.0 mm** (rows "pads on the straight of the plate's edge" and, for the same plate on the lift, "T-0318 shelf to the plate's edge"). Under 65.0: `cad` moves the pads (`GR_PADS`) in; over 66.0: `mech` | |
| — | Step 45 (c): does an M5 pass the middle hole; its diameter; rear edge to its centre (mm); photo | **an M5 drops through, diameter ≤ 6.5 mm** (row "screw's head on the plate round its 5.1 hole"), **12.75 to 13.05 mm** from the edge: the screw's play in its two holes is 0.15 (`GR_SCREW`, `GR_EDGE`, `GR_HOLE`). Another distance, 12.65 on a plate 65.0 wide for one: `cad` moves the bridge's pads (`GR_EDGE`) by the difference; under 12.65 the ledge moves too (`LEDGE_Y0`, row "ledge over the plate's edge"). A wider hole: check it is the rear row; if it is, `mech`. No hole: one is drilled as step 45 says; write down where it ended up | |
| — | Step 45 (c): the two more holes of the middle row: there or not, diameter, centre hole to each (mm) | record only up to **12 mm** from the centre hole. The one on the rear side lies partly over the front of the bridge's stem: 10 mm expected takes 1.2 of the 36 mm² that bear there, 12 mm takes 10, and the print still holds `[derived from assumed: finding T-0539]`. Farther, or wider than 5.5 mm: the photo goes to `mech` | |
| — | Step 45 (d): gap from the bar's top face to the cart plate's underside (mm) | record only: 1.5 mm expected. Any other figure goes to `mech`, who moves `KIT_PLATE_Z` and re-runs rows "stem over the rail's saddles" (nothing to spare) and "screw's head under the bins"; `cad` redraws | |
| — | Step 45 (d): the cart plate's left edge over the table the bar lies on, underside and top (mm) | **21.2 to 21.8 and 24.2 to 24.8 mm**, that is within ±0.3 of where it is drawn `[derived from assumed: XH_PLATE_Z_TOL in lanes/mech/section_check.py, finding T-0373]`. Outside: the cart's home switch may miss the plate or rub on it; `mech` moves the switch's height and `cad` redraws `bin_tower_base` before it is printed | |
| — | Step 51: pressure under the pump-off reading after the lift from a bare tray floor, 20 times (kPa); tray lifted, shifted or clicked, of 20 | record only. **Under 10 kPa and the tray still, 20 of 20**, is what the service assumes `[assumed]`. A hold that lasts costs one more trip a load at the feed tray; at the retrieved tray an emptied tray would be asked about each time and its cards never checked out, and at the reject tray intake would wait. Then: `app`, or `cad` gives the tray's floor a rib the cup cannot seal on | |
| TH-E3 | Step 52: slowest "ready" and slowest "old word gone" of ten restarts, and of ten after a stop (s) | ready **≤ 30 s** every time (the service gives up at 120); old word gone **≤ 5 s** | |
| TH-E4 | Step 53: floor over the motor, and room, at 0, 10, 20 and 30 min and until it settles (°C); the motor's case; where the probe sat | the floor **at most 15 °C over the room** at 30 min and once settled. Over: `elec` lowers the hold current or `cad` prints that bin's floor in PETG | |
| — | Step 54: the chain's outside, pitch and 13 links pin to pin; the reach cable's wire (mm); did tube and ten wires go in, and slide | pin to pin **180.5 to 188 mm**, or `cad` moves the foot (P-035); the wire over 1.45 mm: `elec` leaves out the one wire ICD-02 section 4 names; the rest record only | |
| — | Step 54: the arch after 500 strokes: leans or stands; what it touched; ties and end links; tube; blocked-cup reading at the top and at the bottom | record only: a lean, a rub or a slid link goes to `cad` before P-029 and P-035 are printed for the machine | |
| — | Step 55: motor, pump and card at a stop with a card held, three times | motor and pump stop at once and the card falls, 3 of 3 (ICD-03 section 3 (c)) | |
| — | Step 55, **first build, a later visit**: the app's Stop now with a card held, top and bottom level | record only, and not needed for this request's status: until then it is shown on the twin and on Klipper's simulated board only (T-0352, T-0353) | |
| TH-P20 | Step 56: angle at which the printed piece slides on the plate, three times (°) | 10° or more, every time | |
| TH-P21 | Step 57: depth of the reach motor's four holes (mm) | each 2.2 mm or deeper; under 4.0, tell `mech` | |
| — | Step 58, the held cart's stand-in: how far the average mark moved against no spacer, and which way, at 1.0 / 1.5 / 2.5 mm; the largest gap between pile and wall at each (mm) | record only. Moved with the pocket by **the spacer's size ± 0.3 mm, no gap**: the card hangs where it was picked, and `HOME_EVERY` (50) and `_TRACK.look_every` (5) stay until B-007 step 4.3. Moved clearly less, with a gap: the cup drags the pile, and `sim`, `app` and `fw` set both numbers again (step 58) | |
| — | Curled, nearly empty and full runs: the same counts out of 100 each | as TH-P1 and TH-P2 above; the rest record only | |
| — | Pump noise and heat after the 500-cycle run | record only | |
| — | Comparison arm (step 16): the same counts out of 100 each | record only | |

What the marks stand for. The 500 cycles cannot prove the machine's error budgets: 0 unflagged in 800 shows a rate
below 0.37 %, against a target of 1 in 10,000 `[derived: thresholds.md section 8]`. Passing says "nothing is badly
wrong; build the MVP", and the MVP's own audited running is the evidence. TH-P2's 2 % of doubles is affordable only
if TH-H3 passes, because that is what lets the machine notice a double before it lets go. TH-P11 is why the lift
re-homes after its motor has been off, and TH-H4 is whether that re-homing can be trusted. TH-H6 is whether homing
can be trusted not to crush the switch or hit the bin above; TH-H7 and TH-P16 are the two terms of the lift's ±0.5 mm
budget at travel height that nothing else measures (`lanes/mech/lift_tolerance.py`). TH-H5 is whether
calibration by touch works on a sloped wall. TH-V2 is whether the machine can tell that a cover is off: the reed's
release is not published, and the model puts step 43's opening gap anywhere from about 6 to 16 mm under a lid's magnet and 7 to 18
under a back cover's, depending on how the reed's rating is read `[derived from verified and assumed: finding T-0288]`,
so it is the one row of this page the design may well miss, and missing it costs a moved magnet seat, not a rebuild. Steps 11, 12 and 34 and TH-P7 bring back the numbers that decide
whether 100 cards can be filed in 30 minutes (TH-T1): on the twin's clock they cannot with the limits as typed
into the configuration, and can with the two-speed touch (`lanes/qa/thresholds.md` section 3). TH-Y1 at ±0.7 mm leans
on TH-P14 passing at 2.0 mm.

What the result decides: all marks met → build the MVP on the suction head. **Roller feeder (ADR-0001 option D)** if,
after two rounds of post, lip and vacuum changes, a 500-cycle run still shows any of: (1) an unflagged double or
drop; (2) more than 10 doubles; (3) more than 5 picks failing after three attempts; (4) any card marked or damaged;
(5) touch repeatability worse than 0.050 mm standard deviation. Between a pass mark and a trigger (for example 3
picks failing after three attempts) the answer is rework of the head, not a change of concept.

## Results (Tyler fills in)

Date, numbers, photos if useful, anything that surprised you. Stage 1 and stage 2 separately.
