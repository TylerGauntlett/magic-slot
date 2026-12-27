# ADR-0013: Where the camera and the Pi sit

Status: Proposed. **Amended 2026-12-09 (T-0088): the station is the twin's — the card is photographed held at travel
height over the floorless position 19 (by column: 7) in the input/output bin, the camera in bay 1 directly below, 112.8 mm
from the card. See "Amendment 1" at the end; where it differs from the text above, the amendment wins.**
**Amended 2026-12-11 (T-0269): the camera's mount and cable route as drawn — bosses 18.45 mm, not 15.5; the lens 6.15 mm
off the hole pattern; the cable on top of bay 1's floor to the slot, never under it. See "Amendment 2" at the end.**
Note 2026-12-22 (T-0283): Amendment 1's field at the card corrected to 150.0 × 84.3 mm (finding T-0237); the pixels per mm and every decision are unchanged.
Note 2026-12-11 (T-0227): pocket ids here are in the old row-by-row numbering; by column (ICD-01 section 2) 19 is 7, 20 is 8, 1 and 2 stay, feed tray 28 is 10. The decision is unchanged.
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
| Pi | In the plinth with its camera socket within reach of the camera's own cable: at most 190 mm of the 200 mm it comes with (ICD-02 section 3; was 150 mm, "the shorter of the two published stock lengths", T-0274) |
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

## Amendment 1 (T-0088, R-20261209-0438-worker, 2026-12-09): where the station is

This replaces the first draft of this amendment (pull request #195, not merged), which counted the bin's 3 mm floor
twice and so had every height 3 mm too high.

### Why this amendment

Three documents put the station in three places (`docs/interfaces/README.md`, conflict 4): this ADR in the plinth
in front of the input pocket; the twin and the demo under a floorless pocket in the input/output bin (`STATION_POCKETS
= (19, 1)`); ADR-0016 at the foot of the lift well. Since this ADR was written the input became a tray on the top
level (ADR-0015 addendum 2), the base filled up (T-0089: the Pi on a shelf in base 1, centre (60, 98); the track loop;
the trough behind y 128 that the lift motor sweeps), and the Pi's place was fixed by both flat cables (ICD-02
section 5). The decision below is checked against that machine.

### Decision

**The card is photographed held at travel height over position 19 (ICD-01 numbering; by column 7): column 0, rear row,
level 1, in the input/output bin. Position 19 has pocket walls and no floor. The camera sits in bay 1, the bottom-level
pocket directly below, looking up, its lens face at Z 30.0, 112.8 mm under the card. Neither position is a storage
pocket.** This is the layout the twin, the state machine and the demo already run on (ADR-0021 decision 3), so nothing
drawn or simulated moves, and the lift makes no extra move for the picture.

Heights are in cad's bin frame (ICD-01 section 2: Z 0 at the underside of the bottom bins). ICD-01 measures a pocket's
floor (3.0) and wall top (40.8) **from its bin's underside**, and level 1's underside is at Z 100.

