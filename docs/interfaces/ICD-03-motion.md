# ICD-03: Motion — named commands between the service and the firmware

Status: Draft (T-0023, 2026-12-04; frozen at G2) · Owner lane: `fw` · Consumer lanes: `app`, `sim`, `qa`

Drafted by `sys` from finding T-0015 (Klipper), the twin's command set (finding T-0041) and the service state machine
(`software/service/STATE_MACHINE.md`, finding T-0059). No firmware config exists yet. `fw` owns this file from here on.

## What crosses this boundary

The service on the Pi tells the firmware what to do through **nine named commands**, and learns what happened from
the command's result, three status values and fixed error strings. Raw G-code is **not** part of the interface: the
service never sends `G0`, `G1` or `G28`, and never sends coordinates.

Transport: Klipper macros, called through Moonraker's `printer.gcode.script`, which returns when the command has
finished or failed `[verified: https://moonraker.readthedocs.io/en/latest/external_api/printer/, 2026-12-01, by T-0015]`.
The service uses Moonraker's Unix socket on the same Pi.

The firmware does **not** decide anything from a measurement. A macro cannot act on what it has just measured
(finding T-0015), so sequencing, retries, the vacuum check and every height comparison belong to the service.

## Definition

### 1. Commands

Units: millimetres, seconds. `POCKET` is the `pocket_id` of ICD-01 section 2.

| Command | Parameters | Does | Leaves the head | Errors |
| --- | --- | --- | --- | --- |
| `HOME` | — | Finds all three axes and ends parked in the well. **Must be safe from any position**, including the cup down inside a pocket and the lift sunk after a power cut: the lift rises before the track or reach moves (section 4) | In the well, at travel height | `E_HOME_FAILED` |
| `PARK` | — | Goes to the well | In the well | `E_NOT_HOMED` |
| `GOTO_POCKET` | `POCKET=<id>` | Moves the cup over the pocket's calibrated centre at that level's travel height. Routes through the well when the level changes | Over the pocket, up | `E_NOT_HOMED`, `E_HEAD_DOWN`, `E_UNKNOWN_POCKET` |
| `GOTO_STATION` | — | Holds the cup over the photo station at the picture height | Over the station | `E_NOT_HOMED`, `E_HEAD_DOWN` |
| `TOUCH` | optional `SAMPLES=<n>` (default 1) | Lowers until the cup's contact switch trips and stops there. The trip height is then readable (section 2) | Down, resting on the stack, card or floor | `E_NOT_HOMED`, `E_NOT_AT_POCKET`, `E_NO_TOUCH` (reached the bottom of the stroke without tripping) |
| `GRIP` | — | Valve to vacuum, pump on | Unchanged | — |
| `RELEASE` | — | Valve to vent, pump off | Unchanged | — |
| `LIFT` | — | Raises to the travel height of the current level | Up | `E_NOT_HOMED` |
| `LIGHTS` | `ON=<0\|1>` | Switches the station lights | Unchanged | — |

`LIFT`, `GOTO_STATION` and `LIGHTS` are new in this draft: the state machine needs the first two and nothing yet
switched the lights. `LIGHTS` may fold into `GOTO_STATION` if `fw` prefers.

One pick-and-place cycle, as the service issues it:

```
GOTO_POCKET src · TOUCH · GRIP · LIFT · [GOTO_STATION · picture] · GOTO_POCKET dst · TOUCH · RELEASE · LIFT
```

### 2. What the service reads

| Value | Where | Meaning |
| --- | --- | --- |
| Touch height | `probe.last_probe_position` after `TOUCH` (not the deprecated `last_z_result`) | Z_motion at which the switch tripped. The service converts it to a height above the pocket floor with its calibration table |
| Homed axes | `toolhead.homed_axes` | `xyz` when positions can be trusted. Anything less after a restart means the firmware lost position: `HOME` first |
| Firmware state | Moonraker `/printer/info`: `ready`, `startup`, `error`, `shutdown` | See section 3 |
| Cup switch now | `QUERY_PROBE` | "triggered" or "open"; lets the service check the cup is free before a move |

