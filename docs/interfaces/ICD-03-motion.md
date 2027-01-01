# ICD-03: Motion — named commands between the service and the firmware

Status: **Frozen** (gate G2, 2026-12-28, R-20261228-1511-synthesizer: names, shapes, frames and pin tables change only by an ADR naming every lane affected; a bench measurement may replace an `[assumed]` value with one change-log line; tuning values stay outside the freeze: ADR-0021 decision 5, `README.md`). Before the freeze: Draft (frozen at G2). **Draft, ready to freeze** (T-0313, 2026-12-22: every frozen-type row of finding T-0154 is closed; mark kept by T-0405 and T-0483, 2026-12-27) · Owner lane: `fw` · Consumer lanes: `app`, `sim`, `qa`

First drafted by `sys` (T-0023) from finding T-0015, the twin's command set (finding T-0041) and the service state
machine (`software/service/STATE_MACHINE.md`, finding T-0059). Revised by `fw` in T-0072, which wrote the commands
as Klipper macros in `simulation/klipper/config/machine.cfg` and ran them in the real Klipper in CI. **Where this
file and that config disagree, the config is wrong: fix it.** What changed in T-0072 is in the change log.

## What crosses this boundary

The service on the Pi tells the firmware what to do through **fourteen named commands**: nine for normal running,
three for calibration (section 6), one that counts the wall's columns (`MEASURE_WALL`, ADR-0027) and one for the
tray-release upgrade. It learns what happened from the command's result, a few status values (section 2) and fixed
error names. Raw G-code is **not** part of the interface: the service never sends `G0`,
`G1` or `G28`, and never sends coordinates.

Transport: Klipper macros, called through Moonraker's `printer.gcode.script`, which returns when the command has
finished or failed `[verified: https://moonraker.readthedocs.io/en/latest/external_api/printer/, 2026-12-01, by T-0015]`.
The service uses Moonraker's Unix socket on the same Pi (`software/service/moonraker.py`), JSON-RPC with each message ended by `0x03`.
One connection carries it all: Moonraker answers reads and an emergency stop while a command on the same connection runs
`[measured: CI job 158810346275, T-0353]`.

The firmware does **not** decide anything from a measurement. A macro cannot act on what it has just measured
(finding T-0015), so sequencing, retries, the vacuum check and every height comparison belong to the service.

## Definition

### 1. Commands

Units: millimetres, seconds. `POCKET` is the `pocket_id` of ICD-01 section 2.

| Command | Parameters | Does | Leaves the head | Refuses with |
| --- | --- | --- | --- | --- |
| `HOME` | — | Finds all three axes and ends parked in the well. **Safe from any position**, including the cup down inside a pocket and the lift sunk after a power cut, except the places section 4 names (ADR-0020 Amendment 1) | In the well, at the top level's travel height | Klipper's own homing errors (section 3) |
| `PARK` | — | Goes to the well. With the pump on it keeps the travel rule (section 4): a cup forward of the rule's line is drawn back to the rear row first and reaches out to where it was along the beam after | In the well, at the top level's travel height, where it was along the beam | `E_NOT_HOMED`, `E_HEAD_DOWN` |
| `GOTO_POCKET` | `POCKET=<id>` | Moves the cup over the pocket's calibrated centre at that level's travel height. Routes through the well when the level changes. With the pump on it keeps the carried-card travel rule (section 4): a cup forward of the rule's line is drawn back to the rear row before the track or lift moves, and a target forward of it is reached last, along the beam. **Arrives moving right** (one-sided arrival, section 4): a pocket left of the cart is passed by 1.0 mm and come back to (T-0224) | Over the pocket, up | `E_NOT_HOMED`, `E_UNKNOWN_POCKET` (an id outside 1 to 48; the photo station and the camera bay under it, which have no floor, T-0313), `E_HEAD_DOWN`, `E_UNKNOWN_POCKET` (a pocket beyond the wall). In that order: see "Which pockets `GOTO_POCKET` takes" below |
| `GOTO_STATION` | — | Holds the cup over the photo station at the picture height. Gets there as `GOTO_POCKET` does, so with the pump on it keeps the travel rule (section 4) | Over the station | `E_NOT_HOMED`, `E_HEAD_DOWN` |
| `TOUCH` | optional `SAMPLES=<1..5>` (default 1); optional `EXPECT=<Z>`, the trip height the service expects, in the frame of section 2 (negative) | Lowers until the cup's contact switch trips and stops there. The trip height is then readable (section 2). **From travel height it touches twice** (T-0137): it comes down at 20 mm/s `[assumed]` with the switch live until it trips, rises 2.0 mm (never above travel height), and comes down again at the touch speed (5 mm/s); the second trip is the reading. **Nothing is lowered into a pocket with the switch ignored**, so whatever the cup meets first (the stack, a card lodged in the mouth, a held card stopped on a blocked mouth) stops it. **If the head is already down** it first rises 3 mm (never above travel height) and touches once at the touch speed, so a second touch needs no `LIFT`. With `SAMPLES` above 1 the measuring touch is repeated that many times and the mean reported; the firmware refuses if they span more than 0.15 mm after one retry. **Bounded** (T-0109): the probe never goes more than 2.0 mm `[assumed]` below this level's empty storage floor. **With `EXPECT`** it goes at most 5.0 mm `[assumed]` below `EXPECT`; that is all `EXPECT` does (since T-0137 it no longer sets a fast approach). The firmware still judges nothing: a trip far above `EXPECT` is reported, not refused | Down, resting on the stack, card or floor | `E_NOT_HOMED`, `E_NOT_AT_POCKET` (in the well, at the station, or after a tray release), `E_BAD_PARAMETER` (`SAMPLES`; `EXPECT` above travel height or below the bound, or a bound above the head); Klipper's own probe errors (section 3), **after any of which nothing moves until `HOME`** |
| `GRIP` | — | Pump on, valve to vacuum | Unchanged | — |
| `RELEASE` | — | Valve to vent, pump off, waits 300 ms `[assumed]` | Unchanged | — |
| `LIFT` | — | Raises to the travel height of the current level | Up | `E_NOT_HOMED` |
| `LIGHTS` | `ON=<0\|1>` | Switches the station lights | Unchanged | — |
| `SET_POCKET_OFFSET` | `POCKET=<id> DX=<mm> DY=<mm>` | Calibration: stores how far the pocket's real centre is from its drawn one. Kept across restarts. At most ±3.0 mm `[assumed]`. Takes the ids of the measured wall; before a `MEASURE_WALL`, those of a four-column wall (1 to 48; T-0224) | Unchanged | `E_UNKNOWN_POCKET`, `E_BAD_PARAMETER` |
| `CAL_TOUCH` | `POCKET=<id> DX=<mm> DY=<mm>` | Calibration only (section 6). Rises to travel height if down, goes over the pocket's **drawn** centre plus (`DX`, `DY`), its stored offset ignored, and touches once as `TOUCH` does from travel height (find at 20 mm/s with the switch live, rise, measure at 5 mm/s; bounded the same way). The trip height is read as after `TOUCH` (section 2). `DX` within ±36, `DY` within ±48.5 (half a pitch), and the point must lie inside the axes' travel (section 6 b lists the walls that puts out of reach) | Down, at the trip. `CAL_TOUCH`, `LIFT` and every travel command (`GOTO_POCKET`, `PARK`, `GOTO_STATION`, `TRAY_RELEASE`, `MEASURE_WALL`) may follow: each rises first. A `TOUCH` is refused (`E_NOT_AT_POCKET`) until a `GOTO_POCKET`; `LIFT` alone does not clear that (T-0210) | `E_NOT_HOMED`, `E_UNKNOWN_POCKET` (also the photo station and the camera bay under it, which have no floor, and a pocket beyond the wall, T-0224), `E_CARD_HELD`, `E_BAD_PARAMETER` (half a pitch; `outside the reach`); Klipper's probe errors (section 3 b) |
| `SET_LEVEL_OFFSET` | `LEVEL=<n> DZ=<mm>` | Calibration: raises (+) or lowers (−) level `n`'s travel height (0 is the bottom level) and with it every touch's start and bound on that level. Kept across restarts. `DZ` within −2.0 to +0.9 mm | Unchanged, except a head waiting at that level's old travel height **in the well or over a pocket** is moved to the new one. Anywhere else (after `TRAY_RELEASE`) it stays: if the level was raised the head is now below its travel height, and the next `GOTO_POCKET` refuses `E_HEAD_DOWN` until a `LIFT` (T-0210). The calibration job sends it from the well (section 6 b) | `E_BAD_PARAMETER` |
| `MEASURE_WALL` | — | Counts the wall's columns (ADR-0027 section 6, T-0169). Rises to travel height if at the station or after `CAL_TOUCH`, draws the head home along the beam, and drives the cart right until its wall-end switch meets the striker on the end cap; then back to the well. It runs to 10 mm short of each width's striker (438, 654, 870 mm for 2, 3, 4 columns): **at travel speed to the starter's window, at the search speed (40 mm/s) between later windows** (T-0223), and **steps through the 20 mm window in 0.5 mm steps, reading the switch between steps, always moving right**: the cart stops at most 0.5 mm past the trip `[derived]`, inside the **0.74 mm** the wall-end leaf allows (mech, T-0255; was 0.98 with T-0180's leaf). Count `N = round((T − 438) / 216) + 2`. Results in `_CC.wall_columns` and `wall_travel` (section 2). Back to the well by a plain move after a trip; **by `HOME` after no trip or a trip outside every window**, when the cart may have stalled against the cap and its X is wrong (T-0223). Takes about **18 s at two columns, 49 s at three and 80 s at four**, as `simulation/twin/TIMES.md` charges the macro move by move (`movetime.measure_wall_plan`, T-0229; was written 12, 31 and 50 s, which left out the waits after each `M400`): each step's move and its 20 ms settle are each restarted after an `M400`, so each waits out Klipper's 0.25 s start-up buffer and `M400`'s 0.1 s poll, and each slow run between windows costs 3.8 s more than one at travel speed `[derived from assumed: simulation/twin/TIMES.md; BUFFER_TIME_START, Klipper v0.14.0 klippy/toolhead.py]`. Send it after every `HOME` that follows start-up or the cover loop closing; **a firmware restart is a start-up** (a power loss, `Lost communication with MCU`, `firmware_restart`): Klipper forgets the count, so recovery from one counts again before any pocket beyond the starter (T-0223) | In the well at its level's travel height, head home along the beam | `E_COVER_OPEN`, `E_NOT_HOMED`, `E_HEAD_DOWN`, `E_CARD_HELD` (nothing moved); **`E_WALL_COUNT`** after moving: no trip (end cap missing, switch failed), a trip outside every window (fits no whole count) or the switch pressed before the cart moved |
| `TRAY_RELEASE` | `POCKET=<tray pocket id>` | ADR-0016 upgrade, not used in the MVP (a hand presses the tray face): goes to the tray and presses its latch release by lowering 1.5 mm `[assumed]`, then rises | Up; a `GOTO_POCKET` is needed before the next `TOUCH` | `E_COVER_OPEN` (first, as every motor command; T-0224 moved it ahead of the two below), `E_UNKNOWN_POCKET` (not a tray), `E_CARD_HELD` (called after `GRIP` without `RELEASE`), `E_NOT_HOMED`, `E_HEAD_DOWN` |

**The cover loop** (T-0169, section 4). Every command that moves a motor (`HOME`, `PARK`, `GOTO_POCKET`, `GOTO_STATION`,
`TOUCH`, `LIFT`, `CAL_TOUCH`, `TRAY_RELEASE`, `MEASURE_WALL`) refuses `E_COVER_OPEN` **before any other check** while the
loop is open; `GRIP`, `RELEASE`, `LIGHTS`, `SET_POCKET_OFFSET` and `SET_LEVEL_OFFSET` still work (the last stores its
value and moves nothing, as the head no longer counts as homed).

**The setup check's command** (T-0448). `CHECK_MOTOR AXIS=<X, Y or Z>` is not one of the fourteen: the service never sends it, and
the twin does not have it. `release/firmware/check-motors.py` sends it while a new machine is set up (setup guide, steps 4.9 to
4.11), before the first `HOME`. It moves that one axis **5 mm away from its home switch** (X +5, Y +5, Z −5) at 5 mm/s and at most
0.40, 0.25 and 0.31 A `[derived from assumed: ICD-02 section 2]`, waits 2 s, switches that motor off and puts its current back. It
needs no `HOME`, works with the cover loop open (section 4), and refuses `E_BAD_PARAMETER` and `E_CARD_HELD`. After it every
motion command answers `E_NOT_HOMED` until `HOME`. **The service sends nothing before that check has passed:** its unit does not start without
`~/card-catalog/motors-checked`, which the script writes at the end and takes away when a part is done again. A motor found turning
the wrong way gets its `dir_pin` reversed in `~/printer_data/config/card-catalog-direction-<x, y or z>.cfg`, which `printer.cfg` loads last.

**Which pockets `GOTO_POCKET` takes** (T-0279, T-0313). It checks, in this order, and nothing moves on a refusal: the
cover loop (`E_COVER_OPEN`); homed (`E_NOT_HOMED`); the id, outside 1 to 48 (`E_UNKNOWN_POCKET`, no detail); **the photo
station, position 7 (`E_UNKNOWN_POCKET`, no detail), and the camera bay under it, position 1 (`E_UNKNOWN_POCKET the camera
bay has no floor`)**; the head (`E_HEAD_DOWN`); the wall (`E_UNKNOWN_POCKET beyond …`, next paragraph). `CAL_TOUCH`
refuses the two positions with the same texts. Neither has a floor, so a `TOUCH` there would run to its bound and lock
every motion command until `HOME`. **Only `GOTO_STATION` goes to the station**; nothing goes to the camera bay.
`SET_POCKET_OFFSET` still takes both ids, because it moves nothing and the station's offset is used by `GOTO_STATION`.

