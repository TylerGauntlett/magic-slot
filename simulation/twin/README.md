# twin — the machine, simulated

A Python model of the MVP machine (tasks T-0041 and T-0063, ADR-0007 "Machine twin"): pockets as ordered stacks,
one picker with a suction cup, a contact switch and a vacuum sensor, a photo station, three pull-out trays and a
lift that changes level only in the well. You send it motion commands; it keeps track of where every card really
is, and it can make five things go wrong on purpose, and lose power.

It answers "given this fault, does the software notice and does the catalog stay right?".
It does **not** answer "how often will the fault happen?": that is contact physics, and only bench test B-002 can say.

Standard library only. Run the tests from the repository root:

```
python3 -m pytest simulation/twin
```

| File | What |
| --- | --- |
| `params.py` | Every number, each with its evidence tag. Bench results go here. |
| `twin.py` | The model: pockets, picker, motion commands, signals, fault injection |
| `catalog.py` | Builds an ICD-05 catalog from the ICD's own text and compares it with the twin (`diff`) |
| `controller.py` | A reference controller: sequences picks, writes the catalog, applies the checks |
| `soak.py` | A long run with faults on; prints the table used in the finding |
| `test_twin.py`, `test_controller.py` | 42 tests of the core, on the open wall |
| `test_enclosed.py` | 26 tests of the enclosed machine: station, level change, trays, blocked mouth, power loss |
| `test_icd.py` | 15 tests that read ICD-01 and ICD-03 and fail if the twin's geometry or names differ from them |

## Layouts

Which grid positions are pockets, trays or the photo station is a `params.Layout`. Positions are numbered as
ICD-01 section 2 numbers pockets (1 to 36 for the MVP; row 0 is the rear row).

| Layout | What | Pockets |
| --- | --- | --- |
| `P.ENCLOSED_LAYOUT` | The machine of ADR-0015 and ADR-0016, as ICD-01 section 3 reserves it: feed, retrieved and reject trays 28, 29, 30; scratch 20, 21; photo station at position 19 with the camera bay at 1 | 34, of which 29 storage. The two station positions are not pockets: `goto_pocket(19)` is `E_UNKNOWN_POCKET` and the catalog has no row for them |
| `P.OPEN_WALL_LAYOUT` | The open wall of ADR-0003: reserved pockets 1 to 5, no station (the camera sees a held card anywhere), no trays | 36, of which 31 storage |

`Twin(layout=P.ENCLOSED_LAYOUT)` is what the demo, the soak run and the new tests use. **`Twin()` with no layout still
builds the open wall** (`P.DEFAULT_LAYOUT`), only because `software/service/test_pickplace.py` addresses pockets 1 to 5
by number; switching that one line is a proposed task in finding T-0063.

`Pocket.xyz` is the motion frame of ICD-01 (X from the well centre, Y from the corridor end of the beam);
`Pocket.bin_xyz` is the bin frame. A tray's floor is 1.8 mm higher than a storage pocket's, so its mouth reads 36.0 mm
instead of 37.8 mm.

## Commands

The names are ICD-03's (`docs/interfaces/ICD-03-motion.md`), in lower case; `test_icd.py` fails if they differ.
`tray_release` is not in ICD-03 yet (`fw` owns the name, T-0072) and is listed in `twin.PROPOSED_COMMANDS`.

| Command | Effect |
| --- | --- |
| `home()` | Required before anything else, and after a power loss. Safe with the cup down. Ends in the well, bottom level |
| `goto_pocket(pocket_id)` | Travel to the safe height above a pocket. A pocket on another level is reached through the well |
| `goto_station()` | Hold the cup over the photo station (enclosed layout only) |
| `lights(on)` | Station lights. The camera reads nothing without them |
| `tray_release(pocket_id)` | Go to a tray and press its latch release: a seated tray pops 18 mm out of the front face |
| `touch()` | Lower until the contact switch triggers; returns the height in mm above the pocket floor |
| `grip()` | Pump on, cup connected to it |
| `lift()` | Raise to the safe height. With the pump on and the cup on a stack, this is the pick |
| `release()` | Vent the cup. Lowered: the card stays on the stack. In the air: it falls |
| `park()` | Go to the well |

One pick: `goto_pocket, touch, grip, lift`. One place: `goto_pocket, touch, release, lift`.
One intake: pick, `goto_station, lights(True)`, read `visible_printing()`, `lights(False)`, place.
A refused command raises `MotionError` with a fixed code: `E_NOT_HOMED`, `E_HEAD_DOWN`, `E_NOT_AT_POCKET`,
`E_UNKNOWN_POCKET`, `E_NO_TOUCH` (a touch over the station, or on a tray that has been pulled out).

