# `simulation/klipper/` — the real Klipper, with no machine attached

Klipper is the motion firmware the machine will use (finding T-0015). This folder runs the real Klipper host
software against the machine's config, on any Linux computer, with no controller board, no motors and
no Docker. Since T-0072 the config holds the named commands of `docs/interfaces/ICD-03-motion.md`, so the folder
answers two questions: **does Klipper accept this config and these commands?** and **do the commands keep the
head out of the walls, whatever they are sent?** The first is answered by Klipper itself, the second by a small
model of the machine (`test_macros.py`).

## One command

```sh
simulation/klipper/run.sh
```

It needs `git`, `make`, `gcc` and `python3` (3.11 is what CI uses), and network access to
`github.com/Klipper3d/klipper` and PyPI. On a clean machine it:

1. clones Klipper at the pinned tag (`v0.14.0`; override with `KLIPPER_REF`),
2. installs Klipper's Python requirements into a private virtual environment,
3. builds Klipper's controller code for its "Linux process" target, which produces the *data dictionary*
   (`out/klipper.dict`): the list of commands and pin names that controller understands,
4. runs Klipper in **batch mode**: it reads `config/printer-batch.cfg`, executes `smoke.gcode`, and writes the
   commands it would have sent to the controller into a file instead of a serial port,
5. fails if Klipper rejected the config or any line, or produced no motor steps,
6. runs `refuse.gcode` the same way and fails unless Klipper reports exactly the refusals that file lists,
7. runs `test_macros.py` (below) with the Python that Klipper itself uses,
8. runs `facts.sh`, which prints the Klipper documentation and source lines the config relies on and fails if
   an error message that ICD-03 tells the service to recognise is no longer in Klipper's source.

Everything it downloads or builds goes in `simulation/klipper/.work/` (not committed). The first run took 23 s
on a GitHub runner [measured: CI job 142998143760]; later runs reuse `.work/`.

To check another config or G-code file: `simulation/klipper/run.sh path/to/printer.cfg path/to/file.gcode`.
After a run, `.work/run-<config name>/commands.txt` lists every controller command and `klippy.log` is Klipper's log
(`.work/run-refuse/` for the refusals). With two arguments only steps 1 to 5 run.

## The model: `test_macros.py`

```sh
python3 simulation/klipper/test_macros.py      # needs only Python and jinja2; runs in an agent session
```

Batch mode has no switches and no walls, so it cannot say where the head would physically be. This script reads
the same `config/machine.cfg`, renders each command with Jinja2 the way Klipper does, and runs the result on a
model that keeps two positions: where the firmware believes the head is, and where it really is. They differ after
a power cut. On every move it checks the rules of ICD-03 section 4: no sideways move below travel height, no level
change outside the well, nothing driven into a ceiling or through a floor. Twenty-six checks, among them: `HOME` from
2,000 random power cuts (cup down in a pocket or part of the way through any move, lift sunk up to 0.5 mm, either level), 36,000 random commands in
any order, every pocket reached at its ICD-01 centre, and the travel limits against `simulation/twin/params.py`.
One check feeds the model the old homing order (reach first) and requires it to report a crash. Since T-0109 the model also knows a cup switch that never trips: `TOUCH` must stop within its bound (2.0 mm under the floor, or 5.0 mm under `EXPECT`), and one check feeds it the old unbounded `TOUCH` and requires a crash. Since T-0137 it also knows a card lodged in a pocket's mouth (or a held card stopped on it): a plain move into it, or a probe meeting anything faster than 20 mm/s, is a crash; `TOUCH` finds the surface at 20 mm/s with the switch live and then measures at 5 mm/s, and one check requires T-0109's plain fast approach to crash on a lodged card. Since T-0122 it also knows the carried-card travel rule: a track or level move with the pump on and the cup forward of motion Y 10.75 is a crash; every pocket-to-pocket travel, the station and `PARK` must take `simulation/twin/movetime.travel_path`'s corners, and one check removes the rule and requires the crash. Since T-0466 it knows the places where the lift's home switch has nothing over it (ICD-01 section 5, ADR-0020 Amendment 1): with the cart half out of the tower on the bottom level `HOME` ends in Klipper's `No trigger on stepper_z after full movement` and passes once the cart is slid into the well; the same cuts on the wall as it was drawn before T-0465 drive the lift into the bin over the first pocket column, and one check requires that crash. The model's wall is the one cad has drawn since T-0465. Since T-0244 it reads every switch through its wiring (normally closed, pull-up, the `!` from `machine.cfg`): a broken wire on a home switch fails `HOME` on that axis, on the cup switch refuses `TOUCH` before the probe moves, on the wall-end switch refuses `MEASURE_WALL` before the cart moves; and one check gives each switch `^!` and requires it to read pressed at rest. The check that the held-card reach limit equals the CAD's needs `build123d`; `run.sh` skips it and CI runs it in a step of its own.

It is our model of G-code, not Klipper, and geometry, not physics.

## Files