| Check | Value | Tag | Result |
| --- | --- | --- | --- |
| Level 1's wall top | 100 + 40.8 = **Z 140.8** (bay 1's own wall top: Z 40.8; its floor: Z 0 to 3.0) | [derived] ICD-01 section 2; `params.POCKET_WALL_TOP_MM` [measured on the CAD solid, T-0057] | — |
| Card face at travel height over 19 | 140.8 + 2.0 clearance = **Z 142.8** | [derived from assumed] `params.CARD_CLEARANCE_MM` | — |
| Lens face | **Z 30.0**: where the demo draws the camera (centre Z 24.25, 11.5 mm deep). The board's back is at Z 18.5, on bosses 15.5 mm above bay 1's floor | [derived] `demo/components.json` "camera"; 11.5 mm [verified in ADR-0006] | — |
| **Working distance** | 142.8 − 30.0 = **112.8 mm** (ICD-06 says 110) | [derived] | ok: inside the lens's range (focuses from 100 mm [verified in ADR-0006]); see "Why 112.8" below |
| What the camera gets at 112.8 mm | field 150.0 × 84.3 mm (was 146.6 × 84.1, corrected by T-0283); about **30.7 pixels per mm** (31.5 at 110, 2.5 % fewer); focus about 8.9 dioptres (9.1 at 110) | [derived] field: 4608 × 2592 square pixels and the 41° vertical field, ICD-06 section 1 (T-0237); the rest ADR-0006's figures × 112.8 / 110 | ok: the card plus ADR-0006's 5 mm allowance (98.9 × 73.5) is inside the field |
| Height repeatability | lift within ±0.5 mm of the calibrated travel height (ICD-01 section 4, T-0094) against ±2.5 mm asked (ICD-06) | [derived from assumed] | ok |
| 125 mm clear below the card face | Z 17.8 to 142.8; the board's back at Z 18.5; bay 1's floor top at Z 3.0 | [derived] | ok |
| Whole card in view past 19's walls | 19's opening is 64.9 × 90.3 from Z 100 to Z 136.5, then the lead-in widens it by 2.5 mm a side up to Z 140.8. Seen from the lens, the narrow edge at Z 136.5 hides nothing within 34.4 mm (short side) and 47.8 mm (long side) of the axis at the card's height: the card may sit **2.6 mm off centre across and 3.4 mm along** before an edge is hidden | [derived] `cad/parts/pocket_study.py` `POCKET_W`, `POCKET_L`, `LEAD_IN` 2.5, `LEAD_ANGLE_DEG` 30 [assumed] | ok against 1.45 mm: the 0.75 mm placing budget (ICD-01 section 4) plus the 0.7 mm a card can lie off centre in the feed tray's pocket. **Not** ICD-06's ±5 mm: see Consequences |
| What surrounds the card in the picture | 19's four inner walls, and past the card's edge a sliver of the pick head at most 2.6 mm wide. The field never leaves the column: at level 1's underside (Z 100) it is 52.2 × 91.0 mm, so the long ends see 0.4 mm of bin underside a side | [derived] | ok; the walls' colour is the background (conflict 8) |
| Clear of the retriever | everything of the station stays below bay 1's wall top (Z 40.8): the cup's lip crosses level 0 at Z 43.1. The twin has no pocket 1 or 19 to address | [derived] ICD-01 section 4 | ok |
| Pi's camera cable, 150 mm (superseded: ICD-02 section 3 allows 190 mm of the 200 mm cable, T-0272) | Pi where T-0089 put it (centre (60, 98), top face Z −28, rotation 0; camera socket at (64.0, 81.5)): **120.3 / 133.4 / 146.5 mm** at routing factors 1.15 / 1.3 / 1.45 | [derived: `lanes/elec/scripts/pi_reach.py` `routed()`, run 2026-12-09; socket position verified there (T-0159), camera position as drawn]; `lanes/mech/base_layout.py` passes, 9 of 9 | ok, 3.5 mm spare at the worst factor |
| Cable route | out of bay 1 through a slot in the bin floor **in front of y 128** (bay 1's floor runs from y 100.35; the trough behind y 128 is swept by the lift motor, ADR-0027 Amendment 1), then down to the Pi's top face | [derived] | proposed to `cad` (T-0061) |

The first draft's figures were 120.3 → 119.8 and so on because T-0159 has since corrected the Pi's socket position by
1.5 mm; the conclusion is the same.

### Why 112.8 mm, and the two ways to get 110 back

The stack of level 1 puts the card 2.8 mm further from the drawn lens than ADR-0006's 110 mm. Three ways to deal
with it, all of which work:

| | **Chosen: photograph at travel height, focus at 112.8 mm** | Raise the camera 2.8 mm (lens face Z 32.8) | Lower the card 2.8 mm into 19's mouth (card face Z 140.0) |
| --- | --- | --- | --- |
| Working distance | 112.8 mm | 110.0 | 110.0 |
| Pixels per mm | 30.7 (−2.5 %) | 31.5 | 31.5 |
| Time per filed card | 0 | 0 | +0.39 s [derived: `movetime.move_s(dz=2.8)` × 2, `machine.cfg` limits `[assumed]`]: about 0.6 min per 100 cards |
| Camera cable at factor 1.45 | 146.5 mm, 3.5 spare | 149.0 mm, **1.0 spare** [derived: same script, camera 2.8 mm up]. It passes | 146.5 |
| What it touches | nothing drawn; the focus value stored at setup | the camera's bosses (not drawn in the wall yet), the demo's camera, `pi_reach.py`'s camera height | a lowering step in the firmware's `GOTO_STATION`, the twin and ICD-03; the card ends 0.8 mm inside the mouth and can meet the lead-in if it hangs off centre |
| To undo | store another focus value; or fit 2.8 mm taller bosses | reprint or shim the bosses | remove the step |

The first is chosen because it costs no time, no cable margin and no motion, and undoing it is a setting. Its price,
2.5 % of resolution, is small against the margin the pipeline has: recognition was developed on pictures at about
10.6 pixels per mm, a third of what the camera will give (`lanes/vision/RECORD.md`, decision 2). The focus is set
once per machine at setup in any case (ICD-06), so "112.8" is the number that setup will find, not a new adjustment.
If B-001 shows the standard lens needs exactly 110 mm, raise the camera; that fits the cable with 1.0 mm to spare.

### The lights: no glare-free spot exists under one pocket

ADR-0006's rule ("Lighting geometry"): a strip at offset `x` from the axis, `h` below a card at distance `d`, is seen
mirrored at `x · d / (d + h)` from the card's centre; to keep that point off the card plus its allowance (36.75 mm) the
strip must sit beyond `36.75 · (d + h) / d`, which is **more than 36.75 mm for any h**. Level 0's headroom (Z 40.8 to
100) is swept by the beam and head, so the lights must be inside bay 1 or inside 19's walls, and both openings reach
only 32.45 mm from the axis. So **every light this station can hold puts a mirror image of itself on a glossy card**:
strips centred 29.9 mm either side at Z 32 are seen about 15 mm from the card's centre [derived: 29.9 × 112.8 /
(112.8 + 110.8) = 15.1]. A diffuser softens that patch but does not move it. (`cad`'s T-0061 reached the same
result from the drawn stand: `photo_station.machine_fit()`.)