**The measured wall** (T-0169, T-0223, T-0224). Ids 1 to 48 (a four-column wall, `_CC.wall_max`) are the grid positions
every command knows; a larger one is `E_UNKNOWN_POCKET`. After a `MEASURE_WALL`, `GOTO_POCKET` (and every command built on
it) refuses `E_UNKNOWN_POCKET beyond the measured wall` for a pocket past the wall's last pocket column plus 3.0 mm;
`CAL_TOUCH` refuses a pocket beyond the wall the same way, and a point that `DX` takes past it `outside the reach`. So a
measured four-column wall reaches ids 37 to 48 (T-0224; they were refused by `_CC.cols`' bound, review of T-0169).
**Before one** (since start-up, or since the cover loop last opened) **the limit is the two-column starter's wall**
(`_CC.wall_min`; last pocket column 433, so X at most 436, 2 mm short of the starter's striker at 438): `GOTO_POCKET` and
`CAL_TOUCH` refuse `E_UNKNOWN_POCKET beyond the starter` for a pocket further, and `CAL_TOUCH` a point further
`outside the reach`. No wall is shorter, so an unmeasured wall can never put the cart on its cap. The firmware
has no width setting: `_CC.cols` is gone (T-0263), and one config serves 2, 3 and 4 columns. The count is not forgotten by `HOME` itself: the wall can change only with the loop
open, and a restart forgets it anyway. `MEASURE_WALL` changes no id (ids are by column, ICD-01 section 2, T-0177).

**Held-card reach limit** (T-0109, finding T-0068 item 3). While the pump runs (after `GRIP`, before `RELEASE`) no
move may put the cup more than 1.2 mm in front of a front-row pocket's calibrated centre, Y_motion 108.2 of the 117 mm
travel `[derived: cad/parts/retriever_envelope.py, what-if 4]`: further forward, a held card's front edge meets the
bin's front wall. A pocket's stored offset moves the limit with it, since the offset says where that bin really is.
`GOTO_POCKET` never asks for more (the front row is at 107.0), so in normal running the refusal cannot happen; it
guards every move made through the shared travel macro with an extra reach. (`CAL_TOUCH` cannot meet it: it refuses
with a card held.) The refusal is `E_REACH_LIMIT`, and nothing moves.

`GOTO_POCKET` and `PARK` may be sent straight after `GOTO_STATION`: the head is hovering there, not resting, and the
firmware raises it first. `TOUCH` at the station is refused: that pocket has no floor.

One pick-and-place cycle, as the service issues it:

```
GOTO_POCKET src · TOUCH · GRIP · LIFT · [GOTO_STATION · picture] · GOTO_POCKET dst · TOUCH · RELEASE · LIFT
```

**`TOUCH` from travel height** takes, onto an empty floor, 2.66 s (5 mm/s all the way: 8.26 s); onto a half-full
pocket 1.90 s (5.21 s); onto a full pocket 1.14 s (2.16 s) `[derived: simulation/twin/movetime.py's limits and
planner, finding T-0137; all assumed until B-002]`. The time no longer depends on `EXPECT`. **`EXPECT` is optional**
and only narrows the bound: with it a dead switch is found 5.0 mm under the expected stack, not 2.0 mm under the
floor. An `EXPECT` lower than the real stack is harmless (T-0109's fast approach made it a crash; T-0137 removed
that). If the stack has lost more than 5.0 mm (16 cards) since, the touch fails with "No trigger"; then `HOME` and
`TOUCH` without `EXPECT`, which searches down to the floor. A second "No trigger" means the switch has failed.

**A trip far above the expected stack** (in the mouth, 37.8 mm above an empty floor `[derived: simulation/twin/params.py
POCKET_MOUTH_MM]`) means something is in the way: a card lodged in the mouth, or the held card stopped on it. The
cup met it at 20 mm/s at most with its switch live, and the lift stopped on the trip. Deciding what it is stays with
the service (`STATE_MACHINE.md`).

**The second touch** (`STATE_MACHINE.md` section 1: a first disagreement with the expected height is not believed).
Send `TOUCH` again; the firmware backs off 3 mm and touches once more. `TOUCH SAMPLES=3` is a different check: it
tells the service the touches agree **with each other**, which the firmware can judge, not that they agree with the
catalog, which only the service can. Use it where repeatability itself is in doubt (calibration, B-002), and on
every touch if B-002 puts touch noise in TH-H2's middle band (0.030 to 0.050 mm): the mean of three has 0.58 of
one touch's noise and costs about 1.6 s a touch `[derived from assumed: lanes/qa/thresholds.md section 5]`.

### 2. What the service reads

| Value | Where | Meaning |
| --- | --- | --- |
| Touch height | `gcode_macro _CC` variable `touch_z` after `TOUCH` or `CAL_TOUCH` (since T-0109; **not** `probe.last_probe_position`, which is now in a frame shifted for the length of the probe) | Z_motion at which the switch tripped: 0 is the lift's home at the top of the tower, so heights are **negative** (section 5). The service converts it to a height above the pocket floor with its own per-pocket floor table (section 6, item d) |
| Homed axes | `toolhead.homed_axes` | `xyz` when positions can be trusted. Anything less means `HOME` first: after a restart, after a failed `HOME`, and after the firmware has released the motors on idle. **One exception:** after a probe error (section 3 b) it still reads `xyz` though the lift's frame is shifted; every motion command then answers `E_NOT_HOMED` until `HOME`, so go by that answer |
| Firmware state | Moonraker `/printer/info`: `ready`, `startup`, `error`, `shutdown` | See section 3 |
| Its reason | `state_message` of the same answer | Klipper's own words, several lines. Two phrases in it choose the restart (section 3 c), and the app shows it with the fault `shutdown` (ICD-04 2a `fault_message`, T-0349). Take both from one answer |
| Cup switch now | `QUERY_PROBE` | "triggered" or "open"; lets the service check the cup is free before a move |
| Column count | `gcode_macro _CC` variables `wall_columns` and `wall_travel` after `MEASURE_WALL` | 2, 3 or 4, and the travel from the well to where the switch was first read pressed, mm (never short of the trip, at most 0.5 mm past it). `wall_columns` is 0, and `wall_travel` with it (T-0299), before a `MEASURE_WALL` since start-up (every firmware restart included) and after the cover loop opens; while 0, every X move is held to the two-column starter (section 1, T-0223) |
| Saved calibration | Klipper's `save_variables` object, field `variables`: `p<id>_dx`, `p<id>_dy`, `l<level>_dz` | What `SET_POCKET_OFFSET` and `SET_LEVEL_OFFSET` have stored, loaded from disk when the firmware starts `[verified: https://www.klipper3d.org/Command_Templates.html, 2026-12-23]`; a name that is missing counts as 0. The macros read the same object. The service compares it with its record before every count of the wall and sends again what is missing or different (section 6 b, "Restore"; T-0323). Ask Moonraker `GET /printer/objects/query?save_variables=variables`; the values are at `result.status.save_variables.variables`, as numbers, right after the command and again after a firmware restart `[measured: CI job 158274648535, Klipper v0.14.0 and Moonraker v0.11.0 as installed, a simulated board; T-0340]`. Nothing stored reads `{}`. **While the firmware is in the state `error` it reads `null`, with HTTP 200**: read it only in the state `ready`. The service takes `null` for "not known", never for "nothing stored": it stores and sends nothing, and reads the firmware's state (T-0349) |
| Track motor slips | `save_variables`, field `variables`, name `track_slips` (missing counts as 0) | How often `HOME` has found that the track motor lost steps (section 4, "A stalled track motor"; T-0369). It only goes up, and is kept across restarts. **Higher than when the wall was last calibrated in full: calibrate it again.** Lower (the variables file was lost): take the new number, nothing follows from it. The service reads it after every `HOME` it sends (T-0390) and after every travel that changed level (T-0519) |
| Pump asked to run | `gcode_macro _CC` variable `grip` | 1 from `GRIP` until the end of `RELEASE` (after its 300 ms wait), 0 otherwise. It follows the commands, not the pump: the firmware's own record, because the pin's value lags (below). **0 after every firmware start or restart**, as the pump's output is (`value: 0`); after a `shutdown` it still says what it said, though the pump is off. The service measures the air's pressure only when it reads 0, just before a `GRIP` (`software/service/moonraker.py`, `_zero`; T-0395); `null`, or no answer, counts as "not known" and measures nothing. A rename in `machine.cfg` turns two tests red: `test_the_firmware_says_when_the_pump_is_off` (`software/service/test_pi_inputs.py`, `service`) and `test_every_cc_variable_section_2_names_is_in_machine_cfg` (`simulation/twin/test_icd.py`, `sim twin`) (T-0405) |
| Cover loop | `gcode_button cover_loop` `state`; `QUERY_BUTTON BUTTON=cover_loop` | `PRESSED` = the loop is open (a lid, a back cover or the end cap off, a column apart), `RELEASED` = closed (ICD-02 section 6) |
| Wall-end switch | `gcode_button wall_end` `state` | `PRESSED` with the cart's lever on the striker. Only `MEASURE_WALL` acts on it |

Vacuum is **not** read through the firmware: the sensor is on the Pi's I2C bus (ICD-02 section 3). Tray switches
likewise. Do not read `output_pin pump` to learn whether the pump runs: the value lags the command
`[measured: CI job 145165286244, a macro read 0 straight after GRIP]`.

### 3. Errors

Three kinds. **Tell a shutdown from the rest by the firmware state, not by text.**

**(a) Refused by a command.** The firmware is still `ready`, nothing has moved, the pump is as it was, a held card
is still held. One exception: `E_WALL_COUNT` comes after `MEASURE_WALL` has moved the cart, which is back in the well
(or, if the cover loop opened during the search, left where it stopped, with `E_COVER_OPEN`). Klipper wraps the name: the message reads

```
Error evaluating 'gcode_macro TOUCH:gcode': gcode.CommandError: E_NOT_AT_POCKET
```

`[measured: CI job 145165286244; the wording is in Klipper v0.14.0 klippy/extras/gcode_macro.py]`. So the service
**searches the message for one of the names below**; the name is not at the start, and the macro named may be an
internal one (`_GOTO`). A name may be followed by a few words of detail.

| Name | Meaning |
| --- | --- |
| `E_NOT_HOMED` | A move was asked for before `HOME` |
| `E_HEAD_DOWN` | Sideways travel asked for with the head down |
| `E_NOT_AT_POCKET` | `TOUCH` asked for when the cup is not over a pocket (also straight after `CAL_TOUCH`) |
| `E_UNKNOWN_POCKET` | `POCKET` is not in the wall, is the photo station or the camera bay (no floor), or is not a tray where a tray is needed |
| `E_CARD_HELD` | `TRAY_RELEASE` or `CAL_TOUCH` asked for with the pump running |
| `E_BAD_PARAMETER` | A parameter is out of its range |
| `E_REACH_LIMIT` | With a card held, a move would take the cup past the held-card reach limit (section 1) |
| `E_COVER_OPEN` | A motor would move with the cover loop open (section 4). Checked first. After the loop closes, `E_NOT_HOMED` until `HOME` |
| `E_WALL_COUNT` | `MEASURE_WALL` found no whole column count: no trip (the end cap is missing or the wall-end switch failed), a trip outside every window, or the switch pressed before the cart moved (on the striker already, or its wire broken: it is wired normally closed, `^PA1`). The detail words say which. The cart is back in the well and still homed (re-homed by `HOME` after no trip or a trip outside every window, T-0223); the wall stays unmeasured, so moves stay held to the starter; a person must look |

**(b) Klipper's own command errors.** No `E_` name. The firmware is still `ready` and the pump is as it was, but
the head **has moved**. These are the ones a named command can produce `[measured: each string found in the pinned
Klipper source by simulation/klipper/facts.sh on every CI run]`:

| Message contains | When | Afterwards |
| --- | --- | --- |
| `No trigger on … after full movement`, in reply to `TOUCH` | `TOUCH` reached its bound and the switch never tripped (the first draft's `E_NO_TOUCH`). Without `EXPECT` the bound is 2.0 mm below the empty floor; with it, 5.0 mm below `EXPECT` (section 1) | Head at the bound. Every motion command (`PARK`, `GOTO_POCKET`, `GOTO_STATION`, `TOUCH`, `CAL_TOUCH`, `LIFT`, `TRAY_RELEASE`) refuses with `E_NOT_HOMED` until `HOME`; `GRIP`, `RELEASE`, `LIGHTS`, `SET_POCKET_OFFSET` and `SET_LEVEL_OFFSET` still work. The same after a `CAL_TOUCH`'s probe error. Without `EXPECT`: treat the switch as failed, stop. With it: `HOME`, then `TOUCH` without `EXPECT` |
| `Probe triggered prior to movement` | `TOUCH` with the switch already pressed, or its wire broken (it is wired normally closed). From travel height it can also come from the measuring probe, when the cup met something so close under travel height that the rise (capped there) did not release the switch | The probe that refused moved nothing (the finding probe before it may have); `HOME` needed before anything else |
| `Probe samples exceed samples_tolerance` | `TOUCH SAMPLES=n`: the touches spanned more than 0.15 mm twice running (0.73 % of three-sample touches at 0.050 mm noise `[derived from assumed]`) | Head down on the stack; `HOME` needed |
| `No trigger on … after full movement` or `Endstop … still triggered after retract`, in reply to `HOME` | `HOME` could not find a switch (the first draft's `E_HOME_FAILED`). `still triggered after retract` is also a home switch's broken wire or lost plug: the switches are wired normally closed and read `^PIN` (ICD-02 section 2), so a broken wire reads pressed at rest (T-0244) | **Klipper switches the motors off** `[measured: klippy/extras/homing.py, printed by CI job 145172076331]`; position unknown; a person must look |
| `No trigger on stepper_x after full movement` or `Endstop stepper_x still triggered after retract`, in reply to `GOTO_POCKET`, `GOTO_STATION`, `TRAY_RELEASE` or `CAL_TOUCH` (T-0494) | The look at the track on a level change (section 4) did not find the X switch: the cart never reached the tower, or the switch or its wire has failed. **It says nothing about the cup's switch.** The search takes about 36 s `[measured: live_track.py, a simulated board]`, 38.6 s at most, which section 3 (c) allows for these four | As after a failed `HOME`: motors off, `E_NOT_HOMED` until `HOME`. The lift has not changed level, nothing is on the cup, and the next `HOME` that ends adds 1 to `track_slips`. The service treats it as a failed `HOME` and counts the calibration as lost at once (T-0519) |
| `Move out of range`, `Must home axis first` | Should not happen through the named commands: a calibration offset pushed a pocket outside the travel, or a bug | Nothing moved |

**(c) Shutdown.** State `shutdown` or `error`: lost communication (`Lost communication with MCU`), a driver
fault, emergency stop (`Shutdown due to webhooks request`). Pump, valve and lights go off, so the card is dropped,
and position is lost. Recovery is `POST /printer/firmware_restart`, then `HOME`. **One exception: a board that only lost its
USB cable does not know it.** With its power kept, its outputs stay as they were, so the pump runs and a card stays on the cup
until Klipper reaches the board again; either restart then switches them off `[measured: CI job 158687557702, one output of
Klipper's Linux-process board; T-0349]`.

**Which restart, and when** (T-0349; the service's `motion.next_restart`). Moonraker has two: `POST /printer/firmware_restart`
resets the board and starts Klipper again; `POST /printer/restart` only starts Klipper again, and Klipper then sets every
output to its starting value.

| The state is | And `state_message` | Send |
| --- | --- | --- |
| `startup` | – | Nothing: wait. Klipper looks for its board for 90 s before it gives up `[measured: CI job 158660945731, 91.4 s at most]`, so the service waits up to 120 s for one start `[derived from measured]` |
| `shutdown` | ends `Printer is shutdown` | `firmware_restart` |
| `shutdown` | the same, but an emergency stop came while Klipper was starting: it has not read `ready` since its last restart, so it may not know the board's reset command yet | `restart`, as `error` (T-0353, T-0381) |
| `shutdown` | ends `Error configuring printer` or `Printer is halted`: Klipper never started, and an emergency stop came after | As `error` |
| `error` | `Can not update MCU 'mcu' config as it is shutdown`: the board is there and still shut down | `firmware_restart` |
| `error` | `mcu 'mcu': Unable to connect`, after a restart or a wait: there is no board | Nothing: a person must look |
| `error` | anything else, `Failed automated reset of MCU 'mcu'` and a damaged file (below) included | `restart` |

Repeat until `ready`, each row at most once; `HOME` next, and the count of the wall is gone. So **a board that was unplugged
and is back needs one or two requests**, by what happened to it meanwhile `[measured: CI job 158676619040, Klipper v0.14.0, its
Linux-process board, a cable that could be pulled]`:

| The board | Cleared once the cable is back (state `shutdown`) | Cleared too early, then again (state `error`) |
| --- | --- | --- |
| Kept its power and ran on | `firmware_restart` (`Failed automated reset`: the reset could not be sent), `restart` | `restart` |
| Kept its power, and had shut down | `firmware_restart` (`… as it is shutdown`), `firmware_restart` | `restart` (`… as it is shutdown`), `firmware_restart` |
| Lost its power too | `firmware_restart` | `restart` |

**Every request has a time limit**, and one that gets no answer in it ends in the service's fault `link_lost`, with nothing more
sent (T-0349). The client reads Moonraker's own refusal while Klipper restarts as `startup`, not as no answer. That refusal has two forms: code
503 (`Klippy Host not connected`, `Klippy Disconnected`), and, **after Moonraker itself has started and until it first reaches
Klipper, `-32601` (`Method not found`) for every `printer.` method** `[measured: a local run of the pinned versions, 2026-12-23, T-0353]`. An emergency stop so
refused is sent again until a Klipper takes it, for its 10 s: Moonraker may be the one that restarted, with Klipper still moving.

| Request | Limit |
| --- | --- |
| A status read or an endpoint | 10 s `[assumed]`: it moves nothing and is answered at once or never |
| A command | 30 s `[assumed: STATE_MACHINE.md section 4]` |
| A travel that may look at the track (`GOTO_POCKET`, `GOTO_STATION`, `TRAY_RELEASE`, `CAL_TOUCH`) | 60 s `[derived from assumed: 38.6 s at most, a switch never found from the far end of a four-column wall; T-0519]` (section 4, "A stalled track motor"). `PARK` does not look |
| The homing (`HOME`) | 60 s `[derived from measured: 46.4 s from the far end of a four-column wall, the lift down, CI job 158810346275; T-0353]`. From the far pocket of any wall it takes longer than 30 s |
| The count (`MEASURE_WALL`) | 150 s `[derived from assumed: T-0281]` |

**The state `error` is not always a shutdown: Klipper may not have been able to start.** `/printer/info`'s
`state_message` says why. Two cases, both `[measured: CI job 158274648535, a simulated board; T-0340]`:

*A damaged variables file.* Klipper writes `~/printer_data/config/card-catalog-variables.cfg` in place, whole, at every
`SAVE_VARIABLE` (twice for a pocket, once for a level), so power lost during a calibration can leave it cut short.

| The file is | Klipper | What it then holds |
| --- | --- | --- |
| Missing, or empty | starts, `ready`; makes an empty file if it is missing | Nothing (`{}`): every offset counts as 0 |
| Cut between two lines | starts, `ready`, no message | The lines that are left |
| Cut inside a number (`0.35` to `0.3`) | starts, `ready`, no message | **The shorter number**, which is nearer 0 than the true one or equal to it (values are stored to 0.001 mm, so never in the form `5e-05`) |
| Cut inside a name, after the `=`, or inside the first line; or filled with zero bytes | **does not start on it**: `error`, `Unable to parse existing variable file` | – . At the next power-on the file is moved aside, and it is as if missing (below) |

**All of them mend themselves when the power comes back** (T-0348). Before each new Klipper process, the `klipper` service
runs `check-variables.py` (`release/firmware/`, installed by `install.sh`). It reads the file as Klipper does, and one that
Klipper would refuse is moved to `card-catalog-variables.cfg.damaged` beside it, or to `.damaged-2`, `-3` and so on when
that name is taken: no damaged file is overwritten or deleted. Any other file is left as it is. Klipper then starts with
nothing stored, and the service, which compares every value with its record before it counts the wall (section 6 b,
"Restore"), sends its record again. No calibration is needed unless the record is lost too. A check that fails, or hangs
(it is ended after 30 s `[assumed]`), never keeps Klipper from starting `[measured: CI job 158920725942, a simulated board]`.

**What the person does:** nothing after a power cut. If the app shows the fault `shutdown` with this message all the same, turn
the machine off and on, and clear the fault if it still shows. Clearing it alone does not help: `firmware_restart` and `POST
/printer/restart` keep the same Klipper process, so the check does not run and the state is `error` again.

*No serial port at the board's path* (its USB cable is out, or it has no power). `firmware_restart` asked for in the
state `error` then fails inside Klipper before it closes Moonraker's connection: Klipper starts again, but **Moonraker
answers no request about Klipper from then on**, `/printer/info` included, until the Klipper process itself is restarted
(`sudo systemctl restart klipper`, or power off and on). With a port there it answers, `ready`. `POST /printer/restart`,
which does not reset the board, answered in the state `error` with no port. So the service sends `restart` in the state
`error`, and `firmware_restart` there only once the board has answered (the table above; T-0349). After a `shutdown`,
`firmware_restart` works as above, also with the cable out: Klipper then looks for the board for 90 s and ends in `error`
`[measured: CI job 158660945731]`.

Emergency stop is Moonraker's `POST /printer/emergency_stop`, never `M112` through the script endpoint, which
"will not immediately stop the printer" `[verified: same Moonraker page, 2026-12-01, by T-0015]`.

### 4. Rules the firmware keeps

| Rule | Why |
| --- | --- |
| The service refers to pockets by id. Nominal centres (ICD-01 section 2) are computed in the firmware; calibration offsets live in its saved variables, written with `SET_POCKET_OFFSET` (section 6) | Keeps coordinates out of normal running (call C-60); the alternative is the service sending coordinates. Only `CAL_TOUCH`, during calibration, takes an offset from a pocket |
| No sideways move with the head below travel height | The beam and a held card clear the pocket walls by 2 mm only at travel height (ICD-01 section 5) |
| A level change happens only in the well | ADR-0016: nothing else is tall enough |
| **The carried-card travel rule** (T-0122). **Keyed on the pump** (after `GRIP`, before `RELEASE`): the track moves, and the lift changes level, only with the cup at or behind **Y_motion 10.75**, the rear-row centre (10.0) plus the 0.75 mm placing budget `[assumed]`. `GOTO_POCKET`, `GOTO_STATION` and `PARK` keep it themselves: a cup forward of the line is first drawn back along the beam to the rear-row centre, the track and lift move with Y held, and a target forward of the line is reached last, along the beam. Along one column, or with the pump off, the path is as before (one diagonal). It costs a carried travel between storage pockets **0.63 s on average, 1.35 s at most** `[measured: Klipper v0.14.0 planner clock, simulation/klipper/carry_clock.py, 812 travels, T-0122]` (ADR-0016 Amendment 1 and the twin: 0.64 s, 1.37 s `[derived]`) | ADR-0016 Amendment 1 (finding T-0093): the webs that stiffen an upper bin's front shelf stand between the front pockets, so a card carried sideways along the front row would hit them. **The same line in two frames**: bin y 144.75 (ADR-0016 and cad's `verify()`, finding T-0121: rear-row centre 145.5 **− 0.75**, since bin y grows toward the corridor) is motion Y 10.75 (`movetime.RULE_LINE_Y_MM`: 10.0 **+ 0.75**, since motion Y grows toward the front). The corners are `simulation/twin/movetime.travel_path`'s; `test_macros.py` holds the macros to them |
| `HOME` raises the lift until its **upward-facing home switch** trips on whatever is above it, steps down 1.0 mm, homes the head along the beam, homes the track into the well, and there raises the lift to the top of the tower, which is its zero. **It keeps the carried-card travel rule by its order**, pump on or off: the reach homes to Y 0, behind the rule's line, before the track moves (`[homing_override]`: `G28 Y` before `G28 X`), and the lift changes level only in the well after both. `test_macros.py` holds homing to the rule and catches the two swapped (T-0201) | ADR-0020. After a power cut the cup may be inside a pocket (finding T-0059); the first raise is safe because the ceiling it could hit is what the switch feels. **Not everywhere** (ADR-0020 Amendment 1, T-0464): on the bottom level with the cart stopped half out of the tower (X −32.5 to 23 in the bin frame, 4.5 to 60 mm from home) the switch has nothing over it; the lift pushes on the first bin with 9 to 29 N, `HOME` fails with `No trigger on stepper_z after full movement`, and a person slides the cart into the tower. At every pocket column and bin seam it has a ceiling (drawn by T-0465). **Over-travel budget** (T-0129): Klipper halts a homing move without decelerating, so the lift stops at most **0.20 mm** past the trip at the 10 mm/s first approach and 0.11 mm at the 2 mm/s second `[derived from assumed: lanes/fw/home_overtravel.py; Klipper v0.14.0 endstop sampling verified]`, against the switch's **0.55 mm** over-travel and the **0.9 mm** left over the band at the trip (ADR-0016 Amendment 4 D4). Worst corner of the sweep, with mech's relief under a bin above of up to **0.37 mm** (T-0198, read from `lanes/mech/lift_tolerance.py` `RELIEF_BIN`; fw had assumed 0.3): 0.35 mm left on the switch, **0.13 mm** on the band. It holds only if the switch is **set from the open side** (raised in its slots until it first trips, never lowered until it releases: that marks the release point and costs up to the lever's 0.5 mm movement differential, leaving −0.37 mm) and the first approach stays at or under **12 mm/s** (12.56 exactly, rounded down; T-0249, was 18 with the 0.3 relief) `[derived from assumed: python3 lanes/fw/home_overtravel.py]`. `test_macros.py` fails if `machine.cfg`'s first approach is over that ceiling or section 5 quotes another. **The ceiling switch (`Z_STOP`) is read only by `G28 Z`** (T-0255): its one line in `machine.cfg` is `[stepper_z]`'s `endstop_pin`, with no `QUERY_ENDSTOPS` and no `gcode_button` on it, because the hinge lever may ride pressed at travel height under a lid (T-0228) and a reading there would say "tripped"; `lanes/mech/section_check.py` fails if that changes. `homing_retract_dist` (2) stays at **1.05 mm or more** (the switch's 0.55 over-travel and its 0.5 movement differential), so the retract releases it before the second approach. **`HOME` begun with that switch already pressed** and working: Klipper's first approach ends at once (only the second approach is checked for no movement), the lift retracts 2 mm and homes on the second approach, so `HOME` goes on rather than refusing; it ends `Endstop stepper_z still triggered after retract` only if 2 mm does not release the lever `[verified: Klipper v0.14.0 klippy/extras/homing.py Homing._do_home_rails, read 2026-12-13]`. `test_macros.py` `test_home_begun_with_the_ceiling_switch_pressed` holds the macros to it, and `test_klippers_own_homing_with_the_switch_pressed` runs that Klipper code itself with `machine.cfg`'s speeds and retract (T-0293) |
| After `HOME` fails, after idle and after any restart, nothing moves until `HOME` succeeds | So the lift is always re-homed before a `TOUCH` is trusted after its motor has been off: a lift that sinks 0.5 mm unpowered reads as 1.6 cards (`lanes/qa/thresholds.md` TH-P11) |
| **The cover loop** (T-0169; ADR-0018, ADR-0027 section 6, ICD-02 sections 2 and 6: `gcode_button cover_loop` on `^PA0`, open = `PRESSED`). **No move starts while it is open**: every command that moves a motor refuses `E_COVER_OPEN` before anything else (one exception, which the service never sends: `CHECK_MOTOR`, section 1, whose 5 mm a person has to see with covers off). A command already running finishes (Klipper plans a macro whole) and the head then holds where it is, motors on, pump as it was. When the loop opens the head counts as not homed and the measured wall as unknown: after it closes nothing moves until `HOME`, then `MEASURE_WALL` | A person's hands may be inside; a column may have been added or taken off (ADR-0027 section 3) |
| **An unmeasured wall is the starter** (T-0223). Until a `MEASURE_WALL` has succeeded since start-up or since the cover loop last opened, no X move goes past the two-column starter's last pocket column + 3.0 mm (436 mm) | A wall is never shorter than the starter, so the cart cannot be sent onto the cap of a wall it has not counted (T-0169's limit was `cols`' three columns: on a two-column wall a third-column pocket drove into the cap) |
| **A dead wall-end switch** (T-0223, T-0244). The switch is wired normally closed and read `^PA1` (pull-up, no invert; ICD-02 section 2): **a broken wire or a lost plug reads pressed, and `MEASURE_WALL` refuses it before the cart moves** (`E_WALL_COUNT wall-end switch pressed before the cart moved`). What is left is a switch that never trips: its contact stuck closed (welded) or its lever broken off or bent clear of the striker. `MEASURE_WALL` then searches every window to the last possible striker's (four columns, 880 mm), ends `E_WALL_COUNT no trip` and goes back by `HOME`. On a shorter wall it meets the cap on the way, **never at travel speed**: by a 0.5 mm step at **22.4 mm/s** at most, or by a run between windows at **40 mm/s** at most (the search speed); then it is held there stalled while the rest of the search is commanded, **up to 451 mm** of travel, at the search speed. The worst cases: 40 mm/s with the striker 8.5 mm long on a two-column wall and the motor meeting the cap's wall; 451 mm with the striker 9.9 mm short and the lever's switch bottoming out first `[derived from assumed: test_macros.py test_a_dead_switch_meets_the_cap_no_faster_than_the_search_speed; max_accel 1000 mm/s²; hard stop 0.55 mm (D2F over-travel) to 3.0 mm (motor to cap wall, ADR-0027 Amendment 1) past the striker]`. | Stock Klipper cannot stop the track on this switch outside homing (T-0169), and a switch that never closes cannot be told from a longer wall. Bounding the speed and re-homing is what the firmware can do; the force at a stall is the track motor's (0.8 A, about 24 N at the pinion `[derived from assumed]`, T-0169) |
| **One-sided arrival on the rack** (ADR-0027 Amendment 1, T-0224). Backlash between pinion and printed rack is drawn at 0.45 mm (0.20 to 0.70) `[derived from assumed]`. **The last track move into every pocket, the photo station and every `CAL_TOUCH` point is to the right**, the side `MEASURE_WALL` meets its switch from. `_GOTO` (so `GOTO_POCKET`, `GOTO_STATION`, `TRAY_RELEASE`, `CAL_TOUCH`) passes a target left of where its track move starts by **1.0 mm** (`_CC.arrive_over`, longer than the most backlash, 0.70 `[derived from assumed]`) and comes back; with a card held and the target forward of the rule's line the return is made before the reach goes out, so the travel rule holds. One threshold, 1e-6 mm (`movetime.ARRIVE_EPS_MM`), decides both "the track moves" for the travel rule and "the target is left of the cart", so every overshoot with a card held is drawn back first, however small the step (T-0263). A level change starts out from the well, so it always arrives moving right. The well is reached moving left (`PARK`, `HOME`, `MEASURE_WALL`'s return); the next arrival is then to the right. The corners are `movetime.travel_path`'s; `test_macros.py` holds every pocket to every pocket at four columns, pump on and off. It costs **2.7 s per 100 cards filed** at three columns (2.4 at two, 3.0 at four), **0.15 % of Q-008's 30 minutes** `[derived from assumed: simulation/twin/TIMES.md]` | Placing along the wall is 0.24 mm with one-sided arrival and 0.94 mm (over ±0.75) without (ADR-0027 Amendment 1). With every arrival from one side the backlash is the same at each and the calibration (made from the same side) takes it up; the twin leaves it nothing at any pocket (`test_wall_width.py`) |
| After 600 s with no command the head parks (if it is up: at its level's travel height **with the level's offset**, T-0210) and the motors and lights switch off. Once parked it runs `HOME` first, in the well (about 7 s `[measured: CI job 158966526841, a simulated board]`), to look for a stall (next row). **Never while the pump runs**: after `GRIP` the motors stay on until `RELEASE`. **The 600 s also run while the cover loop is open** (a column going on or off): the motors then let go where they are, and nothing is lost by it, because the open loop has already made `HOME` the next move (ADR-0027 Amendment 5, T-0369) | Klipper de-energises an idle machine (finding T-0015); a card held over an open tray waits for a person with no time limit (finding T-0059) |
| **A stalled track motor** (T-0369). A jammed cart stalls the motor and nothing says so: no command fails. `HOME` compares the motor's own step count where the X switch trips with the count at the `HOME` before (Klipper's `[endstop_phase]`, `last_home.stepper_x.mcu_position`). A stall loses whole pole pairs, 64 microsteps or 1.25 mm `[derived]`; from **32 microsteps (0.63 mm)** on `HOME` adds 1 to `track_slips` (section 2). It also adds 1 when an earlier `HOME` never found the X switch. `HOME` itself succeeds and nothing is refused. **Not seen:** a jam that turns the bridge without the motor losing a step; a stall followed by an open cover for 600 s, or by a restart, before the next `HOME`. So **after a `HOME` that failed with `No trigger on stepper_x`, the service counts the calibration as lost itself** (T-0390): a person may switch the machine off before the next one. **When the service sends `HOME` to look for a stall** (T-0489): after every answered jam, before it checks the answer; before a job's first card; and after every 100 cards since the last `HOME` `[assumed: finding T-0520; settled by B-002 step 58 and B-007 step 4.3 together]`; always with nothing on the cup (`STATE_MACHINE.md` section 15). **The firmware also looks by itself, on level changes** (T-0494; ADR-0027 Amendment 6): the cart is at its switch then anyway, so on every **fifth** level change made with the pump off (`_TRACK.look_every`; 0: never; any count starts the five again) it homes the track alone, before the lift moves. That takes about **1.2 s** `[measured: live_track.py, a simulated board]`, compares the same count with the same limit and adds to the same `track_slips`, and from there on the cart is where the firmware has it. A stall is so found within 5 such changes, at most 12 cards of a filing, up to 43 of a 40-card list (its digs counted) and up to 64 when all its cards lie on the top level `[computed from assumed: finding T-0520]`. The command itself succeeds, unless the switch is not found (section 3 b). `track_slips` can therefore go up without a `HOME`, so the service also reads it after every travel that changed level (T-0519) | The jam may turn the cart bridge, up to 0.8 mm at the front row (finding T-0336), against ±0.75 mm for placing. The pockets' offsets are then wrong, while every height still reads right, so the service cannot notice. The count proves nothing once the motors have been off (the cart can be pushed), so it starts afresh then |

### 5. Starting values

Z is measured from the lift's home at the top: travel height of level *L* in a wall of *N* levels is
−1.0 − 100 × (*N* − 1 − *L*) + *dz*, where *dz* is the level's `SET_LEVEL_OFFSET` (0 until calibrated; saved variable
`l<L>_dz`). Every command that computes a travel height uses it: `HOME`'s last step, `PARK`, `GOTO_POCKET`,
`GOTO_STATION`, `TOUCH`, `CAL_TOUCH`, `LIFT`, `TRAY_RELEASE` and the idle timeout.

| Setting | Value | Tag |
| --- | --- | --- |
| X `rotation_distance`; steps per mm at 16 microsteps | 62.61 (20 pinion teeth × 216 / 69 mm a rack tooth = 62.609); 51.11, 0.0196 mm a microstep | [derived] ADR-0027 section 1 (T-0169). Rounding: 0.018 mm over 870 mm |
| Y `rotation_distance`; steps per mm at 16 microsteps | 32 (a GT2 belt, 2 mm a tooth, on the NEMA 11's 16-tooth pulley); 100, 0.01 mm a microstep. Was 40 (a 20-tooth pulley) until T-0201 | [derived] ADR-0016 Amendment 3 C3, pulley drawn by T-0168 (`cad/bought/gt2_16t.py`); `test_macros.py` reads its teeth and pitch |
| Z `rotation_distance`; steps per mm | 8 (fallback screw: 2); 400 (1600) | [derived] ADR-0012 |
| X `position_max` | 880 = 865 (four columns' last pocket column) + 5 (striker) + 10 (`MEASURE_WALL`'s window). One limit for every width; the macros hold a move to the wall: its last pocket column + 3.0 (`_CC.x_over`: 436, 652, 868 at two, three, four columns), the starter's 436 until the wall is measured (T-0223) | [derived] ADR-0027 sections 6 and 7 (T-0169); striker gap [assumed] |
| `MEASURE_WALL` search: window, step, settle, speed | ±10 mm about each striker; 0.5 mm; 20 ms still before each reading; steps and runs between windows at 40 mm/s (`_CC.f_wall`), the run to the starter's window at 200 mm/s (T-0223) | window [derived: ADR-0027 section 6's 10 mm remainder]; step [derived: half of Amendment 1's "within about 1 mm"]; settle and speed [assumed]; the board polls the switch every 2 ms `[verified: Klipper v0.14.0 klippy/extras/buttons.py QUERY_TIME, read 2026-12-09]` |
| Y `position_max` | 120 = 117 + 3 overtravel | same |
| Z `position_max`, `position_min` | 0, −144.3 = −(1.0 trip + 141.3 + 2.0 overtravel) | [derived] ADR-0016, ADR-0020; trip and overtravel [assumed] |
| Travel heights, MVP | −1.0 (top level), −101.0 (bottom level) | [derived] ADR-0020 |
| Lowest touch (empty pocket, bottom level) | −142.3 | [derived] |
| `TOUCH` bound below a level's empty floor | 2.0 mm (−144.3 on the bottom level, −44.3 on the top) | [assumed] the overtravel of `position_min` (T-0109) |
| `TOUCH EXPECT=`: the probe goes at most this far below `EXPECT` | 5.0 mm | [assumed] (T-0109) |
| `TOUCH` from travel height: finding speed (`_CC.touch_fast`); rise before the measuring touch (`_CC.touch_back`) | 20 mm/s; 2.0 mm | [assumed] the fastest touch speed B-002 step 11 tries; 10 mm/s (the lift's homing speed) if the lift loses steps stopping on the switch from 20. The rise is `[probe] sample_retract_dist` (T-0137) |
| `samples_tolerance`, retries; `samples_result` | 0.15 mm (TH-H1, half a card), 1; the mean | [assumed] refused under 1 % at 0.050 mm noise (finding T-0137); follows TH-H1 if B-004 changes it |
| `SET_LEVEL_OFFSET` range (`_CC.dz_min`, `dz_max`) | −2.0 to +0.9 mm. A bottom level lowered by *dz* loses that much of `TOUCH`'s 2.0 mm bound: the probe never goes below `position_min` | +0.9 [derived: keeps the top level 0.1 mm under the ceiling switch's 1.0 mm trip; `test_macros.py` holds it]; −2.0 [assumed] |
| Held-card reach limit (Y_motion, from the front-row centre) | 108.2 (+1.2) | [derived: `cad/parts/retriever_envelope.py` what-if 4, finding T-0068]; `test_macros.py` imports it |
| `max_velocity`, `max_accel` | 200 mm/s, 1000 mm/s² | [assumed] finding T-0015 |
| `max_z_velocity`, `max_z_accel` | 50 mm/s, 300 mm/s² | [assumed] finding T-0015 |
| Touch speed | 5 mm/s | [assumed] finding T-0015 |
| Homing speed X, Y; Z first and second approach | 40 mm/s; 10 and 2 mm/s | [assumed]. Z first approach at most 12 mm/s for the over-travel budget (section 4) `[derived from assumed: python3 lanes/fw/home_overtravel.py, with mech's 0.37 mm relief, T-0198; T-0249]` (was 18 with fw's assumed 0.3 relief); the configured 10 is inside it, and `test_macros.py` `test_homes_first_approach_is_under_the_overtravel_ceiling` holds the two together. The second approach is under the hinge lever's rated operating speed, 5 to 500 mm/s `[verified: https://docs.rs-online.com/0a7e/0900766b816cba97.pdf, 2026-12-09]`; kept until B-002 step 29b (d) shows whether it chatters (finding T-0129; TH-H6) |
| Motor run and hold current | ICD-02 section 2 states them (elec); `fw` writes them in the real board's pin file (`mcu-skr-mini-e3-v3.cfg`), which `fw-board` loads. Track X run 0.8 A, **hold 0.4 A** (T-0179); reach Y 0.5 A; lift Z 0.31 A; no hold current on Y and Z. Klipper sets 0.795 / 0.398, 0.490 and 0.306 A | values [assumed] until B-002 stage 2; what Klipper sets [derived: Klipper v0.14.0 `c9559fa` `klippy/extras/tmc2130.py` `TMCCurrentHelper._calc_current`, run on the pin file by `simulation/klipper/driver_currents.py` (`run.sh` step 5), T-0201] |

### 6. Calibration

Owned here since T-0098. The machine never runs from the drawings: a 0.2 % print error is 0.43 mm over one bin
(`lanes/qa/thresholds.md` TH-C1), and bins sit on shelves and clips that place them to a millimetre or two. It has
one sensor that can find a surface, the cup's contact switch (ADR-0002), so **everything is found by touch**; no
camera looks at the pockets and nothing is set by eye. The service runs calibration as a job (ICD-04, `POST /jobs`
kind `calibrate`); the firmware only moves and touches.

#### (a) What is calibrated

| | Quantity | Per | Found by | Kept in, written by | Repeated when |
| --- | --- | --- | --- | --- | --- |
| a | Lift zero | machine | `HOME`'s ceiling switch (ADR-0020) | not kept; found by every `HOME` | every `HOME`. If B-002 puts the home spread in TH-H4's middle band (0.06 to 0.10 mm), the service also touches the land beside pocket 8 after each `HOME` and subtracts the change from that pocket's calibration reading (about 3 s `[assumed]`) |
| b | Pocket centre, X and Y | every pocket with a floor; the station from its bin's fit (b-method below) | touching the lead-in slopes of the walls the head can reach (one Y wall; one or both X walls), then the bin's fit | firmware saved variables `p<id>_dx`, `p<id>_dy`, written by the service with `SET_POCKET_OFFSET` (C-60 kept) | first build; a bin taken off or a level re-stacked (that bin only); a failed verify (c); `track_slips` gone up (every pocket, section 4, T-0369) |
| c | Wall top | bin | one touch on the land beside a pocket | service database | with b. Sets d |
| d | Level travel height | level | highest wall top on the level (c) against nominal | firmware saved variable `l<level>_dz`, written with `SET_LEVEL_OFFSET`; the service's record (ICD-05 section 3.11) | with b |
| e | Pocket floor | every storage and scratch pocket | one touch at the drawn centre (step 4 below). It is the floor only where the pocket is **empty**; where it holds cards the touch meets the pile, and the floor kept is the earlier one, or the land less the drawn depth (the rule: ICD-05 section 3.11) | service database (ICD-05 section 3.11) | with b. A pocket that holds cards is checked touch against touch (ICD-05 section 3.8), never against the floor |
| f | Tray floor | each tray | as e, the tray seated and empty | service database (ICD-05 section 3.11) | with b. Between calibrations the tray's height, not this floor, is taken again by the first touch after every "seated" signal (ICD-05 section 3.8; TH-Y3, ±0.5 mm) |
| g | Tray centre, X and Y | each tray (each is its own part) | as b, the tray seated | as b | as b. Re-seating error (TH-Y1, ±0.7 mm) is left to the lead-in, which holds only if TH-P14 passes at 2.0 mm |
| h | Card thickness | one value | B-004 (bench) | service configuration | when B-004 reports; TH-H1 is half of it. 0.3048 mm until then `[verified: https://mtg.wiki/page/Card, 2026-12-01]` |
| i | Shelf sag | level, mm per card in the bin | B-005 (bench), or none | service configuration | default **0** `[assumed]`; set only if B-005 shows a rear-row floor moving more than 0.075 mm (half of TH-H1) between an empty and a full bin. With the land webs drawn it is 0.04 to 0.07 mm `[derived from assumed PLA, finding T-0093]` |
| j | Photo station | — | centre from b's fit of its bin; height is its level's travel height (d) | as b and d | with b. Picture focus is `vision`'s (ICD-06) |
| k | Tray-release press point (upgrade) | — | bench step 26 | config `tray_dx`, `tray_dy`, `tray_press` | not in the MVP |

#### (b) Finding a pocket's centre

This is the procedure the machine runs, command by command (T-0260). **The job is the service's**
(`software/service/calibration.py`, T-0226; ICD-04 `POST /jobs` kind `calibrate`), a subclass of the twin's reference
job `simulation/twin/calibrate.Job` (T-0131, T-0177, T-0216), whose geometry, touches and bin fit it reuses. Every
figure below is from running one of those two jobs on built walls in the twin (`as_built.py`), judged against the
twin's ground truth; `lanes/fw/calibration_sim.py` runs them (it was fw's own model of the method until T-0260 and
is retired; finding T-0260). No other statement of the method exists.

The pocket's lead-in (finding T-0057) is a 30° slope, 2.5 mm wide and 4.33 mm tall `[assumed]`, on all four
walls. With the cup offset toward a wall, its lip lands on that slope and the trip height says how far out it is.
Where both walls of an axis are touched, their midpoint cancels everything common to both: the lip radius, the
bellows giving on a slope, the slope's height. **The head cannot touch every wall** (T-0210, from T-0128's refusals,
T-0060's scan and T-0131's twin):

- **Y, every pocket: one wall.** The start 44.15 mm along Y lies outside the Y travel (0 to 120) for the back
  wall of a rear-row pocket (10.0 − 44.15 < 0) and the front wall of a front-row pocket (107.0 + 44.15 > 120). Each row
  reaches only the wall that faces the land between the rows: the rear row its front wall (+Y), the front row its
  back wall (−Y). The job does not know this in advance: it sends the touch and `CAL_TOUCH` refuses it
  (`E_BAD_PARAMETER outside the reach`), which ends that wall's search with nothing found and moves nothing.
- **X, the last pocket column: left-hand wall only.** Its right-hand wall lies outside the reach (649 + 31.45 > 652,
  the last column + `x_over`), and a peel post would land first there anyway (next bullet); the job never sends that
  touch.
- **X, the first pocket column: right-hand wall only.** The peel posts stand on the X axis 1 to 3 mm behind the lip;
  at an X wall with no pocket beyond it a post meets the land before the lip reaches the lead-in, a wrong reading that
  looks right (`cad/parts/pick_head.py` `scan_clearance`, finding T-0060). The job never sends that touch.
- **X, the second pocket of each column: left-hand wall for its centre** (T-0216). A rack joint is crossed between
  its two X walls (ADR-0027 Amendment 1, finding T-0177), so the right-hand wall is read from the next rack. Which
  rack a reading is on comes from the drawing alone (`params.rack_under_pinion`). The right-hand wall is kept as a
  reading of the joint for the bin's fit (step 5).

| Pocket column | X walls touched | X centre | Y wall touched | Y centre |
| --- | --- | --- | --- | --- |
| First (0: the station's column, the bay, the trays) | right-hand | that wall − (*h*ₓ − *r*) | rear row: front (+Y); front row: back (−Y) | that wall ∓ (*h*ᵧ − *r*) |
| Second of a column, a joint between its walls (1, 4, 7, …) | both | left-hand wall + (*h*ₓ − *r*); the right-hand wall goes to the fit as a reading of the joint | same | same |
| Other middle columns | both | their midpoint; each gives a value of *r* | same | same |
| Last (3*N* − 1: 8 at three columns) | left-hand | that wall + (*h*ₓ − *r*) | same | same |

*h* is the drawing's half-width at the reference height (0.5 mm under the wall top): *h*ₓ = 32.45 + 2.5 − 0.29 =
34.66 mm, *h*ᵧ = 45.15 + 2.5 − 0.29 = 47.36 mm `[derived from assumed: T-0057's pocket]`. *r* is the cup's
effective radius at that height (lip, bellows give on a slope, slope angle together): for each pocket with both X
walls, *h*ₓ less half its X span; the job takes the **median of all of them**, and leaves out the second pockets' spans
when their median differs from the others' by more than 0.1 mm (a joint then sits inside them). It is a property of
the head, so one number serves the wall; a per-pocket radius was worse (finding T-0131). A run that measures no pocket with both X walls keeps the stored *r*. **A run on some
pockets only** (one bin again, a new column) **places them with the record's *r* and leaves the record's as it is, unless
its own pockets' *r* is more than 0.18 mm from it**: then the cup was changed, and it uses its own and writes that over
the record's (T-0323). With the same cup a bin's own *r* differs from the wall's by 0.11 mm at the 95th percentile and
0.16 at worst, and the bin's worst pocket is 0.23 mm at the 95th percentile with the wall's *r* against 0.27 with its
own. With a cup changed by 0.1 to 0.5 mm, 3 of about 2,000 bins end past 0.5 mm (0.53 at worst); a limit of 0.25 lets 43
past `[computed from assumed: python3 lanes/app/part_run_r.py, 100 walls a case]`. **After changing the cup, run a full
calibration**: a part run corrects only its own pockets.

**The job, in the order it sends commands** (nothing held, the three trays empty; a storage or scratch pocket may be empty
or hold any pile up to its 100 cards):

**The whole head comes down, not the cup alone** (T-0488, T-0516) `[computed from assumed: simulation/twin/test_calibration.py; the
head's outside from cad/parts/pick_head.py]`. Beside a wall the lip would reach the floor or a pile, but the rest of the head meets the
wall first. A post, a leg or the spring's tube then trips the switch, and the reading looks like a slope; in the front row, over an
empty or part-filled pocket, the cage lands and nothing trips, so the lift drives the head's body onto the wall. So **no search ever
lowers the cup beside a wall**: each starts on the wall's top and comes inward (step 4). In every touch of the job (wall top, floor, walls,
a pocket measured again) the lip then lands first, at every filling and with the drawn cup as with the swept ones.

**What lies in a pocket changes no offset, up to a full one** (T-0405) `[computed from assumed: python3
lanes/fw/calibration_sim.py --stored, 200 built walls; both jobs]`. With 0, 1, 50 or 100 cards in every storage and scratch
pocket the job makes the same touches and sends the same offsets to the last digit. For each pocket about 1.0 touches land on
what lies in it (the bare floor, or the top card), 6.6 on its slopes and 7.8 on the land. The one is the touch at the centre: about 0.0 of
step 4's wall searches come down on the pile, so none presses on its edge (T-0516; 1.3 a pocket before). This holds while the pile stays
clear of the slopes, whose foot is 33.5 mm above the floor. 100 cards are 30.5 mm, and a pile as high as 106 (32.3 mm) still changes
nothing. At 33.2 mm (109 cards) 32 walls of 200 stop and the rest are inside the bar; one as high as 112 (34.2 mm) stops the job on
every wall. Real cards bow, so 100 of them stand higher than 30.5: B-004's rule B deepens the pocket from 33 mm on, which is on
the right side of this limit.

1. **Ready.** The service has sent `HOME` and `MEASURE_WALL` before the job starts (its homing helper; T-0226, call
   C-1017). Until the wall is counted `CAL_TOUCH` refuses every pocket beyond the starter (section 1, "The measured
   wall"), so the column count, and with it which pocket column is last (3*N* − 1), is known before any touch.
2. **Wall tops** (row c). For every pocket measured: `CAL_TOUCH POCKET=<id> DX=36 DY=0`, the land half a column
   pitch to the right; for a bin's third pocket column, `DX=-36` (T-0516). The land to its right is half the next bin's (or, in the
   last column, out of reach): the cup rests there on the higher of the two bins, and a lower bin's walls are then lost or misread.
3. **Level heights** (row d). For each level, from its highest wall top: *dz* = that top − the drawn top (travel
   height − 41.3 + 37.8), held to `SET_LEVEL_OFFSET`'s −2.0 to +0.9; `SET_LEVEL_OFFSET LEVEL=<n> DZ=<dz>`. **A
   full run sends every level, changed or not** (T-0323). The service keeps each as soon as it is accepted (ICD-05
   section 3.11). A run on some pockets only takes the highest of this run's tops and the record's, never lowers a level,
   and sends only what it raises. **This order
   costs more than it saves** where pockets are empty `[computed from assumed: calibration_sim.py, T-0260]`: a level is raised by its
   *highest* bin, and the touch's bound (2.0 mm under the level's floor) moves up with it, so on a sagging shelf (wall
   tops sd 0.8) a low bin's floor falls past the bound **239 times in 200 walls** with levels set here, against 68
   with them set at the end (each a "No trigger" and a `HOME`, about 0.7 min a wall); with 100 cards in every pocket, never (T-0405). It does not change the X and Y
   result. Proposed back to `app` in finding T-0260; the twin's reference job already sets them last.
4. **Floor** (row e), then **walls**, pocket by pocket. The floor: `CAL_TOUCH … DX=0 DY=0`. Klipper's
   "No trigger" there (the floor past the bound) makes the job send `HOME` and record no floor; the service then keeps
   a floor by the rule of ICD-05 section 3.11. Never the photo station or the camera bay under it (refused
   `E_UNKNOWN_POCKET`). Then each of the four walls, in the order −X, +X, −Y, +Y, except the two
   never sent: **the first column's −X and the last column's +X** (a peel post would land first; above):
   - start **on the wall's top** (T-0516): 4.25 mm further out than where the drawn cup's lip (radius 6.5) would sit at mid-slope,
     which is `DX=∓31.45` or `DY=∓44.15`. A lip of 4.0 mm radius still meets the wall there with the pocket 3.0 mm off its drawing;
   - classify each trip: **floor** if under the pocket's touched floor + 1.0 (or, with no floor, 1.0 under the drawn
     slope's foot below the measured top); **land** if above the measured top − 0.5; else **slope**;
   - land: step **1.25 mm** toward the pocket's middle, until the first touch on the slope. The step is half the slope's width, so it cannot
     jump it. Only while no touch has met the land yet (a pocket further off than that): 1.25 mm outward. At most eight touches; none
     on the slope, or a floor after the land, ends the search with nothing found;
   - the first touch on the slope is followed by a second **0.8 mm** away: outward, up the slope, if the first is more than 1.9 mm below the
     wall top, else inward; if that one is not on the slope, 0.8 mm the other way;
   - a touch here that trips nothing ("No trigger") means the head's body stands on something: the job stops and names the pocket. It
     is not tried again;
   - **a tray's walls are read against its own floor's touch + 36.0 mm**, its drawn depth, where that is lower than the land beside it: that
     land is shared with parts which sit up to 0.5 mm higher or lower than a tray pushed shut (TH-Y3; T-0516). Cards left in the tray only raise the sum,
     and then the land is taken;
   - the wall is where the line through the two reaches **0.5 mm below the measured wall top** (near the top edge,
     which is printed in X and Y and so moves least with the slope's angle);
   - a touch refused `E_BAD_PARAMETER` (outside the reach) ends that wall's search with nothing found.
5. **Centres and fit.** *r* from step 4 (above), then each pocket's offset from its walls (the table). Then, bin by bin
   (each storage bin's six grid positions, the trays excepted):
   - **Check.** A pocket with no centre, or past ±3.0 mm, is measured again (steps 2 and 4 for that pocket); with four
     or more good, so is any more than **0.5 mm** from where the bin's other pockets put it. Up to **three** times. Then
     the job stops and names the pocket (a bin badly seated, a damaged lead-in, something across the mouth) when it still has
     no centre, is past ±3.0 mm, or is **more than 0.8 mm from there after the third reading** (T-0483; the farthest, when
     several are). One between 0.5 and 0.8 mm goes into the fit as it is. The stop is wider than the 0.5 mm because one
     pocket against a fit of the other five scatters more than the final fit: `[computed from assumed: python3
     lanes/sim/check_last_reading.py, 200 walls a case]` 0.5 would stop 4 sound walls of 200 at the assumed errors, 0.8 stops
     none. With one lead-in or one pocket out of place the worst pocket still accepted is **0.76 mm**; without this stop it
     is 1.94. A damaged wall that the job never reads (the table above) is not noticed.
   - **Fit.** The bin's measured pockets fitted to the drawing: least-squares affine from three or more, shift, turn
     and scale from two, a shift from one. Where the bin's pockets lie on two racks and there are five or more X
     readings (centres, and the second pockets' right-hand walls), X also takes **the joint's step** as one more
     unknown, kept only when it comes out at **0.2 mm or more** (T-0216).
   - **Every pocket of a bin with three or more measured takes the fit's value**, not its own reading (the fit
     averages the one-wall Y reads; finding T-0131). A bin with fewer (the station's bin has two: the scratch pockets)
     keeps its readings.
   - **Trays** (each its own part) are never fitted: each is measured until two readings agree within 0.5 mm, up to
     four readings, and takes their mean; none agreeing stops the job (T-0210: one misread wall otherwise passed
     silently, 3.3 mm on a tray at touch sd 0.070).
   - **The photo station** takes its bin's fit (from its two scratch pockets), on a run of the whole wall only. The bay
     takes nothing.
   - Any offset, read or fitted, past ±3.0 mm stops the job naming the pocket.
6. `PARK`, then `SET_POCKET_OFFSET POCKET=<id> DX= DY=` for every pocket and the station, rounded to 0.001 mm. The
   wall tops, floors, levels and *r* go to the service's record (ICD-05 section 3.11).

**The two runners.** The twin's reference job (`calibrate.Job`) is what `sim twin` sweeps and pins
(`test_calibration.py`) and what `sim e2e` replays through real Klipper (`simulation/e2e/test_wall_calibration.py`,
T-0216). It runs the steps above with three differences: it sends `HOME` and `MEASURE_WALL` itself (step 1); it touches
each pocket's wall top just before its floor and sets the levels after every pocket is measured (steps 2 and 3 move
to the end); and it reads a tray once and keeps that reading (no agreement re-reads). The two agree within 0.06 mm on
every statistic below at the assumed unknowns, at touch sd 0.070 and at a give unequal by ±0.6, on 200 walls (`python3 lanes/fw/calibration_sim.py
--compare`; the station within 0.15). The service's job costs about 45 more touches and 1.8 minutes, the trays'
re-reads `[computed from assumed]`.

**Verify** (cheap check; not yet in the service, proposed): one pocket per bin measured again; more than **0.3 mm** from
its stored centre → that bin is calibrated again. The service would run it after two jams or failed picks in one bin
within 50 moves `[assumed]` and on request. **Restore** (T-0323): if the firmware's variables file is
lost, cut short (section 3 c) or replaced by an older one (an SD card re-imaged), the firmware goes to every pocket's drawn centre at the drawn
travel heights and says nothing. So **the service compares the saved calibration (section 2) with its record (ICD-05
section 3.11) just before every `MEASURE_WALL`**, which it sends after every start, firmware restart and cover opening
before a job's first move over a pocket (a restart found in the middle of a job is compared at the next `GOTO_POCKET`). It sends `SET_LEVEL_OFFSET`, then `SET_POCKET_OFFSET`, for each value that is
missing or more than 0.0005 mm different; nothing when all agree. **The record wins** where both hold a value. A value
only the firmware holds (the catalog was lost, not the file) is taken into the record. The pockets of an `absent` column
are not sent: the firmware refuses them once it has counted, and a column put back is calibrated before use. A value the
firmware refuses stops the machine with a plain message (`FAULT`, `wall_count`), since going on would mean the drawn
centre. `HOME` comes before the comparison and uses the top level's stored height, or 0 when it is lost: it stays in the
well. If **both** the file and the record are lost, nothing can be compared: a **full calibration** is the way back.
**One bin again** is the same job on that bin's pockets (`run(pockets)`), placed with the record's *r* (above).

How well and how long: three columns, 200 built walls a case, every input `[assumed]` (`as_built.ASSUMED`: bin shift
±2.5 mm, turn ±0.3°, print scale ±0.2 %, pocket print sd 0.05, lip 5.5 to 6.5, give 0 to 0.3 unequal by ±0.1, level
±0.8 and wall tops sd 0.3, trays seated ±0.7, touch sd 0.030) `[computed from assumed: python3
lanes/fw/calibration_sim.py, the service's job; T-0516]`. **Every figure in this table and the next was taken with the pockets
empty.** Cards in them change only the time, and the "No trigger" stops of a sagging shelf (T-0405):

| | Value |
| --- | --- |
| Worst pocket of 35 after a first calibration | median **0.22 mm**, 95th percentile 0.29, worst of 200 0.35 (twin's job: 0.22, 0.29, 0.33); against ±0.75 mm (ICD-01 section 4) and the 0.5 mm bar |
| The same along each axis, 95th percentile | X 0.22 mm, **Y 0.28 mm** (Y rests on one wall a pocket) |
| Z: a level's travel height against its true highest wall top | 95th percentile 0.07 mm, worst 0.10 where that top is inside `SET_LEVEL_OFFSET`'s −2.0 to +0.9. **57 of 400 levels** stand higher than +0.9 at the assumed level ±0.8 and bin sd 0.3, and no calibration can take that up: the lip then clears the highest top by as little as 2.8 mm, not 3.5. A floor reads to one touch's noise on the flat, TH-H2 |
| Photo station (fitted from two scratch pockets, not touched) | within **0.73 mm** (twin's job 0.63); 0.81 at touch sd 0.060, **1.31 at pocket print sd 0.15**. Its view cone and the ±2.5 mm height need far less (row j); the 1.0 mm `test_calibration.py` holds it to is `[assumed]` |
| First calibration, MVP (three columns) | about **16 minutes**, about **565 touches**, unattended, pockets empty (twin's job: 14 min, 520). Two columns about 10 min, four about 21.7 (`calibration_sim.py --columns 2` and `4`). Before T-0516's search 14 minutes and 350 touches. **With 100 cards in every storage and scratch pocket: the same touches, about 14.7 minutes** (twin's job 12.9), because a touch on a pile ends sooner (T-0405) |
| One bin again | about **92 touches, 2.4 minutes** after the service has homed (`calibration_sim.py --one-bin`: every bin of six storage pockets on 100 walls) |

**Where the 0.5 mm holds** (worst of 200 walls, one unknown pushed at a time, the rest as above; both jobs):

| Unknown | Holds at (worst mm) | Fails at (walls of 200 over 0.5; worst mm) |
| --- | --- | --- |
| Touch repeatability **on a slope**, sd | **0.080** (0.468; twin's job 0.484) | 0.090: the twin's job on 2 (0.518), the service's holds (0.499); 0.100: 5 (0.554) and 4 (0.547) |
| Bellows give, unequal between walls | **±0.6** (0.461; 0.477) | ±0.75: 1 (0.521; twin's job 2, 0.541). `LIMITS` pins ±1.0 as holding on 48 walls |
| Each pocket's own print error, sd | 0.05, the assumed (0.35) | 0.15: 1 (0.527; the twin's job 2, 0.535), and step 5's 0.8 mm stops 34 more sound walls of 200 (T-0483) |
| Print scale | ±0.2 % (0.35) | ±0.5 %: 1 (0.511; twin's 2, 0.558) |
| Bellows give 0 to 0.6, lip radius 4.0 to 6.5, the drawn cup's 5.2, slope angle sd 5°, sagging shelf (wall tops sd 0.8), bin shift ±2.0, trays ±0.7 | all hold (worst 0.50, give 0 to 0.6 in the twin's job) | — |

So **TH-H5's 0.050 mm is the line** (lanes/qa/thresholds.md; 0.42 worst at 0.050), and its band to 0.070 passes only
on a re-run at the measured values: `python3 lanes/fw/calibration_sim.py --touch-sd <sd> --give-diff <give>` (200
walls; exit 0 when no pocket is over the bar). Past the limits it fails softly: the 95th percentile stays under 0.5 in
every case swept, and step 5 stops on most bad builds.

**`SET_POCKET_OFFSET`'s ±3.0 mm stays** (T-0210). With the assumed placement no true offset passed it in 200 builds; at
turn ±0.5° the job stops on 11 walls of 200, at ±1° on 112, at shift ±3.5 mm on 189, and with trays seated ±0.7
(TH-Y1) on 13; each such stop names a pocket, correctly. **How far a joined bin may sit from its place is stated in ICD-01 section 6,
row "Bin placement"** (T-0247), and not here: less shift and more turn than these runs draw (`as_built.ASSUMED`), and less than
they draw at the pocket. That row also says what else the ±3.0 has to take; a bin outside it is reseated. Raising the limit to 4.0
would move `x_over` with it (653 at three columns, 1 mm short of the striker the wall-end lever meets at 654) and leave
an offset that large unexplained.

**The joints and the four-column wall** (T-0177, T-0216) `[computed from assumed: test_calibration.py]`. The offsets
add up along the wall: the last pocket sits behind every joint the pinion has crossed. On a wall otherwise as drawn,
every joint the same way, **a four-column wall first stops at joints of 0.75 mm** (4 × 0.75 = the ±3.0 limit); ADR-0027's
tolerance is 0.45 (1.8 mm at four columns). On walls built at the assumed errors with every joint at ±0.45 the job stops
on **16 and 17 of 24 at four columns** (12 and 10 of 24 at three, 9 and 4 at two), each stop naming a pocket truly past the
limit; where it finishes, the worst pocket is 0.36 mm. **This is a limit of the MVP's four-column growth, not of the
method.** What would lift it, cheapest first: (1) B-006's measured joints, if they come in well under 0.45 (at ±0.15 the
four-column wall stops on 2 of 24 either way); (2) taking each rack's joint into the firmware's frame (a per-rack X
offset, so `SET_POCKET_OFFSET` carries only the bin's own error), proposed in finding T-0260; (3) a wider
`max_offset`, which moves `x_over` and the striker with it (above). **The MVP's three columns are limited by it
too, less often**: 12 and 10 of 24 stop with every joint at ±0.45 (above), so the first of these that the bench
allows is wanted for the MVP as well.

**What the head must allow** `[derived from assumed]`: during step 4 the lip sits up to 4.33 mm below the wall
top while the rest of the slope and the land reach 4.6 mm past the lip. So at the moment the switch trips, **nothing on
the head within 14 mm of the cup's axis may be lower than 5 mm above the cup's lip**, except where the job never
touches: the peel posts break it at the outer X walls of the first and last pocket columns (finding T-0060), which is
why those walls are not touched. The rule's words miss diagonal parts (T-0060); `scan_clearance` checks the drawn head. The rule holds for
a lip that is **on** a slope or the land; beside a wall no head this size could keep it, which is why no search goes there (T-0516).

#### (c) Commands calibration needs

`SET_POCKET_OFFSET`, `CAL_TOUCH` and `SET_LEVEL_OFFSET` are all in section 1 and in `machine.cfg` (T-0128; the
twin follows in T-0131). The table below is what T-0098 proposed, kept for the record; section 1 is the contract.

| Command | Parameters | Does | Leaves the head | Refuses with |
| --- | --- | --- | --- | --- |
| `CAL_TOUCH` | `POCKET=<id> DX=<mm> DY=<mm>` | Calibration only. Rises to travel height if down, goes over the pocket's **nominal** centre plus (`DX`, `DY`) (ignoring its stored offset), touches once. `DX` within ±36, `DY` within ±48.5 (half a pitch) | Down, at the trip; nothing but another `CAL_TOUCH`, `LIFT`, `GOTO_POCKET` or `PARK` follows (a `TOUCH` is refused) | `E_NOT_HOMED`, `E_UNKNOWN_POCKET` (also the photo station, which has no floor), `E_CARD_HELD`, `E_BAD_PARAMETER`; Klipper's probe errors (section 3 b) |
| `SET_LEVEL_OFFSET` | `LEVEL=<n> DZ=<mm>` | Raises (+) or lowers (−) that level's travel height and every touch's start. Kept across restarts. `DZ` within −2.0 to +0.9 mm `[derived: the top level sits 1.0 mm under the ceiling switch's trip]` | Unchanged | `E_BAD_PARAMETER` |

#### (d) What the bench must supply

Nothing here waits on hardware; these values replace the `[assumed]` ones above when they report:

| Value | Assumed | From |
| --- | --- | --- |
| Touch repeatability **on a 30° lead-in slope**, cup empty (not only on a flat stack, TH-H2) | 0.030 mm sd | B-002 stage 2, touching a B-003 coupon pocket (proposed) |
| How much lower the switch trips on a slope than on the flat, each side | 0 to 0.3 mm, unequal by up to ±0.1 between opposite walls (`as_built.ASSUMED`; TH-H5 measures the same difference) | same |
| Lead-in as printed: slope angle, top-edge position | 30° ±2°, ±0.05 mm | B-003 |
| Lift home spread | TH-H4 passes | B-002 step 29 |
| Floor change empty to full, upper level | 0.04 to 0.07 mm (no sag term) | B-005 |
| Card thickness | 0.3048 mm | B-004 |

## Verification

What checks this file, and how to count it yourself. **Counts are a dated snapshot**: re-run the command beside
each and compare before quoting one; the CI log of the named job is the current figure. Taken on branch `task/T-0249`
(from `main` bed365f) on 2026-12-13 `[measured: R-20261213-0753-worker-T-0249, Klipper v0.14.0 built locally; was
T-0169's of 2026-12-09]`.

| Check | CI job (workflow) | Runs when | What it holds | Count, and the command that gives it |
| --- | --- | --- | --- | --- |
| Real Klipper loads the config and runs every command once | `batch mode, no Docker` (`sim-klipper`) | a change to **this file** or ICD-02, under `simulation/klipper/`, `cad/parts/` or `cad/bought/`, or to the twin's `params.py`, `movetime.py`, `twin.py` or `as_built.py`, among others: the workflow's `paths` list is the whole of it (T-0260; it read "under `simulation/klipper/`" only) | `simulation/klipper/run.sh`: Klipper v0.14.0 in batch mode runs `smoke.gcode` and reports exactly the refusals listed in `refuse.gcode`. Batch mode has no switches: it proves the commands are accepted, not where the head goes | **31 refusals of 9 kinds** (T-0313, 2026-12-22, the station's two positions added; 29 before; `MEASURE_WALL` in batch mode, where no switch ever closes: `E_WALL_COUNT no trip`; then a third-column pocket on the unmeasured wall: `E_UNKNOWN_POCKET beyond the starter`, T-0223): the sum of the `; expect:` lines in `refuse.gcode` (`grep '^; expect:' simulation/klipper/refuse.gcode`); `run.sh` fails unless exactly that many are logged |
| The macros on a model of the machine | same job (`run.sh` step 3) | same | `simulation/klipper/test_macros.py` checks section 4 on every move: `HOME` from 2,000 random power cuts, half of them part of the way through a move, on a wall that has the places without a ceiling (T-0466), 300 runs of 120 random commands (36,000) with cards lodged in random mouths, every pocket's position, the limits and probe settings against `simulation/twin/params.py`; since T-0137 a cup meeting anything faster than 20 mm/s, or a plain move into anything, is a crash; since T-0122 a track or level move with the pump on and the cup forward of Y 10.75 is a crash | **80 checks** (T-0494, 2026-12-29; 78 at T-0466, 73 at T-0369, 68 at T-0367, three on `E_REACH_LIMIT`, one of them on the built Klipper; 65 at T-0314, 64 at T-0313, 63 at T-0293, 60 at T-0249, 53 at T-0201, 52 at T-0223, 50 at T-0210, 46 at T-0169): `python3 simulation/klipper/test_macros.py` prints `79 checks passed against the model, 1 skipped` without `build123d` (80 with it); since T-0293 one check runs Klipper's own `homing.py` from the checkout `run.sh` fetches, since T-0466 a second runs its `cartesian.py`, and outside `run.sh` both are skipped when there is no checkout; since T-0169 the model has the end cap's striker and the cover loop, and a cart pushed more than 1.0 mm past the striker is a crash (needs `jinja2`); the skipped one, the held-card limit against the CAD, needs `build123d` and runs in its own step of the same job with `CC_REQUIRE_CAD=1` (T-0109); under `pytest` it reports itself skipped |
| Klipper's messages in section 3 still exist | same job (`run.sh` step 4) | same | `simulation/klipper/facts.sh` fails if a message quoted in section 3, or a probe parameter `TOUCH` relies on, is no longer in the pinned Klipper source | **10 messages and 3 source lines** (13 `present:` lines, re-read 2026-12-13): the two lists at the end of `facts.sh`, one `present:` line each in the job log |
| The twin speaks this interface | `sim twin` (`sim-twin`) | a change to **this file**, ICD-01, ICD-05, ADR-0027, `machine.cfg` or `simulation/twin/`, among others (the workflow's `paths`) | `simulation/twin/test_icd.py` reads section 1's command names and section 3's error names **from this file's text**; since T-0293 it reads section 6 (b)'s figures too and holds them to the twin's and the service's calibration jobs; `test_movetime.py` reads section 5's limits and the 300 ms release wait | **894 tests: 892 pass, 2 skipped** (T-0293, 2026-12-22; 798 at T-0249, 546 at T-0169) — `python3 -m pytest simulation/twin -q`. The twin models the bound, `EXPECT` and the two-step touch (T-0140, T-0137): a touch from travel height is charged as `movetime.touch_travel_s`, and a lodged card is met by the finding probe and read |
| The service's pick-and-place logic against the twin | `service` (`service`) | a change under `software/service/`, `software/app/` or `simulation/twin/`, or to **this file**, ICD-04, ICD-05 or `machine.cfg`, among others (the workflow's `paths`) | sequencing, retries and the vacuum check in `software/service/` | **205 tests** (138 at T-0169) — `python3 -m pytest software/service -q`. `software/service/test_icd03.py` fails if a command the service sends, or an error name it recognises, leaves sections 1 and 3 (T-0092, T-0105) |

The twin implements **all fourteen commands** and raises **all nine** `E_` names of section 3 (a) (`E_WALL_COUNT` from `measure_wall` since T-0169, and the cover loop,
`open_cover` and `close_cover`, raising `E_COVER_OPEN` since T-0229; `E_REACH_LIMIT` since T-0367, from its copy of
the shared travel macro, because no command asks for the extra reach) [measured: `twin.py`, `test_icd.py`, 2026-12-23].

Because `sim twin` re-runs on every change to this file and reads its tables, renaming a command or an error here
turns that check red until the twin follows: drift between this file and the twin cannot pass silently. Drift
between this file and the **service** is caught for names only, by `software/service/test_icd03.py`.

- Section 6 (b)'s calibration (T-0260): `test_calibration.py` (`sim twin`) runs the twin's reference job
  (`simulation/twin/calibrate.py`) on 48 built walls a case and holds 0.5 mm and the limits it pins;
  `software/service/test_pickplace.py` (`service`) runs the service's job; `sim e2e` replays the reference job's
  commands through real Klipper. `lanes/fw/calibration_sim.py` (standard library) runs either job on 200
  walls a case and gives section 6 (b)'s tables; `--compare` fails if the two jobs disagree by more than 0.06 mm, and
  runs in `sim twin` (T-0293).
- Section 6 (b)'s own figures (T-0293): `test_icd.py` (`sim twin`) reads the start points, steps, tolerances, touch and
  reading counts, the walls never sent, the refusal code, the offsets' limits and the times **from this file's text** and
  fails when the twin's or the service's constants, or what the job does with them, differ.
  Until T-0260 it was fw's own model of the method; that model is retired (its last version: `git show
  1dea2804:lanes/fw/calibration_sim.py`).
- Cards in the pockets (T-0405): `test_icd.py` runs both jobs on the same built walls with empty and with full pockets and holds section 6 (b)'s
  sentence to them: the same offsets and touches, what the touches land on, the minutes, and the pile that stops the job.
- Calibration's commands (T-0210): `test_macros.py` checks that every travel command may follow a `CAL_TOUCH` and
  `TOUCH` may not, that `CAL_TOUCH` refuses the camera bay, that `SET_LEVEL_OFFSET` leaves a head after `TRAY_RELEASE`
  where it is (then `E_HEAD_DOWN` until `LIFT`), and that the idle timeout judges "up" by the level's offset: the same
  check run on `[idle_timeout]` with the offset taken out must fail.
- The travel rule (T-0122): `test_macros.py` fails on any track or level move made with the pump on and the cup
  forward of Y 10.75, sweeps every pocket to every pocket, the station and `PARK` with the pump on and off against
  `movetime.travel_path`'s corners, and requires the check to catch a macro without the rule; `carry_clock.py`
  (`sim-klipper`) prices 812 carried and 812 empty travels on Klipper's clock against the twin.
- A stalled track motor and the idle timeout (T-0369): `test_macros.py` holds the count to one a stall, none for ordinary work, a restart or a
  cart pushed with the motors off, and a column change longer than 600 s to `HOME`, then `MEASURE_WALL`; `live_track.py` (`sim-klipper`) runs
  the same on real Klipper with a board that steps; `fw-board` checks that Klipper gives the count with the real board's drivers.
- The look on a level change (T-0494): both hold it to every fifth change with the pump off, before the lift moves, a stall counted once and the
  cart right after it, none for a sound cart, and a search that finds no switch to a failed command with the lift where it was.
- `HOME` where nothing is over the lift's switch (section 4, T-0466): `test_macros.py` takes the places from ICD-01 section 5, and `live_track.py`
  measures on real Klipper that it drives 216.45 mm (1.5 times the lift's range, 22 s) before `No trigger on stepper_z`, then homes once the cart is in the well.
- `MEASURE_WALL` and the cover loop (T-0169): `test_macros.py` counts 2, 3 and 4 columns with the striker anywhere
  the seams and backlash put it, checks the lever is met moving right by one step and never pushed past 1.0 mm, the
  three `E_WALL_COUNT` cases, the per-wall X limit, and that with the loop open no move starts, a running one finishes,
  and nothing moves after until `HOME`. Real Klipper runs the whole search in batch mode (`refuse.gcode`).
- An unmeasured wall and a dead wall-end switch (T-0223): `test_macros.py` holds every X move to the starter before a
  `MEASURE_WALL` at two, three and four columns and again after the loop opens; drives the search with the switch dead
  at every width, the striker across its window and the hard stop 0.55 to 3.0 mm past it, and requires contact at no
  more than 40 mm/s, nothing commanded into the cap faster, and the cart re-homed in the well; and requires both checks
  to catch T-0169's macros (the `cols` limit drove into a two-column wall's cap; the old search met it at travel speed
  and its plain move home drove the stalled cart into the tower end).
- Motor currents (T-0201): `simulation/klipper/driver_currents.py` (`run.sh` step 5, `sim-klipper`) runs Klipper's own
  `TMCCurrentHelper` from the pinned checkout on the pin file and fails if the pin file's comment misstates what Klipper
  sets, and (T-0249) if the pin file's request, or what Klipper sets from it, is not ICD-02 section 2's figure: a
  current wrong in the pin file and its comment together fails. Eight self-test cases, two of them wrong in both and
  two of them ICD-02 edited. The reach's `rotation_distance` is held to the drawn pulley's teeth and pitch by
  `test_macros.py` `test_limits_match_the_twin_and_the_geometry`.
- Through a real Moonraker (`fw-pi-install`, `release/firmware/test-install.sh`, on a change under `release/firmware/` or
  `simulation/klipper/config/`): the installed Klipper and Moonraker with a simulated board take `HOME` and every line
  of `smoke.gcode`, answer `homed_axes`, return a refusal with its `E_` name (T-0158), serve the saved calibration, and
  show section 3 (c)'s damaged files and restarts (T-0340), and that a new Klipper process moves each refused file aside
  and starts (T-0348). `test-check-variables.py` holds the check to the installed Klipper's own reading, on a saved
  calibration cut at every byte; a Klipper that reads the file otherwise turns the job red.
- The service's own client through a real Moonraker (`service moonraker`, `software/service/moonraker_live/`, on a change to the client,
  `machine.cfg` or the pinned versions; T-0353): the installed Klipper and Moonraker with a board that steps in real time and whose
  switches answer from the steps. It runs every command and status read, the column count and its refusal, touch heights, the cover loop,
  seven errors of section 3, reads and an emergency stop during a command, a stop during a firmware restart, section 3 (c)'s
  table of a board that comes back, and Moonraker restarted or silent. A Klipper that words or orders any of these otherwise turns it red.
- Not done at all: the switches on hardware (polarity, the 20 ms settle). (The twin's clock for `MEASURE_WALL`'s steps and its
  cover loop came with T-0229.)
- Bench: B-002 stage 2 runs `HOME`, `TOUCH`, `GRIP`, `RELEASE`, `LIFT` on the lift rig; `PROBE_ACCURACY` gives touch repeatability.

## Change log

- 2027-01-01, T-0569 (`app`): section 4, "A stalled track motor": the service's own `HOME` comes after every 100 cards, not 50 (a tuning value, ADR-0021
  decision 5), and how long a stall can go unseen in a list is finding T-0520's figure (43 and 64 cards, 36 before). No command, parameter, error
  string, status name or limit changed.
- 2026-12-29, T-0519 (`app`): the service uses the look on a level change. Section 3 (c): it waits 60 s, not 30, for the four travel commands that may look. Sections 2
  and 4: it reads `track_slips` after every travel that changed level too. Section 3 (b): a look that finds no switch is a failed `HOME` to it. No command,
  parameter, error string or status name changed.
- 2026-12-29, T-0516 (`sim`): **the calibration's searches start on each wall's top and come inward**, because beside a wall the rest of the head lands
  before the cup (T-0488). Section 6 (b), step 4: the start points (31.45 and 44.15 mm, 27.2 and 39.9 before), the land's 0.5 mm (0.2), which way the second touch goes, a
  touch that trips nothing ends the job, a tray read against its own floor. Step 2: a bin's third pocket column takes the land on its left. Every figure of the
  section was computed again. **No ADR**: these are tuning values and the order of the service's own touches; no command, parameter, limit, frame, error name,
  status value or refusal changed, and `machine.cfg` is untouched.
- 2026-12-29, T-0494 (`fw`; ADR-0027 Amendment 6): section 4, "A stalled track motor": every fifth level change with the pump off homes the track
  alone and adds a stall to `track_slips`. Section 3 (b): what the travel commands answer when that finds no switch. No command, parameter, error
  string, status name or limit changed.
- 2026-12-28, T-0489 (`app`): **the service looks for a stalled track motor on purpose.** Section 4, "A stalled track motor", says when it sends `HOME`: after every
  answered jam, before a job's first card, after every 50 cards. Klipper's own name in `Endstop stepper_z still triggered after retract` is put right. **"Ready
  to freeze" is kept**: the service sends an existing command more often; no command, parameter, error name, limit, status value or refusal changed, and
  `machine.cfg` is untouched.
- 2026-12-27, T-0483 (`app`): **calibration judges a pocket's last reading.** Section 6 (b) step 5: a pocket still more than 0.8 mm from where
  the rest of its bin puts it after the third reading stops the job, which names it; it used to go into the fit whatever it was. The row for each pocket's own
  print error follows. No command, limit of a command, error or status value changed, so the document **stays marked ready to freeze**: `fw` has nothing to build.
- 2026-12-27, T-0405 (`fw`): **the wall is calibrated with cards stored.** Section 6 (b) said "pockets empty" above the job's steps, which ICD-05
  section 3.11, the service and the manual never asked for; it now says what the job needs, what its touches land on and which figures were
  taken with empty pockets. Row e and step 4 follow ICD-05's rule for the floor. The placement of a bin is cited from ICD-01 section 6. Section 2 gains a row for
  `_CC.grip`, which the service has read since T-0395. **"Ready to freeze" is kept**: these are statements of what already runs; no command, parameter,
  error name, limit or value changed, and `machine.cfg` is untouched.
- 2026-12-26, T-0466 (`fw`): "Verification" only: the power cuts now include stops in mid-move and the places without a ceiling, and Klipper's
  give-up distance is measured. No command, parameter, error, limit or value changed.
- 2026-12-26, T-0465 (`cad`): section 4's `HOME` row loses its "until T-0465 is drawn" sentence: the bridge and the 1.0 mm lead-ins are drawn. Words only.
- 2026-12-26, T-0464 (`mech`): **`HOME`'s "safe from any position" has exceptions** (sections 1 and 4, ADR-0020 Amendment 1): the lift's switch has nothing over it with
  the cart half out of the tower on the bottom level. No command, parameter, error, limit or value changed.
- 2026-12-25, T-0448 (`fw`): **a new machine's motors and switches are checked by a person before its first `HOME`.** Section 1 gains
  `CHECK_MOTOR`, a setup command outside the fourteen; section 4's cover rule names it as its one exception. No command the service
  sends, parameter, error name, limit, status value or refusal changed.
- 2026-12-24, T-0390 (`app`): the service acts on `track_slips` (sections 2 and 4): it reads the number after every `HOME` and calibrates the whole
  wall again when it has gone up, or when a `HOME` failed with `No trigger on stepper_x` (ICD-04 `wall.calibration_lost`). Nothing in the firmware,
  and no command, parameter, error name, limit or refusal, changed.
- 2026-12-23, T-0369 (`fw`): **`HOME` notices a stalled track motor.** Section 2 gains a row, `track_slips`; section 4 gains the rule and says
  that the idle timeout runs with a cover open too, and runs `HOME` once parked, before the motors let go. Section 6 (a) row b: when it goes up, every
  pocket is calibrated again (the service's part, not built yet: T-0390). No command, parameter, error name, limit or refusal changed.
- 2026-12-23, T-0348 (`fw`): **a damaged variables file is moved aside at power-on, so the person types nothing on the Pi.**
  Section 3 (c): what the `klipper` service does before each start, and what is left for the person (off and on, only if
  the message ever shows). No command, error name, limit or status value changed.
- 2026-12-23, T-0367 (`sim`): Verification only. The twin answers `E_REACH_LIMIT` as the shared travel macro does, and
  `test_macros.py` sends the twin and Klipper the same lines. No command, error name, limit or rule changed.
- 2026-12-23, T-0353 (`app`): **the service's client exists and has been run against real Moonraker and Klipper.** Section 3 (c):
  `HOME` gets 60 s (30 s was too short from a far pocket: the service would have stopped with `link_lost` while the machine homed);
  how Moonraker refuses when it has no Klipper, in two forms; an emergency stop so refused is sent again. Section 1: one connection
  carries a command and what is asked meanwhile. No command, error name or status value changed.
- 2026-12-23, T-0349 (`app`): **which restart the service sends in which state, and a time limit for every request.** Section 3
  (c): `restart` in the state `error`, `firmware_restart` after a `shutdown`, waiting in `startup` (up to 120 s, was 30); what a
  board that comes back after being unplugged needs; that its outputs stay on while only its USB cable is out. Section 2:
  `state_message`, and what `null` for the saved calibration means. No command or error name changed.
- 2026-12-23, T-0340 (`fw`): **the saved calibration is read through a real Moonraker, and a damaged variables file is
  described.** Section 2: how to ask for it, and that it reads `null` in the state `error`. Section 3 (c): what Klipper
  does with a missing, cut or zeroed file, what the person does, and that `firmware_restart` in the state `error` with no
  board connected leaves Moonraker silent. No command, error name or limit changed.
- 2026-12-23, T-0323 (`app`): **the service sends the calibration again when the firmware has lost it.** Section 2 gains
  a row, the saved calibration (`save_variables`). Section 6 (b): Restore says what now runs (compared before every
  `MEASURE_WALL`, the record wins); a full run sends every level, changed or not; a run on some pockets keeps the
  record's *r* unless its own is more than 0.18 mm from it. No command, error name or firmware limit changed.
- 2026-12-22, T-0313 (`fw`): **`GOTO_POCKET` refuses the photo station (7) and the camera bay (1)**, `E_UNKNOWN_POCKET`
  with `CAL_TOUCH`'s texts, straight after the id's bounds and before the head is looked at (section 1, "Which pockets
  `GOTO_POCKET` takes"; section 3 a). It went there, and the `TOUCH` that followed found no floor and locked the machine
  until `HOME`. `GOTO_STATION` is unchanged. No command or error name added. Section 2: `homed_axes` still reads `xyz`
  after a probe error (it said `xyz` always means the positions can be trusted). **Marked ready for the G2 freeze.**
- 2026-12-22, T-0293 (`fw`): **section 6 (b) corrected to the job that runs, and held to it by a test.** Step 4 names
  both walls never sent. Restore: nothing is re-sent today (it said the service does, and that it runs verify, which
  is not built); a full calibration is the way back, with one gap. Step 5's check measures a pocket again up to three
  times and does not hold the last reading to 0.5 mm (it said twice, then stop). Four columns take about 19.5 min, not
  18.5; one bin 57 touches, 2.1 min, averaged over every storage bin, and what keeping the wall's *r* would gain. The
  give is unequal by ±0.1 between opposite walls in (d) as in (b). Section 4: `HOME` begun with the switch pressed is a
  `test_macros.py` check, and Klipper's own homing code is run for it. No command, error or limit changed. **Not marked
  ready for the G2 freeze**: T-0313 (what `GOTO_POCKET` refuses) is open.
- 2026-12-13, T-0263 (`fw`): **one threshold in `_GOTO`** (section 4): 1e-6 mm decides both the travel rule's "the
  track moves" and the overshoot's "left of the cart" (they were 0.001 and 1e-6: a target 1e-6 to 0.001 mm to the left
  with a card held was passed by 1 mm with the reach out; `PARK` uses the same 1e-6). **`_CC.cols` removed** (section 1,
  "The measured wall"; section 4): no macro read it, and `replay.py` no longer rewrites the config per width. No command,
  refusal or limit changed.
- 2026-12-13, T-0260 (`fw`): **section 6 (b) is the job that runs**: the service's (`software/service/calibration.py`),
  command by command, with the twin's reference job's three differences named ("The two runners"). New in the text:
  the second pocket of a column read from its left-hand wall, the joint's step in the bin's fit, `MEASURE_WALL` before
  any touch (T-0216); out-of-reach touches are sent and refused, not skipped. The figures are re-run on 200 walls a
  case with both jobs (`lanes/fw/calibration_sim.py`, now a runner; fw's own model is retired). **The bar's limits at
  200 walls are lower than the 48-wall pins**: touch sd 0.060 and unequal give ±0.6 hold, 0.070 and ±0.9 do not on
  every wall (TH-H5's 0.050 line stands). Setting the levels before the floors, which this section had claimed keeps
  low floors inside the bound, makes "No trigger" four times as common on a sagging shelf (531 against 131 in 200
  walls): stated, and proposed back to `app`. The photo station is within 0.75 mm, not 0.66. The four-column wall's
  stop at joints of 0.75 mm is stated as a limit, with what would lift it. Row d's and row e's "(proposed)" are gone
  (T-0226 built both). Section 4: `Z_STOP` read only by `G28 Z`, `homing_retract_dist` ≥ 1.05 mm, and `HOME` begun
  with the switch pressed (T-0255); `MEASURE_WALL` stops within the leaf's 0.74 mm. Verification: the "Runs when" of
  `sim-klipper`, `sim twin` and `service` now match their workflows. **Not marked ready for the G2 freeze** (finding
  T-0260).
- 2026-12-13, T-0249 (`fw`): **`HOME`'s first-approach ceiling 12 mm/s** (sections 4 and 5; was 18): `home_overtravel.py`
  now takes the relief under a bin above from mech's `RELIEF_BIN` (0.37 mm, T-0198; fw had assumed 0.3) and the homing
  speeds from `machine.cfg`, and gives 12.56 mm/s, rounded down; the band keeps 0.13 mm at the worst corner `[derived
  from assumed]`. The configured 10 mm/s is inside it; `test_macros.py` fails if `machine.cfg` or section 5 leaves it.
  **Motor currents held to ICD-02** (section 7): `driver_currents.py` fails when the pin file's request or Klipper's
  setting differs from ICD-02 section 2. **`MEASURE_WALL` takes about 18, 49 and 80 s** at two, three and four columns
  (section 1, as `simulation/twin/TIMES.md` charges it since T-0229; was written 12, 31 and 50). Section 7's counts
  re-read; the twin's cover loop no longer listed as missing. No command, parameter or error name changed.
- 2026-12-11, T-0224 (`fw`): **one-sided arrival kept** (section 4): `_GOTO` passes a target left of its track move's
  start by 1.0 mm (`_CC.arrive_over`) and comes back, so every pocket, the station and every `CAL_TOUCH` point is
  reached moving right; the twin's `movetime.travel_path` makes the same corners and its clock charges them (2.7 s per
  100 cards filed at three columns). **Ids follow the measured wall** (section 1 "The measured wall"; review of T-0169,
  defect 7): 1 to 48 are pocket ids, the X limit holds them to the wall, so a measured four-column wall reaches 37 to 48;
  `CAL_TOUCH` refuses a pocket beyond the wall `E_UNKNOWN_POCKET` (as `GOTO_POCKET` and the twin; was `outside the
  reach`); `SET_POCKET_OFFSET` takes the measured wall's ids. **`TRAY_RELEASE` checks `E_COVER_OPEN` first** (defect 4),
  as this section already said; its row lists the refusals in the macro's order. No command, parameter or error name added.
- 2026-12-10, T-0244 (`fw`): **switch polarity as ICD-02 section 2 wires it**: `machine.cfg` reads the X, Y and Z home
  switches, the cup switch and the wall-end switch `^PIN` (normally closed, no invert; was `^!`, which read each switch
  pressed at rest). Section 4's dead wall-end switch row: a broken wire is now refused before the cart moves; the
  search bounds stand for a contact stuck closed. `E_WALL_COUNT` and the `HOME` row of section 3 (b) say a broken wire
  reads pressed. `check_pins.py` holds the polarity to ICD-02 in CI.
- 2026-12-10, T-0201 (`fw`): **reach `rotation_distance` 32** (section 5; the 16-tooth pulley T-0168 drew; was 40).
  **Motor currents as one number each** (section 5 points at ICD-02 section 2): track hold 0.4 A added to the pin file,
  the lift's 0.31 A stated as the 0.306 A Klipper sets (the pin file had said 0.337). Section 1's `GOTO_POCKET` and
  `GOTO_STATION` rows point at the travel rule; section 4 says `HOME` keeps it by homing the reach before the track,
  which `test_macros.py` now checks. T-0122's "three checks" named. No command, parameter or error name changed.
- 2026-12-09, T-0210 (`fw`): **section 6 (b) rewritten for the walls the head can reach**: one Y wall a pocket, one X
  wall in the first and last pocket columns (reach; peel posts), the cup's effective radius from the middle columns,
  every bin pocket taking the fit, trays and the station bin's scratch pockets measured until two readings agree, level
  heights set from the wall tops before any floor is touched; accuracy and time restated (0.29 mm p95, 12 min, 360
  touches) with the conditions for 0.5 mm; ±3.0 mm offset limit kept, with the placement it implies. Section 1:
  `CAL_TOUCH` may be followed by every travel command and refuses the camera bay (`machine.cfg` `bay_pocket`);
  `SET_LEVEL_OFFSET` leaves a head at `at` 0. HOME's first-approach ceiling **18 mm/s** (was 19; 18.66 exactly) and
  B-002 step 29b. Idle rule names the offset. Checked by `test_macros.py` (four new checks) and `calibration_sim.py`.
- 2026-12-09, T-0223 (`fw`): **an unmeasured wall is held to the two-column starter** (section 1 "The measured wall",
  section 4), no longer to `_CC.cols`; new refusal text `E_UNKNOWN_POCKET beyond the starter`. **A dead wall-end switch**
  (section 4): `MEASURE_WALL` runs between windows at the search speed (40 mm/s), never at travel speed, and goes back
  by `HOME` after no trip or a trip outside every window; contact bounds stated. `MEASURE_WALL` now takes about 12, 31
  and 50 s. `refuse.gcode` 29 refusals. No command, parameter or error name added.
  2026-12-10: a firmware restart counts as start-up for the count (section 1 `MEASURE_WALL`, section 2); the service
  does not yet count after one it recovers from inside a cycle (app, proposed in finding T-0223).

- 2026-12-09, T-0169 (`fw`): **the track is driven by the rack** (`rotation_distance` 62.61, `position_max` 880, moves held
  to the measured wall); **`MEASURE_WALL`** added (section 1) with `_CC.wall_columns` and `wall_travel` (section 2) and
  **`E_WALL_COUNT`**; **the cover loop** (`gcode_button cover_loop`, **`E_COVER_OPEN`**, section 4); one-sided arrival
  stated in section 4, kept by `MEASURE_WALL` and not yet by `_GOTO`; track run current 0.8 A. The preamble's command
  count corrected (fourteen). Twin and service carry both names; checked by `test_macros.py`, `refuse.gcode` and `test_icd.py`.

- 2026-12-09, T-0129 (`fw`): **`HOME`'s over-travel budgeted** in section 4: at most 0.20 mm past the ceiling switch's trip against 0.55 mm on the switch and 0.9 mm over the band; it needs the switch set from the open side and the Z first approach at or under 18 mm/s (section 5's homing row; written 19 until T-0210). No value changed.

- 2026-12-09, T-0128 (`fw`): **`CAL_TOUCH` and `SET_LEVEL_OFFSET` are in `machine.cfg`** and move from section 6 (c)
  into section 1. A level's offset (`l<L>_dz`) is in every travel height (section 5). `E_NOT_AT_POCKET` and
  `E_CARD_HELD` gain `CAL_TOUCH`; after a probe error `SET_LEVEL_OFFSET` still works. Section 6 (b) records the walls
  the reach cannot get to. Checked by `simulation/klipper/test_macros.py`, `smoke.gcode` and `refuse.gcode`.

- 2026-12-06, T-0122 (`fw`): **the carried-card travel rule** in section 4, keyed on the pump, kept by `_GOTO` and
  `PARK` with the twin's corners (pump-on `PARK` reaches out again in the well); its cost on Klipper's clock. `PARK`'s
  row says so. Section 3 (b): after a probe error only the motion commands refuse; `GRIP`, `RELEASE`, `LIGHTS` and
  `SET_POCKET_OFFSET` still work (as `machine.cfg` and the twin already behave, C-240). Verification: three checks, all in
  `sim-klipper`: `test_macros.py` `test_carried_travels_keep_the_rule_and_take_the_twins_corners` (every pocket pair,
  the station and `PARK`, pump on and off, against `movetime.travel_path`) and
  `test_without_the_rule_a_carried_card_would_cross_the_webs` (the check bites), and `carry_clock.py` (812 carried and
  812 empty travels on Klipper's clock against the twin). Named by T-0201.

- 2026-12-05, T-0137 (`fw`): **nothing is lowered into a pocket with the switch ignored.** `TOUCH` from travel
  height finds the surface at 20 mm/s with the switch live, rises 2.0 mm and measures at 5 mm/s; T-0109's plain
  fast move to 3.0 mm above `EXPECT` is gone (it would have struck a lodged card at 50 mm/s), and with it the
  service's duty never to send a low `EXPECT`. `EXPECT` now only narrows the bound. **`samples_tolerance` 0.15 mm**
  (TH-H1), one retry, the mean: a three-sample touch is refused 0.73 % of the time at 0.050 mm noise (was 58 %).
  `E_REACH_LIMIT` taken off `GOTO_POCKET`'s row (it cannot raise it). Verification counts re-taken. On rework
  (review of #142): the rise between the two probes is capped at travel height (`_TOUCH_MEASURE`), and the twin
  follows the two-step touch in the same change (T-0140's fast-crash model removed).
- 2026-12-05, T-0109 (`fw`): **`TOUCH` bounded** (2.0 mm below the level's floor, or 5.0 mm below `EXPECT`) and
  **`TOUCH EXPECT=`** added (fast to 3.0 mm above, then slow); the trip height is read from `_CC.touch_z`, not
  `probe.last_probe_position`; after any probe error, `HOME` first. **`E_REACH_LIMIT`** added: with a card held the
  cup stays behind Y_motion 108.2 of a front-row pocket (finding T-0068). Section 5 gains the three values.

- 2026-12-05, T-0096 (`sys`, on `fw`'s behalf; task output): Verification rewritten with the real counts, the
  command that gives each and the jobs' trigger paths. No command, error or value changed.
- 2026-12-05, T-0098 (`fw`): **section 6, calibration**: what is calibrated, per what, found how, kept where,
  repeated when; the touch method for pocket centres, simulated (`lanes/fw/calibration_sim.py`); a limit on the
  head's shape; `CAL_TOUCH` and `SET_LEVEL_OFFSET` proposed. Offsets stay per pocket, ±3.0 mm, in the firmware (C-60).
- 2026-12-04, T-0072 (`fw`): commands written as macros and run in Klipper. **Errors**: the name is inside
  Klipper's message, not at its start; `E_NO_TOUCH` and `E_HOME_FAILED` replaced by Klipper's own messages
  (a macro cannot catch them); `E_CARD_HELD` and `E_BAD_PARAMETER` added; `PARK` can refuse with `E_HEAD_DOWN`.
  **Commands**: `SET_POCKET_OFFSET` and `TRAY_RELEASE` added; `TOUCH` backs off by itself when already down and is
  refused at the station; `SAMPLES` limited to 5. **Homing**: the means chosen (ADR-0020), Z zero at the top.
  **Idle** rule made exact. Starting values given as config limits.
- 2026-12-04, T-0023: first draft.
