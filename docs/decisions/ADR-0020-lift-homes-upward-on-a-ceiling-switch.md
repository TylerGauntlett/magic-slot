# ADR-0020: The lift homes upward, on a switch that feels the ceiling

Status: Proposed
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
