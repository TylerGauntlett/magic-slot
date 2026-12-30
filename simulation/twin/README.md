# twin — the machine, simulated

A Python model of the MVP machine (tasks T-0041 and T-0063, ADR-0007 "Machine twin"): pockets as ordered stacks,
one picker with a suction cup, a contact switch and a vacuum sensor, a photo station, three pull-out trays and a
lift that changes level only in the well. You send it the thirteen motion commands of ICD-03; it keeps track of where
every card really is, and it can make six things go wrong on purpose, lose power and time out when idle.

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
| `soak.py` | A long run with faults on; prints the table used in the finding, and the second-touch rule's false alarms against `lanes/qa/thresholds_calc.py` (T-0104) |
| `movetime.py` | How long a move takes: `move_s` and the commands built from it, from the limits in `simulation/klipper/config/machine.cfg` |
| `times.py`, `TIMES.md` | Filing 100 cards and pulling a 100-card deck on the twin's clock; the generated report |
| `check_klipper_clock.py` | CI only: `move_s` against the real Klipper's clock |
| `test_movetime.py` | 14 tests of the above |
| `test_twin.py`, `test_controller.py` | 51 tests of the core, on the enclosed machine |
| `test_icd03_commands.py` | 28 tests of what ICD-03 added in T-0072 and T-0109 (T-0104, T-0140): Z from the top, the second touch, `SAMPLES`, the bounded `TOUCH` and `EXPECT=`, the fast part meeting something higher, Klipper's own errors and the `HOME` they need, `SET_POCKET_OFFSET`, `E_CARD_HELD`, idle |
| `test_enclosed.py` | 28 tests of the enclosed machine: station, level change, trays, blocked mouth, power loss |
| `test_wall_width.py` | 86 tests: the wall at 2, 3 and 4 columns (T-0163, T-0177). Numbering by column (and the old row-by-row count beside it, for comparison only), the kept positions, `measure_wall` and the count at 0.20, 0.45 and 0.70 mm of backlash, which rack each pocket is placed from and what a joint's error does to the pockets beyond it, a column joining or leaving, and a file-and-retrieve run at each width |
| `test_cover_loop.py` | T-0229: the cover loop (`E_COVER_OPEN` first on the nine motor commands, a running command finishes, not homed after, opened during `MEASURE_WALL`), `MEASURE_WALL`'s plan and clock, `catalog.new_db`'s `column_no` |
| `test_wall_count.py` | 15 tests (T-0245): `wall_columns` (machine.cfg's `_CC.wall_columns`) is 0 until `measure_wall` counts and after a power loss, a `firmware_restart`, a column joining or leaving and a refused count; until then `goto_pocket` (`E_UNKNOWN_POCKET`) and `cal_touch` (`E_UNKNOWN_POCKET`, as machine.cfg since T-0224; T-0229) are held to the starter's two columns (`x_max`), while `set_pocket_offset` takes every id up to 48 (T-0264) |
| `test_failures.py` | 44 tests (T-0100, T-0381: the board, its USB cable and the restarts): `fail_next` for every `E_` name, a failed `HOME`, the three probe errors on demand, Klipper's guards, a shutdown in four places against `power_loss`'s drop rule, `firmware_restart`, idle on an un-homed machine |
| `test_icd.py` | 62 tests that read ICD-01 and ICD-03 and fail if the twin's geometry, Z frame, numbers, command names, **each command's parameters** (section 1, T-0140), the `TOUCH` bounds, `E_` names (both ways) or Klipper messages differ from them |

## The layout

There is one machine: `P.ENCLOSED_LAYOUT`, the enclosed wall of ADR-0015 and ADR-0016 as ICD-01 section 3 reserves it.
`Twin()` and `default_pockets()` build it when told nothing (T-0130). Which grid positions are pockets, trays or the
photo station is a `params.Layout`; positions are numbered as ICD-01 section 2 numbers pockets (1 to 36 for the MVP;
row 0 is the rear row).

| Positions | What |
| --- | --- |
| 10, 11, 12 | Feed, retrieved and reject trays |
| 2, 8 | Scratch pockets, one on each level |
| 7, over 1 | The photo station, with the camera bay under it. Not pockets: they hold no card, the catalog has no row for them, and `goto_pocket(7)` and `goto_pocket(1)` are `E_UNKNOWN_POCKET`, as in machine.cfg (T-0313) |
| the other 29 | Storage. 34 pockets in all |

`layout=` stays a parameter for what-ifs that move the scratch pockets (`times.py`, `software/planner_sim`). A `Twin`
refuses a layout with no photo station, and a list of pockets given without the layout it was built from.

## Wall width (ADR-0027, T-0163, T-0177)

`Twin(layout=..., wall=P.Wall(columns))` builds a wall of 2, 3 or 4 columns (a column is one bin wide, 216 mm: 12
grid positions). **Pockets are numbered by column, as ICD-01 section 2 numbers them:**
`12 × column + 6 × level + 3 × row + k + 1`, so a pocket keeps its id when a column is added. `Twin()` with no wall is
the MVP, three columns (`P.MVP_WALL`). `machine.cfg`'s lookup and the service's fixtures use the same ids. A layout is
written in these ids; every kept position is in column 0, so at every width the trays are 10, 11, 12, scratch 2, 8
and the station 7 over 1. `P.Wall(n, "row")` still builds the
row-by-row numbering the MVP had before T-0177; only `test_wall_width.py` uses it, to show what it cost.

| Wall | Positions | Storage (enclosed) | Track travel to the last column | Travel to the striker |
| --- | --- | --- | --- | --- |
| 2 columns (the starter) | 24 | 17 | 433 mm | 438 mm |
| 3 columns (the MVP) | 36 | 29 | 649 mm | 654 mm |
| 4 columns (the most one starter serves) | 48 | 41 | 865 mm | 870 mm |

- `measure_wall()` is machine.cfg's `MEASURE_WALL` (ADR-0027 section 6; fw T-0169, T-0223), timed as it runs since
  T-0229: Z to travel height, the head home, then a run to 10 mm short of each width's striker and 0.5 mm steps through
  its window, a 20 ms settle after every move, each piece restarted after an M400 (`movetime.measure_wall_plan`; about
  18 / 49 / 80 s at 2 / 3 / 4 columns). Returns the travel `T` the firmware reports, the first 0.5 mm grid point at or
  past the trip, or refuses `E_WALL_COUNT` with machine.cfg's texts (no trip with the cap off, `wall_closed = False`;
  a trip outside every window). `P.columns_from_travel(T)` is the ADR's count `N = round((T − 438) / 216) + 2`. Ground
  truth: `striker_mm`, from `seams_mm` (what each column's right-hand joint adds) and `backlash_mm` (0.45 mm as drawn,
  ADR-0027 Amendment 1; 0.20 to 0.70). `last_wall_plan` keeps the search; the replay holds its planned part to Klipper.
