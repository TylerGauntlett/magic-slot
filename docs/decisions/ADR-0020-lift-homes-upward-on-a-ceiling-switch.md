# ADR-0020: The lift homes upward, on a switch that feels the ceiling

Status: Proposed. **Amended 2026-12-26 (T-0464): "the first raise is safe wherever the head was left" was false in four places. See
Amendment 1 at the end; where it differs from the text here, the amendment wins.**
Lanes affected: fw, mech, cad, elec, app, sim, qa, bom
Tier: **incremental** (inside decision 2 of `lanes/fw/RECORD.md`, the command set, and decision 2 of `lanes/mech/RECORD.md`, the axis drives). It moves
one switch that was already on the parts list and fixes the order of `HOME`. Nothing Tyler would see or pay for changes.

Run: R-20261204-1533-worker-fw (T-0072). It closes conflict 6 of `docs/interfaces/README.md`.

## Decision in one paragraph

**The lift's one home switch sits on top of the beam and faces up. `HOME` first raises the lift until that switch
trips on whatever is above it, then steps down 1.0 mm, homes the head along the beam, homes the track into the
well, and there raises the lift again until the switch trips on the top of the tower: that last trip is the lift's
zero.** No extra switch, no extra input, and the first raise is safe wherever the head was left, because the thing
it would have hit is the thing it measures.

## Context

- After a power cut the cup may be down inside a pocket and the lift may have sunk up to 0.5 mm
  `[assumed threshold: lanes/qa/thresholds.md TH-P11]`. The firmware knows no position at all (finding T-0015, gap 5).
- The head must rise before anything moves sideways (finding T-0059), but at travel height only **1.9 mm** is left
  between the beam and the bin above `[derived: ADR-0016]`, and the cup can be anywhere in the 41.3 mm below travel
  height `[derived: ADR-0016]`. A blind raise of a fixed distance either falls short or hits the bin above.