Vacuum is **not** read through the firmware: the sensor is on the Pi's I2C bus (ICD-02 section 3). Tray switches likewise.

### 3. Errors

Every error is raised with `action_raise_error` and its message **starts with** one of these strings, so the
service matches a prefix and nothing else.

| String | Meaning | Card on the cup afterwards |
| --- | --- | --- |
| `E_NOT_HOMED` | A move was asked for before `HOME` | still held (nothing moved) |
| `E_HEAD_DOWN` | Sideways travel asked for with the head down | still held |
| `E_NOT_AT_POCKET` | `TOUCH` asked for away from a pocket, the station or a tray | still held |
| `E_UNKNOWN_POCKET` | `POCKET` is not in the table | still held |
| `E_NO_TOUCH` | The switch never tripped | still held |
| `E_HOME_FAILED` | A home switch was not found | unknown |

A **refused** command (any row above) leaves the firmware `ready` and the pump as it was. A **shutdown** (state
`shutdown` or `error`: lost communication, a driver fault, emergency stop) turns pump and valve off, so the card
is dropped, and loses position. The service tells the two apart from the firmware state, not from the message.
Recovery from a shutdown is `POST /printer/firmware_restart`, then `HOME`.

Emergency stop is Moonraker's `POST /printer/emergency_stop`, never `M112` through the script endpoint, which
"will not immediately stop the printer" `[verified: same Moonraker page, 2026-12-01, by T-0015]`.

### 4. Rules the firmware keeps

| Rule | Why |
| --- | --- |
| The pocket table (nominal centres from ICD-01 plus calibration offsets) lives in the firmware's saved variables; the service writes it during calibration and otherwise refers to pockets by id | Keeps coordinates out of the interface. **Chosen in this draft**; the alternative is the service sending coordinates |
| No sideways move with the head below travel height | The beam and a held card clear the pocket walls by 2 mm only at travel height (ICD-01 section 5) |
| A level change happens only in the well | ADR-0016: nothing else is tall enough |
| `HOME` raises the lift first, without knowing where it is, then homes reach, then track, then finds the lift's zero in the well | Finding T-0059: after a power cut the cup may be inside a pocket. How the lift rises safely with no position is **open** (README, conflict 6) |
| The lift is re-homed before any `TOUCH` is trusted after its motor has been off | A lift that sinks 0.5 mm unpowered (B-002 step 19 allows it) reads as 1.6 cards (`lanes/qa/thresholds.md`, in review) |
| Idle timeout does not switch the motors off while a job is running | Klipper de-energises an idle machine (finding T-0015) |

### 5. Starting values

| Setting | Value | Tag |
| --- | --- | --- |
| X, Y `rotation_distance`; steps per mm at 16 microsteps | 40; 80 | [derived] ADR-0003, ADR-0012 |
| Z `rotation_distance`; steps per mm | 8 (fallback screw: 2); 400 (1600) | [derived] ADR-0012 |
| `position_max` X, Y, Z | 649, 117, 141.3 plus overtravel | [derived] ICD-01 section 4 |
| `max_velocity`, `max_accel` | 200 mm/s, 1000 mm/s² | [assumed] finding T-0015 |
| `max_z_velocity`, `max_z_accel` | 50 mm/s, 300 mm/s² | [assumed] finding T-0015 |
| Touch speed | 5 mm/s | [assumed] finding T-0015 |

## Verification

- `simulation/klipper` (T-0040): the config and macros load and run in Klipper's batch mode in CI; a broken config is rejected.
- `simulation/twin`: implements these command names and error strings; `software/service` runs 53 tests against it.
- To add at F2: the twin driven by the macro stream from the simulated Klipper, so the real config moves the twin (proposed by finding T-0041).
- Bench: B-002 stage 2 runs `TOUCH`, `GRIP`, `RELEASE`, `LIFT` on the lift rig; `PROBE_ACCURACY` gives touch repeatability.

## Change log

- 2026-12-04, T-0023: first draft.
