# ADR-0013: Where the camera and the Pi sit

Status: Proposed. **Amended 2026-12-06 (T-0088): the station is the twin's — the card is photographed over the
floorless position 19 (by column: 7) in the input/output bin, the camera in bay 1 directly below. See "Amendment 1" at
the end; where it differs from the text above, the amendment wins.**
Lanes affected: elec, mech, vision, cad, fw, app, sim, bom, qa
Tier: **headline**. This proposes decision 2 of `lanes/elec/RECORD.md` ("Where electronics live") and changes
what two other records will say: where the camera is (vision record, decision 1) and what the wall and plinth
must leave room for (mech record, decision 3). The synthesizer may merge it as the lanes' proposal; it is settled
only when Tyler approves those records at G1.

Run: R-20261201-2101-worker (T-0053). All lookups made 2026-12-01. Prices are single-unit list prices before
shipping and tax.

## Decision in one paragraph

**Fix the camera in a photo station in the plinth, looking up through the wall, directly in front of the input
pocket. The Pi sits in the plinth beside it on the camera's stock cable.** Nothing electronic rides on the
picker except motors and switches. A card lifted from the input pocket passes over the station as the arm
draws back, stops for the picture, and carries on, so filing a card costs no extra travel. The price is two
pocket positions and the loss of a free look at every card moved later. **Fallback: camera on the lift carriage,
connected through a CSI-to-HDMI extender pair**, if the station cannot be fitted or Tyler wants every moved card
re-identified.

## Context

- ADR-0006 needs the lens 110 mm below the card face, about 125 mm of clear dark height with board and mount,
  and about 130 mm of width for two light strips `[derived in ADR-0006]`.
- ADR-0003 gives 56.5 mm of headroom above a full stack and a 90 mm level pitch `[assumed there]`, and assumed
  the camera rides the lift carriage.
- The camera's own cable is 150 to 200 mm `[verified in ADR-0006]`. From a Pi in the plinth to the lift
  carriage, the moving run is 300 + 774 + 306 = 1,380 mm `[derived from the segment table in ADR-0002]`.
- Tyler's priority is intake speed (`human/INBOX.md`, 2026-12-01). The builder is a novice (R11).
- ADR-0002 keeps pump, valve and vacuum sensor in the plinth, and the sensor is read by the Pi's I2C pins
  (finding T-0015; ADR-0012, in review). A Pi that moves takes that wiring with it.

## Options

Speeds used for the time column are the firmware skeleton's placeholders: 200 mm/s on the track and 50 mm/s on
the reach `[assumed, finding T-0015]`. One picture is taken as 2 s, B-001's provisional threshold `[assumed]`.

| | A. Camera on the lift carriage, 2 m flat cable | B. Camera on the lift carriage, CSI-to-HDMI extender | C. Pi and camera both ride the picker | **D. Fixed photo station in the plinth** |
| --- | --- | --- | --- | --- |
| To buy | 2 m camera flat cable: $5.95, out of stock `[verified: https://www.adafruit.com/products/2144]`; £5.50, in stock `[verified: https://thepihut.com/collections/raspberry-pi-camera-cables/products/flex-cable-for-raspberry-pi-camera-or-display-2-meters]` | Arducam B0091 adapter pair: £13.70, in stock, states support for Camera Module 3 and up to 10 m `[verified: https://thepihut.com/products/raspberry-pi-camera-hdmi-cable-extension]`. HDMI cable not included; none looked up | Nothing new for the camera. The Pi's supply has a captive 1.5 m, 18 AWG lead `[verified: https://www.raspberrypi.com/products/type-c-power-supply/]` that would become a moving cable; $8.74 at one shop `[verified: https://www.adafruit.com/products/4298]` | Nothing new. Stock cable; a 200 mm spare is £1.30 `[verified in ADR-0006]` |
| Carriage height | About 125 mm of shrouded space hanging below the held card, 130 mm wide, riding the lift | Same as A, plus a 27.6 × 25 mm adapter board | Same as A if the camera is on the lift carriage | **None.** The carriage carries no camera, lights or shroud |
| Moving mass | Camera, two strips, shroud, mount: small, but bulky and on the lift `[assumed]` | Same plus adapter and HDMI plug | Same plus the Pi and its case on the track carriage `[mass not looked up]` | **None added.** ADR-0003's lift mass loses the camera |
| Cable flexing | A 1.4 m flat camera cable bends at every move in X and Z. Both sellers warn about noise at 2 m. Flex life is not stated anywhere read | A round HDMI cable bends at every move; no flex rating found; its plugs are a lever on a small board | Pi power, the USB link to the control board and four sensor wires all flex. The supply's lead is not sold as a moving cable | **No signal cable flexes.** The umbilical carries motor and switch wires and the vacuum tube only |
| Seconds per card move | +2 s for the picture, on any move, no extra travel | Same as A | Same as A | **Filing: +2 s, no extra travel**, when the station is in line with the input pocket. Any other card: not photographed unless sent to the station, about 7 s extra `[derived below]` |
| Other | Lights and shroud must stay dark and aligned while moving | The only option with a documented precedent in a card machine: Magic Sorter uses a camera extender (`docs/evidence-audit.md`, C-23) | The moving SD card, ports and network sit where the builder cannot easily reach them | The bench stand of B-001 is the station: what the bench measures is what the machine has |