- **The cover loop** (T-0229; ICD-03 section 1). `open_cover()` is a person lifting a lid, a back cover or the end
  cap, between commands: every motor command (`COVER_COMMANDS`) then refuses `E_COVER_OPEN` first, the head holds,
  and it counts as not homed with the wall uncounted; `close_cover()`, then `home()` and `measure_wall()`.
  The twin keeps where the head is (`at`, `down`), so a `release()` meanwhile lays the card on the pile under the cup, and
  a `grip()` on a pile takes the top card when `home()` raises the lift (T-0314).
  `open_cover(during="measure_wall")` stops the next search after its run out. `add_column` and `remove_column` open
  and close it.
- **The count is the firmware's** (T-0245). `wall_columns` reads what machine.cfg's `_CC.wall_columns` would: 0 at
  start-up and after any restart (`power_loss`, `firmware_restart`; a `shutdown` keeps it until the restart), after the
  cover loop opens (`add_column`, `remove_column`) and from the start of a `measure_wall` until it counts. While it is
  0, `goto_pocket` and `cal_touch` are bounded to the starter's two columns, as machine.cfg's `_GOTO` and `CAL_TOUCH`
  are (`x_max`: last pocket column + 3 mm). So HOME and then `measure_wall`, as the service and the twin's own
  `Controller` do, before going past pocket column 5.
- **A joint's error also moves pockets** (T-0177). The pinion is 85.85 mm to the right of the cup, so a column's third
  pocket is reached with the pinion on the next base's rack (`P.rack_under_pinion`). `seam_shift_mm(x)` is how far
  short of a commanded track position the cart stops: the sum of `seams_mm` for the joints the pinion has crossed.
  `goto_pocket` and `cal_touch` apply it, so a stored pocket offset takes it out and the calibration job finds it.
  One number a joint is the worst case: it is applied to every pocket beyond the joint, as to the striker. A base
  that sits off together with its own rack would move only the previous column's third pocket.