**Decided: keep the one-pocket station and take the glare out by polarisation, not by geometry** — polarising film
over the strips' diffuser and a linear polariser over the lens, turned 90° to each other, which removes a mirror
reflection wherever the strips are `[assumed]`: no source was looked up here, and two things are unknown until
B-001: how much light the two films cost (the exposure time), and how foil cards look through them. The strips are two
pieces centred **at most 29.9 mm either side of the axis** (5 mm strip, inside the 64.9 mm opening; the demo's ±31
overlaps the pocket's land by 1.05 mm), below Z 40.8. Film, exact strip height and exposure are `vision`'s to
specify and B-001 part A's to test.

**Fallback if B-001 fails it:** a station two pockets wide (19 and 20 floorless, the land between them removed, bays
1 and 2 below), which lets the strips sit 60 mm out as ADR-0006 drew them. It costs two more positions (storage
29 → 27 at the MVP) and moves the scratch pocket at 20.

### What it costs, against the other two places

| | **This amendment** | Foot of the lift well (ADR-0016) | Plinth under a floorless bottom pocket (this ADR as first written) |
| --- | --- | --- | --- |
| Positions used | 2 (19 and 1): **storage 17 / 29 / 41 at 2 / 3 / 4 columns**, as ICD-01 section 3 already counts | 0: storage 19 / 31 / 43 | 1 |
| Mean filing move, feed tray 28 to each of the 29 storage pockets, photo included | **15.56 s; the station adds 0.00 s of travel** (10.56 s of motion with or without it: it is on the travel rule's draw-back path) | 17.74 s (+2.18 s) rear row, 19.11 s front row | 18.33 s (+2.77 s) rear row, 19.65 s front row |
| Per 100 cards filed | +0 min on about 26 min | +3.6 to +5.9 min | +4.6 to +6.8 min |
| Pi's 150 mm camera cable, Pi where T-0089 put it | reaches (146.5 mm worst) | fails at factor 1.45 (about 161 mm front row, 163 rear, first draft's run; card height there `[assumed]`) | the camera's view runs through the Pi shelf (x 17.5 to 102.5, y 70 to 126) |
| Other | nothing drawn moves | the rail and cart sit under the well's rear row; the tower base holds the jack and cord entry; the tower is 114 mm inside, under the lights' 130 | 125 mm below a bottom card reaches past the base floor (Z −70) unless the card is held 55 mm up |

Times are the twin's clock [derived: `simulation/twin/movetime.py` `card_move_s`, stacks 15 mm, `machine.cfg` limits,
all `[assumed]`; the first column re-run 2026-12-09, the other two from the first draft and reproduced by its
reviewer]. The picture itself (settle, capture, identify: 5.0 s `[assumed]`) is the same everywhere and is in every
figure.

### Consequences of the amendment