Evidence on long camera cables, all read 2026-12-01:

- Adafruit, of its own 2 m cable: "2 meters is *really* long for this kind of camera protocol"; a noisy
  environment may corrupt images `[verified: https://www.adafruit.com/products/2144]`. The Pi Hut says the same
  and that the cable fits the Pi 4 but not the Pi 5 or Zero `[verified: The Pi Hut link above]`.
- A 3D-printer owner found the picture "unwatchable" on 0.9 m and 1.8 m flat cables near the heated-bed wiring
  until the cable was wrapped in foil tape `[verified: https://community.octoprint.org/t/easy-shielding-for-rpi-v2-long-ribbon/16415 — one user's report]`.
  Our cable would share an umbilical with three stepper motor cables.
- One guide puts reliable flat-cable length at about 20 cm, 70 cm with care
  `[verified: https://industrialmonitordirect.com/blogs/knowledgebase/extending-raspberry-pi-camera-ffc-cable-alternatives — unsourced "community reports"; weak]`.
- Nothing read gives a flex life for either cable type. That can only come from a bench test.

## Decision

**D, the fixed photo station, with B as the fallback.**

Why D:

1. It removes the one electrical risk nobody could verify (a long camera cable flexing next to motor cables)
   instead of testing whether we get away with it.
2. It resolves the height conflict outright. The 125 mm is found once, downward into the plinth, not on a
   carriage that must also pass through 56.5 mm of pocket headroom.
3. It costs intake nothing when the station sits in front of the input pocket, and intake is where Tyler asked
   for speed.
4. Everything the builder wires is stationary and in one box: Pi, camera, lights, control board, pump, valve,
   sensor. That is the easiest harness to describe in a guide (R11).
5. B-001's result carries straight over, because the station is the bench stand built into the plinth.

Why not the others: A relies on a cable its own sellers call marginal at that length. C moves the computer,
its power lead and the sensor wiring to save one camera cable. B is sound electrically and is kept as the
fallback, but it puts a 125 mm shroud on the lift and has an untested flexing cable of its own.

### What D costs

- **Two pocket positions.** The lights need about 130 mm across the card's short side; one pocket column is
  72 mm, two are 144 mm `[derived from ADR-0006 and ADR-0003's assumed pitch]`. The station therefore takes
  the front position of two neighbouring columns on the bottom level. Storage pockets on the 3 × 2 wall go
  from 31 to 29 `[derived]`, about 6 % of capacity. If B-001 finds a lighting layout that fits 72 mm, it is one.
- **Cards are identified at intake only.** The architecture lists "identify every card in transit" among the
  defences against a corrupted catalog. With a fixed station a card moved during a dig is not seen again unless
  the planner sends it past the station. That check costs about 7 s: a mean 288 mm each way on the track at
  200 mm/s (about 3 s), 48.5 mm out and back on the reach at 50 mm/s (about 2 s), and 2 s for the picture
  `[derived from assumed speeds]`. Stack-height detection (ADR-0002) stays the every-move check; the station
  is how a suspect pocket is re-verified.