- `add_column(column=None)` and `remove_column(column=None)` are a person's acts between runs (ADR-0027 section 3):
  the retriever must be parked and empty; afterwards the twin is not homed. Cards and ground-truth misplacements move
  with their bins; the firmware's saved offsets stay with their ids (numbered by row they would point at other pockets
  after a change). A removed column's cards are in `detached`, not lost; `add_column(that)` puts it back on at the right end.
  Columns 0 and 1 are the starter and do not come off.

`Pocket.xyz` is the motion frame of ICD-01 (X from the well centre, Y from the corridor end of the beam, Z in ICD-03's
sign: 0 where the lift's upward home switch trips, every working height negative; `xyz[2]` is where the empty cup
touches the empty storage floor, −42.3 on the top level and −142.3 on the bottom);
`Pocket.bin_xyz` is the bin frame. A tray's floor is 1.8 mm higher than a storage pocket's, so its mouth reads 36.0 mm
instead of 37.8 mm.

## Commands

The names are ICD-03 section 1's (`docs/interfaces/ICD-03-motion.md`), in lower case; `test_icd.py` fails if they
differ. All thirteen are here (T-0104; the two calibration commands since T-0131); `twin.PROPOSED_COMMANDS` holds the one the twin has ahead of the ICD, `measure_wall` (T-0163). Each refuses in the order `machine.cfg`
checks. Z is ICD-03's: `z_mm` is where the lift is, `P.travel_z(level)` a level's travel height as drawn (−1.0 top, −101.0 bottom), plus its `set_level_offset` in every command that uses one.

| Command | Effect |
| --- | --- |
| `home()` | Required before anything else, after a power loss and after idle. Safe with the cup down. Ends in the well at the top level's travel height (Z −1.0) |
| `park()` | Track to the well, then the lift to the top level. Refused with the head down |
| `goto_pocket(pocket_id)` | Travel height over the pocket's calibrated centre (nominal plus its stored offset). A pocket on another level is reached through the well. Refuses in `_GOTO`'s order: cover, not homed, an id outside 1 to 48, head down, the held-card reach limit (`E_REACH_LIMIT`, only with an extra reach: `_goto`, T-0367), an id past the wall. The photo station's two positions (7, and the camera bay 1) have no floor and are refused `E_UNKNOWN_POCKET` with the id, before the head is looked at, as `cal_touch` refuses them (T-0313) |
| `goto_station()` | Hold the cup over the photo station's calibrated centre (drawn plus its stored offset, T-0314). `xy_error_mm` is then how far off the picture is. `visible_printing()` reads nothing when the card is further off than ICD-06 section 1 keeps it in view (`params.STATION_CARD_IN_VIEW_MM`, `card_in_view()`, T-0335) |
| `lights(on)` | Station lights. The camera reads nothing without them |
| `touch(samples=1, expect=None)` | Lower until the contact switch trips; returns the height in mm above the pocket floor, and `last_probe_z` (alias `touch_z`) holds the trip as ICD-03's Z, the firmware's `_CC.touch_z`. **Bounded** (T-0109): never more than 2.0 mm under the level's empty floor. **From travel height** (T-0137): finds the surface at 20 mm/s with the switch live, rises 2.0 mm (never above travel height), measures at 5 mm/s; a lodged card or a blocked mouth is met and read, never driven into. **`expect`** (Z, negative) only bounds the probes: at most 5.0 mm below it. **Already down:** rises 3 mm and measures the same surface again (the second touch, no `lift()` needed). `samples` 2 to 5: that many measuring touches 2 mm apart, the mean returned; spread over 0.15 mm twice running is Klipper's refusal. After any probe error every motion command refuses `E_NOT_HOMED` until `home()` (`probe_locked`) |
| `grip()` | Pump on, cup connected to it |
| `lift()` | Raise to the current level's travel height. With the pump on and the cup on a stack, this is the pick |
| `release()` | Vent the cup. Lowered: the card stays on the stack. In the air: it falls |
| `set_pocket_offset(pocket_id, dx, dy)` | Calibration: store how far a pocket's real centre is from its drawn one, at most ±3.0 mm. Kept across a power loss. Moves nothing |
| `cal_touch(pocket_id, dx, dy)` | Calibration (T-0131): rise if down, go over the pocket's **drawn** centre plus (dx, dy), its stored offset ignored, touch once as `touch` does from travel height. Returns the trip as ICD-03's Z (`touch_z`). Meets the wall as built: floor, a 30° lead-in slope or the land. Leaves the head down; `touch` is then refused (`E_NOT_AT_POCKET`) until a `goto_pocket`; every travel command rises first. Refuses half a pitch or more, a point outside the travel ("outside the reach"), the station, a held card |
| `set_level_offset(level, dz)` | Calibration (T-0131): raise or lower a level's travel height, −2.0 to +0.9 mm; every touch's start and bound on that level follow. Kept across restarts; works before `home()` |
| `tray_release(pocket_id)` | Go to a tray and press its latch release: a seated tray pops 18 mm out of the front face. Refused with the pump on. A `goto_pocket` is needed before the next `touch` |