- `docs/interfaces/README.md` conflict 4 closes on the twin's layout; ICD-01 section 3's "position not settled" goes.
- **ICD-06 section 1** (`vision`): lens to card 112.8 mm, field 150.0 × 84.3, about 30.7 pixels per mm, focus about
  8.9; "where the station is" = this amendment; the lights row becomes strips within ±29.9 mm, below bay 1's wall
  top, crossed polarisers. **Card position: ±5 mm cannot be shown through a 64.9 mm opening**; what the station gives
  is the whole card when it is within 2.6 mm (across) and 3.4 mm (along) of centre.
- `sim` / `demo`: no change to the twin (the picture is taken at travel height, as now). The demo's camera stays; its
  strips move in to ±29.9 mm; the notes lose "replaced_by T-0088" and gain the 112.8.
- `cad` (T-0061): position 19 with walls and no floor; in bay 1, four camera bosses 15.5 mm tall (lens face Z 30.0),
  two strip seats below Z 40.8, a cable slot in the floor in front of y 128. 19's inner walls are what the camera
  sees round the card: mid-grey, not black (T-0058).
- `fw`: `GOTO_STATION` is column 0's X, the rear row, level 1's travel height. No lowering.
- Fallback B (camera on the carriage) is unchanged and still the answer if Tyler wants every moved card re-read.

## Amendment 2 (T-0269, R-20261211-1115-worker-T-0269, 2026-12-11): the camera's mount and cable as drawn

Amendment 1 stands; its rows are history and are not edited. Where this differs from Amendment 1, this wins.

### Why

T-0217 drew the station into bin00 (`cad/parts/photo_station.py` `bay_furniture()`, `cad/parts/bin_shell.py`
`build_shell_cam()`) from the camera maker's mechanical drawing RP-008153, which Amendment 1 had not read. Two of
Amendment 1's figures came from the product brief's 11.5 mm depth, and the cable was drawn somewhere Amendment 1 said it
must not go.

### Decision

| What | Amendment 1 | As drawn (this amendment) | Tag |
| --- | --- | --- | --- |
| Camera depth | 11.5 mm board back to lens face (brief) | **8.55 mm**: 11.3 lens tip to the socket's back, less the 2.75 mm socket standing behind the board | [verified: https://pip-assets.raspberrypi.com/categories/1207-design-files/documents/RP-008153-DS-1-camera-module-3-standard-mechanical-drawing.pdf, 2026-12-11] |
| Bosses, from bay 1's floor top (Z 3.0) | 15.5 mm | **18.45 mm**, four, under the board's four 2.2 mm holes (12.5 × 21.0 mm pattern), four M2 × 10 machine screws F-008 into 1.7 mm pilots (T-0478; was "M2 self-tapping") | [derived] 30.0 − 8.55 − 3.0 |
| Board's back | Z 18.5 | **Z 21.45**; the cable socket's back, the camera's lowest point, at **Z 18.7** (socket 2.75 deep, 5.71 wide, 19.61 long along the board's 25 mm edge) | [verified: RP-008153, 2026-12-11] socket; Z [derived] |
| Lens face | Z 30.0, 112.8 mm under the card | **unchanged**: Z 30.0, 112.8 mm | [derived] Amendment 1 |
| Lens axis on the board | on the hole pattern's centre (not stated) | **6.15 mm off the hole pattern's centre, toward the socket's edge (+x)**; the lens axis is on bay 1's centre, the holes are not | [verified: RP-008153] 14.4 from the far edge, hole rows at 2.0 and 14.5 |
| 125 mm clear below the card face | Z 17.8 to 142.8; board's back at Z 18.5 | Z 17.8 to 142.8; the camera's lowest point (the socket) at Z 18.7, **0.9 mm** inside | [derived]; asserted in `photo_station.checks()` |
| Cable route (superseded by Amendment 3) | through a slot in the bin floor in front of y 128 | **On top of bay 1's floor, never in or under it.** From the socket at the board's +x edge the 16 mm cable drops beside the board, folds flat onto the floor and runs forward in a 20 mm lane between a 1.2 × 1.5 mm guide rib and the strip rail's inner face, then goes down through the bin's one slot, `CAM_SLOT` (x 38 to 62, **y 115 to 118**), into the base. Socket to the slot's underside: about 56 mm | [derived] `photo_station.cable_route()`; the fold into 1.5 mm of height and the tape holding it flat [assumed] until B-001 |
| Why on top | — | The cart plate passes 2 mm under bin00 (z −8 to −2) from y **133.45** back (`retriever_envelope.CART`). T-0217 had the cable drop through the floor at y 135.5 to 155.5 into an open groove under it, above the cart. Bay 1 itself is under position 7, which the retriever never enters, so nothing moves inside the bay | [derived]; the check that ran in every build of `bin_shell_cam` read a written line, not the solid, so it did not see a slot or groove cut in the floor; since T-0274 `_camera_cable.check()` reads the bin as built and the drawn cable (Amendment 3) |