- **The plinth must be deep enough under the station.** See the envelope.

### Envelope `mech` and `cad` must reserve

All derived from ADR-0006 and ADR-0003; the inputs are `[assumed]` until ICD-01 fixes them.

| Quantity | Value |
| --- | --- |
| Where | Bottom level, front row, two neighbouring columns; the **input pocket is the rear pocket of one of them** |
| Footprint, clear of pocket walls from the card plane down | 144 mm along the track (two 72 mm columns) × 97 mm front to back (one row) |
| Card position for the picture | Centred over the station at reach Y = 48.5 mm (the front-row pocket centre: 145.5 − 97), at one fixed lift height |
| Depth below the card face | 110 mm to the lens + about 15 mm for board and mount = **125 mm** (fallback lens: 60 + 15 = 75 mm) |
| Depth that falls below the bottom block | 125 mm minus the height of the card plane above the block's underside. With the card between 33.5 mm (top of a full stack) and 90 mm (block height), that is 35 to 92 mm of plinth depth `[derived]` |
| View cone to keep clear | 143 × 82 mm at the card, narrowing to the lens `[derived in ADR-0006]` |
| Lights | Two 100 mm strips, 60 mm either side of the lens axis, 40 mm below the card (ADR-0006) |
| Height of the card at the picture | The same lift height every time, within ±2.5 mm (ADR-0006). ADR-0003's loosest lift figure is ±2 mm, so the lift meets it |
| Pi | In the plinth with its camera socket within 150 mm of cable path from the camera (the shorter of the two published stock lengths) |
| Dark | Matte black inside; the held card and arm close the top only partly, so B-001 should record how much room light matters |

Track travel and the 2.0 m tube are unchanged: the station is inside the pocket span.

### Fallback B, and when to take it

Camera Module 3 with lights and shroud on the lift carriage under the retracted cup, joined to the Pi in the
plinth by the Arducam B0091 pair and an HDMI cable through the umbilical. Take it if any of these holds:

1. `mech` or `cad` cannot fit the station envelope into the bottom blocks and plinth.
2. Tyler wants every moved card re-identified, not only cards being filed.
3. Giving up two pocket positions is not acceptable and no narrower lighting layout passes B-001.

Before B could be relied on it needs a bench check that D does not: a few thousand bend cycles of the HDMI
cable at the umbilical's 40 mm radius with the camera running, and pictures taken with the motors moving.

## Consequences

- **`mech` record (T-0031)**: decision 3 gains the station envelope and loses two storage positions. Decision 2
  is unaffected; the lift carries no camera, so ADR-0003's 0.8 kg lift mass is now an upper bound. The reserved
  pockets are best grouped around the station: input behind it, reject and output nearby.
- **`vision` record (T-0035)**: ADR-0006's camera, lens, distance and lighting are unchanged. "On the lift
  carriage" becomes "in a fixed station". Identification happens at intake; later checks are deliberate.
- **`elec` record (T-0033)**: every board, the Pi, camera, lights, pump, valve and sensor live in the plinth.
  The moving harness is motor leads, endstop and cup-switch wires and one tube.
- **`fw`**: one named photo position (track X, reach Y = 48.5 mm, a fixed lift height) in ICD-03. Lights on only
  for the picture.
- **`app`**: on intake the sequence is pick, draw back to the station, stop, photograph, continue. The planner
  needs a "verify at station" move with a known cost, and re-verifying a suspect pocket runs through it.
- **`sim`**: the synthetic camera is stationary; the twin needs the photo position and the two lost pockets.
- **`cad`**: a station block (bottom-level block with two front positions open) and a camera, light and shroud
  mount in the plinth. B-001's card stand should be drawn as the same geometry.
- **`docs/ARCHITECTURE.md`** is not edited here. Its camera row ("Pi camera on the lift carriage") and the
  "identify every card in transit" mitigation change if Tyler approves this.

**Revisit if**: ICD-01 sets a pocket pitch or level height that changes the footprint or depth above; B-001
chooses the Wide lens (depth falls to 75 mm, lights move to 65 mm); B-002 shows doubles that only a camera on
the carriage would catch; any of the three fallback conditions holds.