One pick: `goto_pocket, touch, grip, lift`. One place: `goto_pocket, touch, release, lift`.
One intake: pick, `goto_station, lights(True)`, read `visible_printing()`, `lights(False)`, place.

Errors come in ICD-03 section 3's two kinds that leave the firmware ready:

- **Refused** (section 3 a): `MotionError` with `code` one of exactly `E_NOT_HOMED`, `E_HEAD_DOWN`, `E_NOT_AT_POCKET`
  (touch in the well, over the station, or after a tray release), `E_UNKNOWN_POCKET`, `E_CARD_HELD`,
  `E_BAD_PARAMETER`. Nothing moved.
- **Klipper's own** (section 3 b): `KlipperError` (a `MotionError` with `code` None and Klipper's `message`): the head
  **has moved**. `No trigger on probe after full movement` when the probe reaches its bound (fault `no_trigger`, or a
  stack more than 5 mm under `expect`), `Probe triggered prior to movement` when `expect`'s fast part ran into something,
  and `Probe samples exceed samples_tolerance` for `touch(samples=n)`. After each, only `home()` moves (T-0109, T-0140).

A pulled-out tray is not an error: the cup lands on the bin floor under it and the touch reads 1.8 mm **below** the
tray's empty floor [assumed]; the service's height check sees it.

`wait(seconds)` is time with no command (not a command). After 600 s the firmware parks the head if it is up, switches
the lights off and releases the motors, so every move is `E_NOT_HOMED` until `home()`; never while the pump runs.

`set_pocket_offset` has a ground-truth partner for tests: `twin.misplaced[pocket_id] = (dx, dy)` says where a pocket
really is against its drawing. The head's error over it is the random placement error plus the stored offset minus the misplacement, so a pocket
misplaced past the 2.5 mm lead-in jams cards until its offset is stored.

Things a person does are not commands: `load(pocket_id, printings)`, `pull_tray(pocket_id)`, `push_tray(pocket_id)`,
`clear_jam(pocket_id, "top" | "out")`. And `power_loss()`: pump, valve and lights off, the held card falls where the
head is (onto the stack if the cup was resting on it, into the mouth if the head was up, lost in the well or over the
station), position forgotten; every move is `E_NOT_HOMED` until `home()`.

## Failures on demand and shutdown (T-0100; ICD-03 section 3)

