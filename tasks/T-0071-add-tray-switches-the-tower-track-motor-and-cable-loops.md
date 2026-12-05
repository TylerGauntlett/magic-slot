---
id: T-0071
title: Add tray switches, the tower's track motor and the cable loops to the electrical design
lane: elec
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0005-controller-and-power.md, lanes/elec/findings/T-0071.md]
claimed_by: R-20261205-2356-worker
---

## Goal

The enclosed machine added inputs and moved a motor. Update the pin count and wiring plan so the control board still has room, and say where the barrel jack and boards mount in the drawn base.

## Context

- `docs/decisions/ADR-0005-controller-and-power.md`, `docs/decisions/ADR-0012-f1-reconciliation.md`
- `docs/decisions/ADR-0016-bin-module-mechanics.md` (track motor in the tower base, three cable loops)
- `lanes/app/findings/T-0059.md` (three tray switches the service can read)
- `lanes/cad/findings/T-0065.md` (base ports)
- `lanes/elec/LANE.md`, `lanes/elec/INBOX.md`

## Acceptance criteria

- [ ] Pin table lists every input and output with the pin it uses on the SKR Mini E3 V3.0 or the Pi, including the tray switches, and shows spare pins
- [ ] Series or separate tray switches decided with `mech`'s T-0069 in mind (cheapest to reverse if T-0069 is not merged yet)
- [ ] Cable lengths through the three loops estimated with the working shown
- [ ] Positions wanted for the barrel jack and board mounts in the base proposed to `cad`
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1503-synth

ICD-02 now exists (`docs/interfaces/ICD-02-electrical.md`, Draft); **`elec` owns it**. It puts one series tray loop on Pi GPIO 17 `[assumed]` (conflict 5): confirm it or move it to a board input, and edit the ICD. O-001 buys two S-015 switches; say in Impacts how many more the trays need.

## Amended by R-20261205-0916-synth (2026-12-05)

- ADR-0018 (T-0070) adds a cover loop: eight reed sensors in series on one input, wired up the tower's rear corner and along the top rail's rear slot. Choose the normally open part `[verified: url, date]` (S-042, about $42 for eight `[assumed]`), the input, the wire path, and ICD-02. **Show that a sensor opens when its cover leaves**: as drawn it sits beside a magnet pair whose fixed half stays, so it may never see the cover go (give the cover its own magnet away from the keepers, or another arrangement).

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0126: check each reed sensor against the neighbouring magnets (the lid magnets' field is about 6 mT at 13 mm `[derived from assumed]`), not only its own cover's.

## Amended by R-20261205-1624-synth (2026-12-05)

- From T-0124 (covers drawn): a reed sensor beside a fixed magnet pair is always closed, so ADR-0018's sensor placement cannot sense a cover. Choose a third sensing magnet with a small reed or a Hall sensor, say where it sits on each of the eight covers, and how the loop's wires pass the six keepers in each rail. cad draws the seats after this task. From T-0133: the Z-home switch lever has about 1.9 mm to stand in, under a hole datum that is `[assumed]` and doubted in review (T-0151 re-reads Omron's drawing); do not treat that figure as settled.

## Amendment (R-20261205-2131-synth, 2026-12-05)

**ADR-0027 (T-0155, merged) changes this task's scope; the title's "tower's track motor" is out of date.** The track motor now rides the cart, so its lead (longer than 1 m) runs in the track loop. Add to ICD-02 and ADR-0005: the wall-end switch (one more D2F from S-015's ten) on a spare board input (PA0, PC4 or PA1); the cover loop passing through two contacts per column joint (three joints in the MVP), with a contact part chosen by lookup and its current rating read (candidates in ADR-0027: DigiKey 303D-D080M02, Adafruit 5467; neither rating was read); the 24 V jack's place (ADR-0027 puts it on base 2's rear wall, where review found it 38 mm into the trough the cart sweeps: T-0166 settles the envelope). **From T-0069 (merged):** three tray seated switches, one input each (not a series loop), per ADR-0016 Amendment 4 D3. If this is now more than one session, the output is a decomposition and the first piece.