## Amendment 1 (T-0088, R-20261206-0920-worker, 2026-12-06): where the station is

### Why this amendment

Three documents put the station in three places (`docs/interfaces/README.md`, conflict 4): this ADR in the plinth
in front of the input pocket; the twin and the demo under a floorless pocket in the input/output bin (`STATION_POCKETS
= (19, 1)`); ADR-0016 at the foot of the lift well. Since this ADR was written the input became a tray on the top
level (ADR-0015 addendum 2), the base filled up (T-0089: the Pi on a shelf in base 1 at (60, 98), the track loop and
the trough behind y 128 that the lift motor sweeps), and the Pi's place was fixed by both flat cables (ICD-02
section 5). The decision below is checked against that machine.

### Decision

**The card is photographed held over position 19 (ICD-01 numbering; by column 7): column 0, rear row, level 1, in
the input/output bin. Position 19 has pocket walls and no floor. The camera sits in bay 1, the bottom-level pocket
directly below, looking up. Neither is a storage pocket.** This is the layout the twin, the state machine and the demo
already run on (ADR-0021 decision 3), so nothing drawn or simulated moves.

All figures in cad's bin frame (ICD-01 section 2) and `[derived from assumed]` ICD-01 and twin values unless noted.

| Check | Value | Result |
| --- | --- | --- |
| Card at travel height over 19 | wall top 103 + 40.81 = 143.81; card face 2.0 above: **Z 145.81** | — |
| Lens face as drawn (`demo/components.json` camera, centre Z 24.25, 11.5 mm board) | **Z 30.0** | — |
| Working distance at travel height | 115.8 mm, 5.8 mm more than ICD-06's 110 | not used |
| **Photo height: the lift lowers the card 5.8 mm into 19's mouth**, card face **Z 140.0** | **110.0 mm**, as ICD-06 | **ok**: a lowered card is the first 5.8 mm of an ordinary place; the mouth captures 3.0 mm off centre against a ±0.75 mm placing budget (ICD-01 section 4) |
| Height repeatability | lift ±2 mm (ICD-01) against ±2.5 mm asked (ICD-06) | ok |
| 125 mm clear below the card face | Z 15.0 to 140.0; bay 1's floor at Z 3.0 | ok, 12 mm spare |
| View of the card | the card (63.5 × 88.9) over a 64.9 × 90.3 opening (19's walls, then its missing floor at Z 100 to 103): every line from the lens to the card stays inside that column | ok. The frame's margin beyond the card shows 19's walls: they are the background (conflict 8) |
| Clear of the retriever | camera, lights and mount stay below bay 1's wall tops (Z 43.81); the head and beam at level 0 pass above them; the twin already refuses to address 1 or 19 (`test_enclosed.py`) | ok |
| Pi's camera cable, 150 mm (ICD-02 section 5) | Pi as T-0089 placed it, rotation 0: 119.8 / 132.8 / **145.8 mm** at routing factors 1.15 / 1.3 / 1.45 | ok, 4.2 mm spare at the worst factor [derived: `lanes/elec/scripts/pi_reach.py` with T-0089's Pi; `lanes/mech/base_layout.py` passes, 9 of 9] |
| Cable route | the flat cable leaves bay 1 through a slot in the bin floor **in front of y 128** (the trough behind it is swept by the lift motor, ADR-0027 Amendment 1), then down to the Pi's top face | proposed to `cad` T-0061 |
| Raising the camera 5.8 mm instead of lowering the card | 151.0 mm at factor 1.45: **fails** the 150 mm cable (3 of 9 cases) | rejected |

**Why lower the card rather than refocus at 115.8 mm.** Every vision number (the 143 × 82 mm view, 10.6 px/mm in the
CI index run, the focus of about 9.1 dioptres) was derived at 110 mm. At 115.8 mm the picture keeps the card whole but
loses about 5 % of pixels per mm, and recognition is already short of its review target (53 % against 25 %,
`sync/DIGEST.md`). Lowering costs 0.56 s per filed card [derived: `simulation/twin/movetime.py` `move_s(dz=5.8)`
twice, machine.cfg limits]. Both are a single number to change later (judgment call in `lanes/elec/findings/T-0088.md`).