Things a person does are not commands: `load(pocket_id, printings)`, `pull_tray(pocket_id)`, `push_tray(pocket_id)`,
`clear_jam(pocket_id, "top" | "out")`. And `power_loss()`: pump, valve and lights off, the held card falls where the
head is (onto the stack if the cup was resting on it, into the mouth if the head was up, lost in the well or over the
station), position forgotten; every move is `E_NOT_HOMED` until `home()`.

## Time

A flat 12 s per pick-and-place [assumed], half charged per travel. A change of level adds the trip to the well and back
out at 200 mm/s and the lift's 100 mm per level at 50 mm/s [both assumed, finding T-0015]: 2.0 s for the lift plus
0.7 to 6.5 s of track, by column. `tray_release` adds 1 s [assumed]. `well_trips` counts the level changes. Distances
within a level, acceleration and Klipper's own timing are T-0082.

## Signals and ground truth

A real controller has only the first column. Tests may read the second to judge it.

| Signals (use in software under test) | Ground truth (tests only) |
| --- | --- |
| `touch()` height, `vacuum_kpa()` / `vacuum_ok()`, `visible_printing()`, `tray_seated(pocket_id)`, `MotionError` | `stacks()`, `printings()`, `held`, `lost`, `pockets[n].lodged`, `trays` (mm out), `carry_offset_mm`, `at_station`, `level`, `events`, `count()` |

`stacks()` returns the same shape as ICD-05's `replay()`: `{pocket_id: [ids, bottom first]}`.
`catalog.diff(twin, db)` compares pockets; `catalog.lost_diff(twin, db)` compares the cards dropped away from any pocket
with ICD-05's `missing` view. A consistent run has both empty.

## Faults

| Fault | What happens in the twin | What a controller can see |
| --- | --- | --- |
| `missed` | The cup comes up empty; the card stays | No vacuum after the lift |
| `double` | Two cards come up together and are placed together, in order | Nothing at the cup: vacuum reads the same. The source reads one card low at its next touch; the destination reads one card high when the pair is set down; the camera sees the lower card |
| `jam` | The card lodges in the pocket mouth. Also happens when the pocket is full, the head is off by more than the lead-in, or a card is released in the air | The switch triggers at mouth height (37.8 mm; 36.0 mm on a tray) instead of stack height. Nothing can be picked there until `clear_jam()` |
| `blocked` | The card stops on the pocket mouth but stays on the cup. Lift and approach again and it goes in; let go there and it lodges | Mouth height at the touch **and** vacuum still good |
| `unseated` | A tray pushed shut by hand does not latch and stops 2.0 mm out [assumed] | `tray_seated()` reads open. A controller that ignores it picks cards 2 mm off centre, and some then jam at their destination |

Set rates in `Params(faults=FaultRates(missed=…, double=…, jam=…, blocked=…, unseated=…), seed=…)`; the default is a faultless machine.
`twin.force_next("double")` makes the next opportunity happen, for exact tests. `twin.clear_jam(pocket_id, "top" | "out")` is the person fixing it.

## Example

```python
import params as P
from twin import Twin
from controller import Controller
import catalog

twin = Twin(params=P.Params(faults=P.ASSUMED_RATES, seed=1), layout=P.ENCLOSED_LAYOUT)
c = Controller(twin)
twin.pull_tray(c.input)                                          # a person opens the feed tray,
twin.load(c.input, ["printing-a", "printing-b", "printing-c"])   # sets three cards on it
twin.push_tray(c.input)                                          # and pushes it shut
c.intake(6); c.intake(6); c.intake(26)                           # 6 is a level below the feed tray: down and back up through the well each time
c.present()                                                      # pop the retrieved tray
print(catalog.diff(twin, c.db))    # {} when the catalog matches the machine
print(c.suspect)                   # pockets the controller no longer trusts
```

## Limits

- Time is a flat 12 s per pick-and-place [assumed] plus the level-change detour. No distances within a level, no acceleration (T-0082).
- A tray is shut, 2 mm out, popped 18 mm or fully out; nothing in between. A pile on a popped tray can still be touched.
- A command cannot be made to fail on demand, and `home()` always succeeds: `E_HOME_FAILED` is never raised.
- The camera never misreads. Recognition errors belong to the synthetic camera (T-0042).
- Touch noise is Gaussian with a made-up width; card thickness does not vary; stacks do not compress.
- After a power loss the lift holds where it was [assumed]; no lift back-drive, no card dropped in transit by itself.
- `controller.py` is a test driver, not the service. The real pick-and-place state machine belongs to `app`.