| File | What |
| --- | --- |
| `run.sh` | The one command above |
| `config/machine.cfg` | The machine: three axes (X track, Y reach, Z lift), `pump`, `valve` and `lights` outputs, cup contact switch as a probe, the homing order, and the ICD-03 commands as macros. Pins are named by role. Geometry sits in `[gcode_macro _CC]` |
| `config/mcu-linux.cfg` | Maps the role names to pins of the "Linux process" controller |
| `config/printer-batch.cfg` | The two files above joined, plus where calibration offsets are saved; this is what `run.sh` loads |
| `config/mcu-skr-mini-e3-v3.cfg`, `config/printer.cfg` | The same for the real board (ADR-0005). Loaded by CI in `fw-board` against the board's own data dictionary (T-0117); never on hardware |
| `config/rig.cfg` | B-002's pick rig: includes `machine.cfg` and changes what a lift without track and reach needs (T-0596). Run by the workflow `bench pages`, with the cycle script `lanes/fw/pick_cycles.py` |
| `config/bad-pin.cfg` | A deliberately broken config; CI checks it is rejected |
| `check_pins.py` | Holds the real pin file to ICD-02 section 2 (every assigned pin aliased once and only once, no spare used, nothing ICD-02 does not list), to Klipper's own config for the board (each motor's direction, enable, endstop and driver UART pins for the socket ICD-02 names) and to the board build's data dictionary (every pin exists, used or not). Since T-0244 it also holds the switch polarity: each pin ICD-02 writes with its modifiers (`^PC0`) is read with the same modifiers in `machine.cfg`. `--self-test` breaks each rule once and must see it caught. CI: `sim-klipper` without the dictionary, `fw-board` with it (T-0099) |
| `smoke.gcode` | One of every command the service may send: file a card across two levels by way of the photo station, calibrate, touch twice, release a tray, park |
| `refuse.gcode` | Commands that must be refused, with the refusals expected |
| `test_macros.py` | The model described above |
| `live_track.py` | `HOME` on the real Klipper with a board that steps: a stalled track motor (T-0369), the look for one on level changes (T-0494), and a lift with nothing over its home switch (T-0466). About eight minutes; CI: `sim-klipper` |
| `timing.gcode`, `config/printer-timing.cfg` | Moves whose duration Klipper reports from its own planner clock. CI compares them with `simulation/twin/movetime.py`, which the twin's clock is built on (T-0082) |
| `facts.sh` | Prints what we rely on from Klipper's own documentation and source |
| `carry_clock.py` | Prices every storage-to-storage travel, empty and carried, on Klipper's own planner clock (through `config/printer-timing.cfg`'s `_TI`) and compares with the twin: the travel rule's cost (T-0122). CI: `sim-klipper` |
| `replay.py`, `config/printer-e2e.cfg`, `config/sim-replay.cfg`, `bad-stream.gcode` | The end-to-end replay (below, T-0175) |

The split is kept: one file for the machine, one small file per controller for pins. The machine file is
checked here unchanged, and only the pin file differs on the real board.

## What this does and does not prove

Batch mode has no controller at all: Klipper computes every command and nobody answers.