### The lights: no glare-free spot exists under one pocket

ADR-0006's rule (decision, "Lighting geometry"): a strip at offset `x`, `h` below a card at distance `d` is seen
reflected at `x · d / (d + h)` from the card's centre; to keep that point off the card plus allowance (36.75 mm) the
strip must sit beyond `36.75 · (d + h) / d`, which is **at least 36.75 mm for any h**. Every light under the station
shines through the 64.9 mm opening, at most 32.45 mm from the axis. So **any strip in bay 1 puts a mirror image of
itself on the card**: the drawn strips (31 mm either side at Z 32, which also overlaps the pocket's land by 1.05 mm)
are seen at about 15 mm from the card's centre [derived: 31 × 110 / (110 + 108)]. A diffuser alone softens that
patch but does not move it.

**Decided: keep the one-pocket station and make the light glare-proof by polarisation, not by geometry** —
polarising film over the strips' diffuser and a linear polariser over the lens, crossed, which removes the mirror
reflection wherever the strips are. That is `vision`'s to specify and B-001 part A's to test (glare is already on
its list). **Fallback if B-001 fails it:** a station two pockets wide (19 and its neighbour 20 floorless, the land
between them removed, bay 1 and 2 below), which lets the strips sit 60 mm out as ADR-0006 drew them; it costs two
more positions (storage 29 → 27 at the MVP) and moves the scratch pocket at 20.

### What it costs

| | This amendment | Foot of the lift well (ADR-0016) | Plinth under a floorless bottom pocket (this ADR as first written) |
| --- | --- | --- | --- |
| Positions used | 2 (19 and 1): **storage 17 / 29 / 41 at 2 / 3 / 4 columns**, as ICD-01 section 3 already counts | 0: storage 19 / 31 / 43 | 1 |
| Mean filing move, feed tray 28 to each of the 29 storage pockets, photo included | **15.56 s; the station adds 0.00 s of travel** (it is on the travel rule's draw-back path) **+ 0.56 s** for the lowering | 17.74 s (+2.18 s) rear row, 19.11 s front row | 18.33 s (+2.77 s) rear row, 19.65 s front row |
| Per 100 cards filed | +0.9 min on about 26 min | +3.6 to +5.9 min | +4.6 to +6.8 min |
| Pi's 150 mm camera cable, Pi where T-0089 put it | reaches (145.8 mm worst) | **fails** at factor 1.45 whichever way the Pi is turned (161.0 front row, 163.2 rear), and as drawn (rotation 0) already at 1.3 (161.0, 178.0); camera at X −37, lens face at Z −50, 110 below a card held at Z 60 `[assumed]` | the camera's cone runs through the Pi shelf (x 17.5 to 102.5, y 70 to 126) |
| Other | nothing drawn moves | the rail and cart sit under the well's rear row; the tower base holds the jack and cord entry; the lights' 60 mm reach the tower's outer wall | 125 mm below a bottom card reaches past the base floor (Z −70) unless the card is held 55 mm up |

Times are the twin's clock [derived: `simulation/twin/movetime.py` `card_move_s`, stacks 15 mm, from the machine.cfg
limits, which are `[assumed]`]; the photo itself (settle, capture, identify: 5.0 s) is the same everywhere and is
included in every column.

### Consequences of the amendment

- `docs/interfaces/README.md` conflict 4 can close on the twin's layout; ICD-01 section 3's "position not settled" goes.
- `sim`: the twin's photo step gains the 5.8 mm lowering (about 0.56 s); the demo's camera stays where drawn and its
  strips move in to at most 29.9 mm either side (inside the 64.9 mm mouth).
- `cad` (T-0061): position 19 with pocket walls and no floor; bay 1 with a camera mount putting the lens face at
  Z 30.0 and a cable slot in front of y 128.
- `fw`: the photo position is X of column 0, the rear row, level 1, lowered 5.8 mm below travel height.
- `vision`: crossed polarisers in ICD-06's lights row; conflict 8 (background) is 19's walls.
- Fallback B (camera on the carriage) is unchanged and still the answer if Tyler wants every moved card re-read.