### Consequences

- `vision`: ICD-06 section 1 now states the bosses, the board's place, the socket's Z and the strip seat's 29.7 to
  29.95 mm range as drawn. Nothing optical changes: the lens is where Amendment 1 put it.
- `bench` (B-001): the stand (P-001) keeps its own cable groove under its floor so it stands flat on the bench; it has
  no cart under it. Its bosses are 18.45 mm.
- `elec` (ICD-02 section 5, `lanes/elec/scripts/pi_reach.py`, T-0272): the cable's way to the Pi is the route above plus
  the base's own run from the slot to the Pi's socket; about 56 mm in the bay, against the 190 mm of ICD-02 section 3 (this said 150).
- `cad`: `bin_shell_cam` and its lock entry change (a rib added, the floor slot and groove gone); the stand does not.

## Amendment 3 (T-0274, R-20261222-0603-worker-T-0274, 2026-12-22): the camera's cable as a drawn part

This replaces Amendment 2's "Cable route" row. Its rule stands: nothing of the cable is in or under bay 1's floor behind y 128.

### Why

Amendment 2's route was a line on paper. Drawn as a 16 mm ribbon it fails twice:

- A flat cable turns in its own plane only by a 45° fold, which takes a flat 16 × 16 mm square. The route dropped beside the
  board and ran 4.5 mm across before turning: there is no square there.
- The cable's contacts are on **opposite faces at its two ends** [verified: https://pip-assets.raspberrypi.com/categories/786-raspberry-pi-camera-module-3/documents/RP-008146-DS-1-standard-camera-cable-200mm-reference-drawing.pdf, 2026-12-22],
  and every fold turns it over. The version that does fit on the floor (curled back under the board, then folded) brings
  the contacts to the Pi's socket facing the USB end. They must face the HDMI side [verified: https://github.com/chapas/documentation/blob/master/usage/camera/README.md, 2026-12-22, a copy of the maker's guide; the same in https://picamera.readthedocs.io/en/latest/quickstart.html].

### Decision

| What | As drawn | Tag |
| --- | --- | --- |
| Route | Straight out of the camera's socket at Z 20.1, folded forward 3.0 mm out, over bay 1's floor at that height to `CAM_SLOT`, straight down through it, forward under bin00 at Z −10 over the Pi, folded toward +x, down into the Pi's socket at Z −38 | [derived] `cad/parts/_camera_cable.py` |
| `CAM_SLOT` | x **41.5 to 65.5** (was 38 to 62), y 115 to 118 unchanged | [derived]; 24 × 3 mm for the cable and the strips' two leads [assumed] |
| The +x strip rail | Its foot is set back 3.3 mm for the cable's edge, from the floor to Z 22.7 to 26 (a 45° ceiling, no support). Channel and lip unchanged. Amendment 2's guide rib is gone | [assumed design value] `photo_station.RAIL_RECESS` |
| Bends | Every bend 4 mm radius or more | [assumed] until B-001: the maker says only "don't bend it at a sharp angle" [verified: https://www.raspberrypi.com/quickstart/raspberry-pi-camera-module-3/, 2026-12-22]; 4 mm is Molex's figure for a like cable (ICD-02 section 5) |
| Folds | Two, 45°, **their own case**: pressed flat once at assembly, never opened, not within 2.8 mm of a socket (the stiff end). There is no room for a 4 mm roll instead of either | [assumed] until B-001 |
| Length used | **149 mm** of 200 with both ends plugged in; about 51 mm is spare and lies in a loose loop in base 1 | [derived from assumed] `_camera_cable.length()` |

### Consequences

- `bin00` as built and the drawn cable are checked in every build (`_camera_cable.check()`): the floor whole behind y 128, the cable in
  no printed part and in no retriever sweep, contacts the right way round, folds clear of the stiff ends.
- The orientation at each socket is read from guides, not tried: B-001 tries it. If it is wrong, the curled route is the
  fallback, and it needs no other part.
- `vision`: the pale ribbon now hangs about 17 mm over the bay's floor, not on it, over the same area.
