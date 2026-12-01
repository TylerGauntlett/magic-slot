# ADR-0013: Where the camera and the Pi sit

Status: Proposed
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
