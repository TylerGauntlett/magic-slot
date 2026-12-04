# `simulation/klipper/` — the real Klipper, with no machine attached

Klipper is the motion firmware the machine will use (finding T-0015). This folder runs the real Klipper host
software against a sample config of our machine, on any Linux computer, with no controller board, no motors and
no Docker. It answers one question: **does Klipper accept this config and these commands?**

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
5. fails if Klipper rejected the config or any G-code line, or produced no motor steps.

Everything it downloads or builds goes in `simulation/klipper/.work/` (not committed). The first run took 23 s
on a GitHub runner [measured: CI job 142998143760]; later runs reuse `.work/`.

To check another config or G-code file: `simulation/klipper/run.sh path/to/printer.cfg path/to/file.gcode`.
After a run, `.work/run-<config name>/commands.txt` lists every controller command and `klippy.log` is Klipper's log.

## Files

| File | What |
| --- | --- |
| `run.sh` | The one command above |
| `config/machine.cfg` | The machine: three axes (X track, Y reach, Z lift), `pump` and `valve` outputs, cup contact switch as a probe. Pins are named by role. All numbers are placeholders |
| `config/mcu-linux.cfg` | Maps the role names to pins of the "Linux process" controller |
| `config/printer-batch.cfg` | The two files above joined; this is what `run.sh` loads |
| `config/bad-pin.cfg` | A deliberately broken config; CI checks it is rejected |
| `smoke.gcode` | Home, travel, pump on, probe down, lift, travel, valve pulse, everything off |

When `fw` writes the real config, keep the split: one file for the machine, one small file per controller for
pins. The machine file can then be checked here unchanged, and only the pin file differs on the real board.

## What this does and does not prove

Batch mode has no controller at all: Klipper computes every command and nobody answers.

| Proven by a passing run | Not modelled — do not conclude anything about these |
| --- | --- |
| The config parses: every section, option and pin name is valid for the Klipper version pinned | **Switches.** Homing "succeeds" with no switch; nothing checks that a switch exists, is wired, or has the right polarity |
| Every G-code line and macro is accepted, and moves stay inside the travel limits in the config | **The probe.** `PROBE` always "touches" at the lowest allowed height (`position_min`, −2 mm in the sample), not at a stack of cards [measured: CI job 142998143760, log line "bed will contact at z=-2.000000"] |
| Klipper can plan the moves at the configured speed and acceleration, and how long they take by its own clock (86.85 s for `smoke.gcode`) [measured: same job] | **Missed steps, stalls, skipped belts, backlash.** Every step commanded is assumed taken |
| The order and count of controller commands (1,829 step commands, 10 output changes, 14 homing commands for `smoke.gcode`) [measured: same job] | **Real time.** Nothing runs at machine speed; "timer too close" and communication errors cannot appear |
| | **The board.** Pin names here are the Linux-process controller's, not the real board's; driver chips (TMC2209 over UART), currents and voltages are absent from the sample config |
| | **Moonraker.** Batch mode reads a file; the HTTP API the Pi service will use is not involved |
| | **Vacuum, cards, friction.** Out of scope for any simulation (ADR-0007) |

Klipper's own documentation says batch-mode output "is useful for testing and inspection; it is not useful for
sending to a real micro-controller" [verified: https://www.klipper3d.org/Debugging.html, 2026-12-01].

## CI

`.github/workflows/sim-klipper.yml` runs `run.sh` on every pull request that touches this folder, then checks
that `config/bad-pin.cfg` is rejected.

## Not done yet

- **Running inside an agent session.** The script has only been run on GitHub's runners. Agent sessions on this
  project are limited to this repository on GitHub, so the clone in step 1 was not attempted there.
- **The container route with Moonraker** (Klipper + Moonraker + a simulated ATmega644p in real time). Three
  attempts in CI did not get our config loaded; what was learned is in `lanes/sim/findings/T-0040.md`.
