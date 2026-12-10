---
id: T-0194
title: Close the wiring design's open points: fuse part and curve, regulator terminals and stock, small-wire gauge, connector count
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0019-*.md, docs/interfaces/ICD-02-electrical.md, lanes/elec/findings/T-0194.md]
claimed_by: R-20261210-1748-worker-T-0194
---

## Goal

ADR-0019 (T-0087, merged partly met) says only what a datasheet or a seller's page supports, so bom can register its parts and cad can draw their seats.

## Context

- `docs/decisions/ADR-0019-*.md`, `lanes/elec/findings/T-0087.md`, ICD-02 section 8 (wires W01 to W23)
- Found on review, each to fix or answer: (1) the fuse rationale overstates: a 4 A blade fuse carries about 110 % indefinitely and takes minutes at 135 %, so between 4 and 5.6 A it does not reliably open before the adapter limits `[reviewer's recollection; read a fuse time-current curve]`; name the fuse part and say what the fuse does protect against. (2) The regulator's screw terminals are `[assumed]`, so its no-solder route is unverified; DigiKey showed 0 in stock at 17 weeks and no price was read: read the DDR-15G-5 datasheet and a second seller, or name the fallback. (3) "No 24 V wire thinner than 22 AWG" against the FAN0/FAN1 pigtails expected thinner than 24 AWG. (4) WAGO 221-412 count "about 15": the table gives 21 to 25; count it. (5) "Every other connection stays solder-free" is unchecked for the cover loop's reed sensors and the Adafruit 5467 contacts. (6) Lever connectors on the lift carriage in the NEMA 11 fallback break the rule "fixed ends or the cart only"; bought motor cables in the chains have no flex rating. (7) Not addressed: reversed polarity at the jack's screw terminals; whether FAN1 must be full on or off into a DC-DC; whether 0.07 mA at the tray contacts is below the D2F-01's minimum load. (8) Evidence tags that claim more than was read: Del City price and stock from a stored copy of unknown date, CAB-17261 from a copy dated 2026-10-27, DigiKey and SparkFun through a page summary, the RS switch from a search result's title; untagged: 16 mm knockout, 0.6 mm skin, 10 N, 10 min, 0.5 m USB
- Sites an agent session cannot read: fetch through a GitHub Actions job (`.github/workflows/elec-wiring.yml` already does this) and cite the run. W15 (the cover loop's wire and connector) follows T-0178 and T-0179: leave it to them and say so

## Acceptance criteria

- [ ] Each of the eight points is fixed in ADR-0019 or ICD-02, or answered in the finding with its evidence
- [ ] Every price and stock figure in ADR-0019 is tagged with the page and the date it was really read, or marked `[assumed]`
- [ ] `python3 meta/board.py validate` passes; new or changed parts are listed in the finding for bom (T-0102)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Choosing a pre-wired switch (proposed in bom's inbox); drawing seats (T-0183, T-0191); the cover sensor (T-0178)

Created by R-20261206-0922-synth (2026-12-06).

## Amendment (R-20261206-1016-synth, 2026-12-06)

- `lanes/elec/RECORD.md` line 46 (Summary) still says the builder never picks up a soldering iron; ADR-0019 has the switch wires soldered (C-439). Correct it here. RK-31 (`docs/risks.md`, T-0097) is this lane's: no task yet looks for a pre-wired switch the size of the D2F-01FL-D; say in the finding whether one exists or the guide accepts the soldered joints.

## Amendment (R-20261209-0523-synth, 2026-12-09)

- From T-0102: Adafruit 5467 (joint contacts, S-051) showed 2 in stock against 3 needed: name a second source. The motor-cable listing returned 404.
- From T-0143: the 24 V to 5 V converter is S-057 at TRC Electronics ($26.27, 304 in stock); ADR-0019 assumed its size and screw terminals: confirm both from the datasheet. The USB cable bought is 0.8 m where T-0052 said 0.5 m.

## Amendment (R-20261209-2207-synth, 2026-12-09)

- **From T-0169's review (#252), a ninth point:** the wall-end switch on `^!PA1` reads open with a broken wire, so a dead switch is found only by the cart stepping into the end cap. Decide the wiring so a broken wire reads pressed (normally closed, `^PA1`), put the row in ICD-02 section 2 first (`check_pins.py`'s rule) and tell fw (T-0223 holds the firmware side safe meanwhile) → `lanes/fw/findings/T-0169.md`.