- ICD-03 section 4 fixed the order (lift, reach, track, lift's zero in the well) and left the means open. B-002's
  parts list had the lift's home switch "at the bottom of the lift" (S-027, the second S-015 switch); ICD-02 has it
  on the board's Z-STOP input with its position open.

## Options

| Option | For | Against |
| --- | --- | --- |
| **A. One upward switch on the beam; home upward (chosen)** | Works from any position with no knowledge of height. The switch and the input already exist. Zero is at the top, so adding a level changes one number (`position_min`) and no pocket height | The switch rides the lift, so its two wires flex in the mast loop (ICD-02 already counts them). Zero depends on the surface it meets at the top of the tower |
| B. Home switch at the bottom, plus a second upward switch | Zero on a fixed part of the mast | One more switch, one more input, and Klipper has no "move until this other switch" for an axis in its kinematics; it would need the spare-driver route (`[manual_stepper]`, finding T-0015) or two homing passes with a re-wired endstop |
| C. Home downward only | Simplest | Impossible with the cup in a pocket: the head cannot go down, and the reach cannot move until it is up |
| D. Feel the ceiling by motor stall (no switch) | No switch at all | A screw drive of 400 steps per mm pushes hard before a stall shows; it would jam the beam against the bin above on every home. Not tried |
| E. Trust the last known height | No motion | The lift may have sunk and the firmware has forgotten; this is the case being solved |

## Decision

1. **Switch.** The S-027 switch (an S-015 part) mounts on top of the beam, lever up, over the pocket area (not in
   the corridor, where nothing is above it). Wired normally closed to Z-STOP like the other home switches.
2. **Trip height.** It trips when the beam is **1.0 mm above travel height** `[assumed]`, so 0.9 mm of the 1.9 mm
   is left for the switch's own overtravel and for bins that do not stack perfectly. `test_macros.py` fails if the
   trip is ever set at or above the 1.9 mm.
3. **A stop in the tower.** In the well the switch needs something to meet at the height of the top level's
   ceiling. Preferably a tab on the tower shell or on the mast's top guide, **not the lift-off lid**, so that taking
   the lid off does not move the lift's zero. `mech` and `cad` choose.
4. **Order of `HOME`**, as written in `simulation/klipper/config/machine.cfg` `[homing_override]`:
   raise to the trip (slowly: 10 mm/s, then 2 mm/s) → down 1.0 mm → home Y toward the corridor → home X into the
   well → raise to the trip again → down 1.0 mm. Any `G28` runs the whole sequence.
5. **Frame.** Z is 0 at that trip and negative below it (ICD-01 already says "0 at the lift's home switch,
   increasing upward"). Travel height of level *L* in a wall of *N* levels is −1.0 − 100 × (*N* − 1 − *L*):
   −1.0 and −101.0 for the MVP. The lowest touch is at −142.3; `position_min` is −144.3 `[derived]`.

## Evidence

| Claim | Tag |
| --- | --- |
| The real Klipper (v0.14.0) accepts a Z axis that homes upward (`homing_positive_dir`, endstop at `position_max: 0`) and this `[homing_override]`, and runs `HOME` and a full filing cycle | [measured: CI job 145172076331, `sim-klipper`] |
| From 2,000 random power cuts (head down in any pocket, mid-cycle, either level, lift sunk up to 0.5 mm) `HOME` never moves sideways below travel height, never drives into a ceiling, and ends with the firmware's position equal to the real one | [measured: this session, `simulation/klipper/test_macros.py`] against our own model of the geometry |
| The old order (reach first, finding T-0015's sketch) makes the same model report a crash | [measured: same] |
| A switch repeats its trip point well enough for touch heights to be compared across a `HOME` | **not shown**; contact physics, B-002 stage 2 |

## Consequences

- **`mech`, `cad` (T-0068):** a seat for the switch on top of the beam inside the 15 mm band, with its lever
  reaching 1.0 mm above the band `[assumed]`; a stop in the tower (item 3); the underside of every bin and of the lid
  must be clear and flat along the line the switch travels, or it rubs. ICD-01's `Z_home` is now defined: the trip
  at the top of the tower.
- **`elec` (ICD-02):** Z-STOP's position is no longer open: on the beam, riding the lift. No new input.
- **`qa` (T-0090), `bom`:** B-002's S-027 line reads "at the bottom of the lift"; it is the same part at the top.
  B-002 stage 2 should measure how well this home repeats (ten homes, a touch on a fixed surface after each).
- **`app`:** every stored pocket height is relative to this zero. If the zero moves between two homes by more than
  a fraction of the 0.15 mm mismatch threshold, every pocket reads wrong by the same amount. A cheap guard is one
  touch on a fixed surface after each `HOME` and subtracting the difference; proposed, not decided here.
- **`sim`:** the twin and the blueprint do not show homing; nothing to change until they do.

## Revisit if

- B-002 stage 2 shows the home repeating worse than about 0.05 mm `[assumed]` even with a fixed stop: add the datum
  touch above, or take option B.
- The beam cannot carry a switch within the 15 mm band, or bins stack more than 0.9 mm out of pitch: option B.

## Amendment 1 (2026-12-26, T-0464): the places where nothing is over the switch

Run: R-20261226-0223-worker-T-0464. Tier: incremental. Nothing here is measured on hardware.

The decision above rests on one sentence: what the lift would hit is what the switch feels. That holds only where the ceiling over the
**lever** (20.8 mm to the tower side of the mast, Y_bin 178.8 to 181) is as low as the ceiling over the **beam**. The lever trips 1.0 mm over travel
height and the beam arrives at 1.9, so a ceiling over the lever that is more than 0.9 mm higher comes too late `[derived]`. `lanes/mech/home_raise.py` finds every
such stretch on the drawn wall, for 2, 3 and 4 columns and both levels, and `cad.yml` runs it. `[measured in CAD: home_raise.py]` for the places:

The table is the wall as it was drawn on 2026-12-26 before T-0465. **T-0465 has drawn items 1 and 2: the first two rows are gone, the last two are what the script finds now.**

| Place | Mast x | When the cart can be there | Decided |
| --- | --- | --- | --- |
| **Position 7's open floor**, bottom level | 24.3 to 91.5 | **Position 4 is served at x 36**, with the head down for seconds at a time | **A bridge** across the opening (item 1) |
| **The seams between bins**, bottom level | 234.5 to 239.0, and every 216 mm after that | Only a stop in mid-travel: no pocket column | **1.0 mm lead-ins** there instead of 4.7 (item 2) |
| **The crossing out of the tower**, bottom level | −32.5 to 24.3 (to 23.0 once the bridge is in) | Only a stop in mid-travel, on the way between the well and the first column | **Stays**; the push is small and the person slides the cart (item 3) |
| **The tower's seam**, top level | 20.7 to 20.8; 19.9 to 21.6 with every tolerance against us | Only a stop in mid-travel | **Stays**, nothing needed (item 4) |

In the well itself the beam has nothing over it on any level, and the switch trips on the stop at the top. At a pocket column a raise from any touch passes
travel height at the same x, so the table covers it.

1. **The bridge.** A strip of the input/output bin's floor stays across position 7's opening, **Y_bin 178.3 to 181.5, 3.0 mm thick, its underside in the
   floor's own**, from side to side, and the opening's two 4.7 mm lead-ins go: the lever then rides one flat floor. It costs no part, no wire and no time.
   What it takes from the photo station:
   - **The camera's view of the card: nothing.** Seen from the lens a centred card passes 4.0 mm in front of the bridge, and 1.8 mm with the card as far off as the
     pocket's walls let it be seen (3.4 mm) `[derived]`. The bridge does appear in the picture, as a bar across it 50.7 mm from the middle at the card's height,
     6.2 mm past the card's end (its top edge; its underside starts at 52.9 and 8.4). It costs no recognised card on drawn stand-ins, in any colour `[assumed: lanes/vision/BRIDGE-SWEEP.md]` (T-0468).
   - **Light: 1.9 % over the whole card, 17 % at the worst spot, all in the last 14 mm of one end** `[derived from assumed: strips as lines, no light off the walls]`.
   - **The falling card:** the opening in front of the bridge is 78.0 × 64.9 mm (was 90.3 × 64.9). A card dropped flat lands with its rear end on the bridge, tips, and
     slides into the bay front end first, or stays leaning there `[assumed, not tried]`. It comes out the way it went in, tilted 29° or more `[derived]`.
2. **The seams.** 4.7 mm is needed only where the lever comes out of an open gap: at the first column's left edge, out of the well. That edge belongs to the
   input/output bin, which is a print of its own. Every other bin edge gets the 1.0 mm that lids and struts have. Two of them and a gap of up to 1.0 mm make a notch no
   wider than the 3 mm lever, which then cannot rise into it. The lever also stops dropping in and out of every seam on every move along the bottom level.
3. **The crossing out of the tower.** The beam's root reaches 32.75 mm past the mast and the lever trails 20.8 mm behind it, so for 55 mm of track the root is
   under the first bin and the lever still in the open tower. Nothing fixed can stand there: the lift passes through that space on every level change. What happens if the machine is stopped right there and
   then homed: the lift rises 1.9 mm, meets the bin, and pushes until Klipper gives up after 1.5 times the axis's range, about 22 s: 216.45 mm at 10 mm/s `[measured: real Klipper v0.14.0 with a simulated board, simulation/klipper/live_track.py; the 1.5 is klippy/kinematics/cartesian.py home_axis]` (T-0466). **It
   pushes with 9 to 29 N** over the lift's own weight, because the lift motor already runs at the 0.31 A that just lifts it (ICD-02) `[derived from assumed: lanes/elec/scripts/lift_current.py]`. That is up to three
   times what an empty input/output bin weighs, so the bin may be raised a little; it breaks nothing we know of (the lift plate's limit is 63 N). `HOME` then fails with `No trigger on stepper_z after full movement` and
   the motors go off. **The person takes the tower's lid off, slides the cart by hand all the way into the tower, and starts `HOME` again.** The app and the manual say so
   (T-0467), with two steps before the slide: turn the lift's rod up until the arm stops against the bin, then back a quarter turn, so that a cup left in a pocket is out of it; and only with the arm low, never on the top level (item 4).
4. **The tower's seam.** 0.1 mm of track, 1.7 at the very worst, crossed in under 10 ms at 200 mm/s. The two lids lie loose and are lifted, not broken, and a hand on the cart ends it too, **but
   with the tower's lid back on before the cart goes under it**: on this level, with the lid off, the lever rises up to 3.1 mm in the tower and meets the side of the lift's stop, which leads in 1.85 (ICD-01 section 5, T-0247).

**Ways not taken**

| Way | Why not |
| --- | --- |
| Close the rear of position 7's opening altogether (Y_bin 178.3 to 190.65) | One more solid floor, but the card's end would lose 43 % of its light instead of 17 `[derived from assumed: one-off run of the same sum]` |
| A second switch, in series, on the other side of the beam | The two levers would stand 41.6 mm apart and position 7's opening is 64.9 wide: **at x 36 both would be under it**. It would cover the crossing in part, for a switch, a seat, two wires and a second setting job |
| Less current for the first raise | There is none to take: at a poor screw the motor lifts 1.3 times the lift's weight today |
| Stop the first raise by height | The firmware does not know the height: after a power cut the lift may have 1.9 or 43 mm to go. It would only shorten the push |
| After a raise without a trip, assume travel height and drive into the well | A lift that did not rise (a weak motor, a jam) gives the same answer with the cup still in a pocket, and the cart would then drag it sideways |
| Write "the cart is moving" to the controller's saved values before every move | Klipper rewrites the whole file each time `[assumed: as recalled]`; the power cut this is for could then destroy the wall's calibration, which is in it. And a cart pushed by hand makes the note false |
| Move the cart first | The head may be down in a pocket. That is why `HOME` raises first |
| Give position 4 up | A storage pocket for good, against a strip of plastic |

**Revisit if** the bridge spoils the picture (T-0468, then B-001), or if the crossing is met more than about once a year: then a track move into the tower at a
current too weak to hurt a cup is the next thing to try, in the macro alone.