- `fail_next(command, error)` makes the next call of that command fail, queued per command and used once. `error` is
  an `E_` name of section 3 (a) (refused, nothing moved), `T.HOME_NO_TRIGGER`, `T.HOME_STILL_TRIGGERED` (the lift's switch), or the
  same with `_X` (the track's), for `home` (Klipper switches the motors off: not homed, a held card stays on the cup); the track's two also for
  `goto_pocket`, `goto_station`, `tray_release` and `cal_touch`, whose next **look** at the track then says so (below), `T.NO_TRIGGER`, `T.TRIGGERED_PRIOR` or
  `T.SAMPLES_EXCEED` for `touch` (as the natural fault, once the touch is past its own refusals), `T.OUT_OF_RANGE` or
  `T.MUST_HOME` for a travel command (nothing moved), or a shutdown message for any command.
- `shutdown(message)` (default `T.LOST_COMMS`; `emergency_stop()` gives `T.EMERGENCY_STOP`): pump, valve and lights off,
  a held card falls by `power_loss`'s rule (during a travel, between pockets: lost), position lost, `state` reads
  `"shutdown"` and every command raises `T.FirmwareShutdown` (a `MotionError` with no code) until `firmware_restart()`,
  which charges `P.FIRMWARE_RESTART_S` `[assumed]`, keeps the saved offsets, drops a held card if there is one, and
  leaves the machine ready but not homed.
- **The board and its USB cable** (T-0381; ICD-03 section 3 c). `unplug_usb()`: Klipper shuts down, the board does not know it, so
  the pump runs on and a card stays on the cup until a restart reaches the board. `plug_in_usb()` puts it back, `board_loses_power()`
  and `board_shuts_down()` are what may happen to the board meanwhile (`shutdown(T.LOST_COMMS)` is a board whose power failed
  for a moment: the card drops at once). `restart()` starts Klipper and leaves the board alone, `firmware_restart()` resets the
  board first when it can. `state` then reads `ready`, or `error` with Klipper's words in `shutdown_message` (`T.NO_BOARD`
  after `P.KLIPPER_LOOKS_S` of `wait` in `startup`, `T.BOARD_IS_SHUT_DOWN`, `T.NO_RESET`, `T.BAD_VARIABLES` while `variables_ok`
  is False). In `startup` and `error`, `offsets` and `level_dz` read None, as Moonraker's `null`. A `firmware_restart()` with the cable
  out and Klipper not knowing its board leaves Moonraker `silent` (`TimeoutError`) until `restart_klipper_process()`.
  With the board there a restart returns with the start over; set `start_in_time` to see `startup` for `P.FIRMWARE_RESTART_S` of
  `wait`, and `stale_reads` for a Moonraker that still serves the old state a few times.
- `stall_track(pole_pairs=1, turn_mm=0.8)` jams the next track move (T-0390; ICD-03 section 4): no command fails, the cart stands 1.25 mm a
  pole pair short of where the firmware has it until `home()` or a look, which adds 1 to `track_slips` as `machine.cfg` does, and the cart bridge stays turned,
  `turn_mm` at the front row and a sixth of that at the rear, until the pockets are calibrated again. How a real motor stalls and how a real bridge
  turns are not modelled: the two numbers are given to it.
- **The look at the track** (T-0494, T-0520; machine.cfg `_TRACK_LOOK`): every `look_every`th (5) level change made with the pump off homes the track
  alone before the lift moves. It takes `movetime.look_s()`, 1.24 s, under `time_by["look"]`, ends a stall and counts it; `track_looks` says how many
  there were. `home()`, a look, a restart and the idle timeout start the five again; `park()` changes level without it. Set `look_every = 1`
  to have the next change look, 0 for a machine that never does.
- **A held card hangs where it was picked** (T-0493, `hang_mm`): with the cup d off the pocket's real centre at the pick (a stall, a turned
  bridge, a pocket not calibrated, a rack joint) the card hangs d off the cup the other way, over the camera and into the next pocket. So a
  stall jams at most the card that was in the air; every later one goes in. d is the whole error of that visit: its chance part
  (`place_error_mm`) is in it, and so is a tray left out, with its sign (T-0518): its pile hangs to the front of the cup, its mouth is as far to
  the front at a place, and a card put back into it counts 0 off. The pile is taken to lie in the middle of its pocket [assumed].
- Idle (`wait`) follows `machine.cfg`'s `[idle_timeout]`: lights off and motors off after 600 s whether or not the
  machine is homed, once until the next command, never with the pump on.

## Time

Every command advances `clock_s` by what it would take on the machine (T-0082). One function, `movetime.move_s(dx, dy, dz)`,
gives the time of one straight move from its distance and the firmware's speed and acceleration limits, which are read
from `simulation/klipper/config/machine.cfg`, the file the real Klipper loads. Everything else is a sum of it:

| Command | Time charged | With today's limits |
| --- | --- | --- |
| `goto_pocket`, `goto_station`, `park`, `tray_release` | The straight moves the firmware's `_GOTO` makes: one diagonal on the level, or track to the well, lift, track out. With the pump on, the travel rule (ADR-0016 Amendment 1, T-0123): a cup forward of the rear-row centre + 0.75 mm is drawn back first, the track and lift move at the rear row, the head reaches forward last. `twin.path` keeps the corners; the demo and the collision sweep replay them | One column 0.57 s; end to end 3.1 s; a level 2.2 s plus the track both ways |
| `touch` | From travel height: the finding probe at 20 mm/s down to whatever stops the cup, a 2 mm rise, the measuring probe at the touch speed (`touch_travel_s`, T-0137); `expect` changes nothing. Head already down: a 3 mm rise and the measuring probe | 2.7 s onto an empty floor, 1.1 s onto a full pocket |
| `lift` | The same distance back up as one lift move | 1.0 s from an empty floor |
| `grip`, `release` | A wait: vacuum building, the cup letting go | 0.3 s each |
| `goto_station` (on arrival) | Settle, picture, identification: the card waits for the answer | 5.0 s |
| `home` | The homing sequence from where the head really is | 3.6 s in the well at the top level; 37 s from the far corner with the cup down on the bottom level |