| Proven by a passing run | Not modelled — do not conclude anything about these |
| --- | --- |
| The config parses: every section, option and pin name is valid for the Klipper version pinned | **Switches.** Homing "succeeds" with no switch; nothing checks that a switch exists, is wired, or has the right polarity |
| Every command and macro is accepted, and moves stay inside the travel limits in the config. A refused command is reported with its error name and nothing else breaks | **The probe.** `PROBE` always "touches" at the lowest allowed height (`position_min`), not at a stack of cards [measured: CI job 142998143760, log line "bed will contact at z=-2.000000" with the first sample config]. `test_macros.py` models touches at a stack height instead |
| Klipper can plan the moves at the configured speed and acceleration, and how long they take by its own clock | **Missed steps, stalls, skipped belts, backlash.** Every step commanded is assumed taken |
| The count of controller commands (4,188 for today's `smoke.gcode`, of which 4,048 step commands) [measured: CI job 145169161018] | **Real time.** Nothing runs at machine speed; "timer too close" and communication errors cannot appear |
| | **The board.** Pin names here are the Linux-process controller's. The real board's pin file is loaded by `fw-board` (T-0117), which proves its pin names exist on the board's processor; driver chips (TMC2209 over UART), currents and voltages are still unchecked |
| | **Moonraker.** Batch mode reads a file; the HTTP API the Pi service will use is not involved |
| | **Vacuum, cards, friction.** Out of scope for any simulation (ADR-0007) |

Klipper's own documentation says batch-mode output "is useful for testing and inspection; it is not useful for
sending to a real micro-controller" [verified: https://www.klipper3d.org/Debugging.html, 2026-12-01].

## The end-to-end replay (T-0175)

The end-to-end suite (`simulation/e2e`) writes, per scenario, every command the real service sent the twin, as
ICD-03 G-code (`simulation/e2e/stream.py`). `replay.py` runs each stream through Klipper's batch mode with
`config/printer-e2e.cfg`, which is `printer-batch.cfg` (machine.cfg and the Linux-process pins, as `run.sh` loads
them) plus the replay-only macros of `config/sim-replay.cfg`. The suite runs at 2, 3 and 4 columns (T-0177) and a
stream says its width on its second line (`; columns: 4`). Every width replays with the same config, byte for byte:
the firmware has no width setting (`_CC.cols` went in T-0263; `MEASURE_WALL` counts the wall), and the width reaches
Klipper only as the striker's place (`_SIM_STRIKER`). `[stepper_x] position_max` is the four-column striker's (T-0169).
`test_macros.py` holds that config to the twin for every pocket id at every width. Pocket ids are ICD-01 section 2's, by column. Before each
command a `_SIM_STEP` line says what the twin answered; replay.py reads the markers back from Klipper's log and fails
a stream on:

| Kind | What |
| --- | --- |
| `refused` | Klipper refused a command the twin carried out |
| `disagree` | the twin refused and Klipper did not, or both refused with different `E_` names |
| `text` | both refused with the same name, and the twin's text after it (`; text:` on its `_SIM_STEP`) is not machine.cfg's (T-0264) |
| `parameter` | a parameter the command's macro does not read (Klipper ignores those silently) |
| `command` | a line that is not one of machine.cfg's commands (its macros not starting with `_`) |
| `range` | Klipper's "Move out of range" |
| `klipper` | any other error Klipper logged, or a stream whose steps Klipper did not all reach |

`replay.py --self-test` replays `bad-stream.gcode` and passes only if it is failed for exactly the problems it lists,
one or more of every kind. CI (`sim e2e`) runs the self-test, then every stream.

**Side by side (T-0496).** The streams run one klippy process each, as many at once as there are processors
(`--jobs N` sets it), and are reported in the order given. No two share a file: each klippy gets its own variables file,
because the one `printer-batch.cfg` names in `/tmp` would be read and written by all of them. A klippy that dies or does
not end within 300 s fails its own stream by name and the rest still run; the self-test plants both beside good streams.

**The shims.** Batch mode has no switch, no mains and no clock, so a probe "trips" at the end of its travel and the
state never changes by itself. After each `TOUCH` both accepted, `_SIM_TRIP` raises the head to where the twin's
switch tripped (it refuses if that is below where Klipper's bounded probe stopped: the two disagree on TOUCH's bound);
after a failed probe, a failed home, a power cut or shutdown, and the idle timeout, `_SIM_PROBE_ERROR`,
`_SIM_HOME_FAILED`, `_SIM_RESTART` and `_SIM_IDLE` set machine.cfg's variables as its own code leaves them, and `M84`
where Klipper switches the motors off. replay.py checks that `_SIM_IDLE` is `[idle_timeout]`'s code word for word and
that `_SIM_RESTART` sets each variable to machine.cfg's starting value. No service command is replaced by a shim.

| A passing replay proves | It does not prove |
| --- | --- |
| Every command the service sent in every scenario, with its parameters, is one machine.cfg has and accepts in the state the twin was in, and Klipper planned every move inside the travel limits | Anything batch mode cannot show (the table above): switches, the probe, steps, real time, Moonraker |
| The twin's refusals and Klipper's agree on every command the twin refused: 42 refusals of `E_NOT_HOMED`, `E_HEAD_DOWN`, `E_NOT_AT_POCKET`, `E_UNKNOWN_POCKET`, `E_CARD_HELD`, `E_BAD_PARAMETER` and `E_WALL_COUNT` (T-0195, `simulation/e2e/test_refusals.py`); every step after a refusal is replayed too (replay.py switches off batch mode's exit on a command error) | `E_REACH_LIMIT`, which no command the service sends can meet (`test_macros.py` compares the twin and Klipper on it, T-0367); commands never carried out in a stream: `TOUCH SAMPLES/EXPECT` (only refused), `CAL_TOUCH`, `SET_LEVEL_OFFSET` (T-0216), `TRAY_RELEASE` |
| An unknown command anywhere, a macro body included, fails the stream (Klipper reports it only at INFO; `--self-test` plants one in `LIGHTS`) | |
| Two mutations are caught: `held_y_max` 50 (E_REACH_LIMIT on a carried move) and `plunge` 38 (the twin trips below Klipper's bound) [measured: T-0175 session] | That the twin's state after a fault is the firmware's: the shims assume it |

## CI

`.github/workflows/sim-klipper.yml` runs `run.sh` (all eight steps) on every pull request that touches this
folder, then checks that `config/bad-pin.cfg` is rejected.

## Not done yet

- ~~Running inside an agent session.~~ Done: on 2026-12-06 (T-0175) an agent session cloned the pinned tag and ran
  `run.sh` and `replay.py` [measured: T-0175 session]. Whether a session can reach github.com varies; CI always can.
- **The container route with Moonraker** (Klipper + Moonraker + a simulated ATmega644p in real time). Three
  attempts in CI did not get our config loaded; what was learned is in `lanes/sim/findings/T-0040.md`.