`time_by` splits the clock by cause (track, reach, lift, touch, grip, release, photo, press, home; a diagonal counts as
whichever of track and reach moves further). `well_trips` counts the level changes. `movetime.card_move_s(...)` prices one
card move without a twin, for a planner; a test holds it equal to the twin's clock. `python3 simulation/twin/movetime.py`
prints every limit with its evidence tag. **Every limit is [assumed]** until B-002 stage 2; what is checked is that
`move_s` computes what Klipper computes from them: in CI, `check_klipper_clock.py` compares it with the real Klipper's
clock for `simulation/klipper/timing.gcode` (single moves agree to 0.1 ms [measured: CI job 145297628555]).

`python3 simulation/twin/times.py > simulation/twin/TIMES.md` re-reports the two jobs Tyler set a speed for: filing 100
cards and pulling a 100-card deck, then both again at 2, 3 and 4 columns (about thirteen minutes to run).

## Signals and ground truth

A real controller has only the first column. Tests may read the second to judge it.

| Signals (use in software under test) | Ground truth (tests only) |
| --- | --- |
| `touch()` height, `last_probe_z`, `z_mm`, `homed`, `vacuum_kpa()` / `vacuum_ok()`, `visible_printing()`, `tray_seated(pocket_id)`, `MotionError` / `KlipperError` | `stacks()`, `printings()`, `held`, `lost`, `pockets[n].lodged`, `trays` (mm out), `carry_offset_mm`, `hang_mm`, `card_in_view()`, `misplaced`, `at_station`, `level`, `events`, `count()` |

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
| `no_trigger` | The cup switch never trips (failed or unplugged); the probe runs to its bound | `KlipperError` `No trigger on probe after full movement`, head down 2.0 mm under the level's empty floor (Z −144.3 bottom, −44.3 top), `E_NOT_HOMED` until `home()` |

Set rates in `Params(faults=FaultRates(missed=…, double=…, jam=…, blocked=…, unseated=…, no_trigger=…), seed=…)`; the default is a faultless machine.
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

- Time is what the configured limits and assumed waits add up to. A command of several moves is timed stop to stop, about 12 ms a
  corner slower than Klipper. No retries of a slipped belt, no "wait for the vacuum sensor": waits are fixed numbers in `params.py`.
- Before its first `home()` the twin stands parked on the top level (where PARK and the idle rule leave it).
- A second touch (`touch()` with the head down) finds the same surface with fresh noise; with the pump on and nothing held it
  does not pick, though a real 3 mm rise with the cup sealed would. The service touches twice before `grip()`, so it never asks.
- **The wall as built** (T-0131): `Twin(build=as_built.ASSUMED, build_seed=n)` or `twin.build_with(...)` shifts, turns and
  scales every bin, raises or lowers each level and bin, and gives every pocket wall its own lead-in and switch "give";
  ground truth in `twin.built` and `twin.misplaced`. Only `cal_touch` reads the lead-ins; `touch` still lands on the
  stack, at the bin's real height. Adding or removing a column keeps the pockets' places but draws their walls again.
  `cal_touch` brings down the whole drawn head (`head.py`, T-0516): `landed_on` says which part met what, `body_hits` when the head's
  body stood on a wall. `calibrate.py` runs ICD-03 section 6's method through the commands (`python3 calibrate.py` prints its table).
- **A tray's height changes at each seating** (TH-Y3, T-0368) only on a wall built with `tray_z_mm`, off by default:
  `replace(as_built.ASSUMED, tray_z_mm=as_built.TRAY_Z_MM)`. Every `push_tray` then draws a new height within that range of the
  first seating (`twin.built.tray_dz`); `push_tray(tray, seat_dz=0.3)` sets one, on any wall. Floor, pile and walls move together.
- A tray is shut, 2 mm out, popped 18 mm or fully out; nothing in between. A pile on a popped tray can still be touched.
- While Moonraker is `silent`, only `state`, `shutdown_message`, the commands and the restarts go unanswered; the other reads
  (`homed`, `wall_columns`, …) still answer. The service asks for `state` first.
- The camera never misreads. Recognition errors belong to the synthetic camera (T-0042).
- Touch noise is Gaussian with a made-up width; card thickness does not vary; stacks do not compress.
- After a power loss the lift holds where it was [assumed]; no lift back-drive, no card dropped in transit by itself.
- `controller.py` is a test driver, not the service. The real pick-and-place state machine belongs to `app`.
