# Lane report — `fw`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

Written by R-20261204-1528-worker-fw (T-0034). It gathers decisions already made in finding T-0015, ADR-0005,
ADR-0012, ADR-0016 and the motion interface ICD-03; it makes no new design decision. Documentation lookups were made
on 2026-12-01 by T-0015 and were not repeated today.

> **Status note (R-20261205-0802-synth, 2026-12-05).** Merged: T-0109 (a bounded touch by frame shift, `TOUCH EXPECT=` two-speed approach, `E_REACH_LIMIT` at 108.2 mm held to the CAD by CI; 18 macro checks). Review found the fast approach ignores the switch above the expected top, so `EXPECT` is not to be used until T-0137 guards it. `TOUCH SAMPLES=3` is refused 21 to 58 % of the time at the allowed noise (T-0137).

> **Status note (R-20261205-0156-synth, 2026-12-05).** Calibration is decided (T-0098, ICD-03 section 6): by touch on
> each pocket's lead-in, offsets per pocket in the firmware (C-60 kept), about 25 minutes for a first calibration
> `[derived from assumed]`. `CAL_TOUCH` and `SET_LEVEL_OFFSET` are proposed, not in the config (T-0128). The collision
> sweep found 0.38 mm under the ceiling after `HOME` (T-0129).

> **Status note (R-20261204-1757-synth, 2026-12-04).** Two statements below were overtaken the day this was merged; the next fw
> report refresh folds them in:
> - "Waiting on the physical world" says order O-001 carries the control board and one motor. It carries the board
>   only; the motors are in O-002, which is not written yet (`human/orders/order-01-bench.md`).
> - The twin now has all nine commands and a proposed `TRAY_RELEASE`, and five of the six error names (T-0063);
>   only `E_HOME_FAILED` and a shutdown state are missing (T-0100). The service has 60 tests and the twin 82.
> - **Added by R-20261204-1828-synth:** T-0072 (ADR-0020, ICD-03 section 3) changed three things this report states.
>   The lift now homes **upward** on one switch on the beam, with zero at the top and heights negative. The command
>   set grew to thirteen (`LIFT`, `TOUCH SAMPLES=n`, `SET_POCKET_OFFSET`, `TRAY_RELEASE`). `E_NO_TOUCH` and
>   `E_HOME_FAILED` no longer exist: Klipper's own messages replace them. The macros exist and run in CI
>   (`simulation/klipper/`), so "almost none of the firmware is written" is no longer true of the command set.

## Summary

This lane delivers the firmware: the software on the control board that turns "go to pocket 14" into motor steps,
switches the pump, valve and lights, and feels for the top of a stack. The design is settled on paper: stock Klipper
(free 3D-printer firmware) with nine named commands, and every decision that depends on a measurement made by the
service on the Pi, not by the firmware. **Almost none of it is written yet.** The real Klipper program loads a
placeholder three-axis machine file in CI, but that file has old travel limits and none of the nine commands, and no
motor has turned. One question is open and matters: how the machine finds its position safely after a power cut if
the pick head was left down inside a pocket (T-0072). Look first at decision 3: after any firmware fault the machine
drops the card it is holding and has to find its position again.

## Headline decisions

### 1. Firmware choice and where it runs

Chosen: **Klipper, unmodified, with Moonraker as the door the service knocks on.** The thinking half runs on your
Raspberry Pi 4; a small fixed half runs on the control board and does the precise timing. No custom firmware code:
the machine is described by one configuration file plus a short pin file for the board.

```
 phone / browser
      │  home network
      ▼
 ┌─────────────────────────── Raspberry Pi 4 ───────────────────────────┐
 │  SERVICE (lane app)       decides everything: which pocket, was the  │
 │    │        ▲             touch height right, is a card on the cup   │
 │    │        └── vacuum sensor, tray switches (read directly, I2C/pin) │
 │    ▼  named commands only (decision 2), local socket                  │
 │  MOONRAKER                passes commands in, results and faults out  │
 │    ▼                                                                   │
 │  KLIPPER (host half)      plans each move; holds the pocket positions  │
 └────┬───────────────────────────────────────────────────────────────────┘
      │  USB cable
      ▼
 CONTROL BOARD (SKR Mini E3 V3.0): Klipper's small half
      ├─ 3 motors: X track · Y reach · Z lift
      ├─ pump, valve, lights  (on / off)
      └─ 3 home switches + the cup's touch switch
```

| What the machine needs | How Klipper provides it | Tag |
| --- | --- | --- |
| Three axes, no hot end or heated bed | Cartesian X, Y, Z; no extruder or heater section is required | [verified: https://www.klipper3d.org/Config_Reference.html, 2026-12-01]; confirmed by a run [measured: CI job 142998143760, finding T-0040] |
| Pump, valve, lights on and off | A named output pin each; all go off on any fault | [verified: same page, 2026-12-01] |
| "Lower until the cup touches, tell me the height" | Its bed-probe command, with the cup's switch as the probe | [verified: https://www.klipper3d.org/G-Codes.html, 2026-12-01] |
| Send a command, wait, learn if it worked | Moonraker's script call returns when the command has finished or failed | [verified: https://moonraker.readthedocs.io/en/latest/external_api/printer/, 2026-12-01] |
| Runs on the Pi you own | A Raspberry Pi 4 is a recommended host | [verified: https://www.klipper3d.org/FAQ.html, 2026-12-01] |

The axis letters are fixed: **X = track, Y = reach, Z = lift.** Z has to be the lift because the touch command only
moves Z, and only downward (finding T-0015).

Four things Klipper cannot do shaped the rest of the design. None forced a different firmware.

| Klipper's limit | What the design does about it |
| --- | --- |
| It cannot read the vacuum sensor | The sensor is wired to the Pi and the service reads it (ADR-0012). "Is a card on the cup?" is asked between commands, not inside one |
| A command cannot act on what it has just measured | No single "pick" command. A move is eight short commands, nine when the card is photographed, and the service decides between them [derived: the cycle in ICD-03 section 1] |
| It knows a box of travel limits, not the shape of the wall | The service may only use the named commands, which never travel sideways with the head down (decision 2, RK-22) |
| It cuts motor power on a fault and after 600 s idle [verified: https://www.klipper3d.org/Config_Reference.html, 2026-12-01] | The lift must hold its place unpowered: a mechanical property, tested in B-002 steps 19–20. The firmware keeps motors on during a job and re-finds the lift's zero afterwards |

Why: it was the firmware named in the approved architecture; it is free and widely documented; the control board
chosen in ADR-0005 ships with a stock Klipper pin file; and everything the machine needs is a documented feature.
Evidence: finding T-0015 (documentation), finding T-0040 (the real program run in CI), ADR-0005 (board), ADR-0012
(sensor on the Pi, lift drive numbers). Judgment call? Yes: no other firmware was compared, and "stock, no custom
code" is a choice (see the table below).

### 2. The set of motion commands the service uses

Chosen: **nine named commands and nothing else.** The service never sends coordinates or raw motion codes; it names
a pocket by number and the firmware knows where that is. The full contract is the interface document ICD-03,
which this lane owns from now on.

| Command | In plain words | Can refuse with |
| --- | --- | --- |
| `HOME` | Find where all three axes are, then wait in the well (the tall space at the left end). Must be safe from any position | `E_HOME_FAILED` |
| `PARK` | Go and wait in the well | `E_NOT_HOMED` |
| `GOTO_POCKET POCKET=n` | Put the cup above pocket *n*, head up. Changes level only in the well | `E_NOT_HOMED`, `E_HEAD_DOWN`, `E_UNKNOWN_POCKET` |
| `GOTO_STATION` | Hold the card over the camera | `E_NOT_HOMED`, `E_HEAD_DOWN` |
| `TOUCH` | Lower until the cup's switch trips; the height is then readable | `E_NOT_HOMED`, `E_NOT_AT_POCKET`, `E_NO_TOUCH` |
| `GRIP` | Pump on, cup to vacuum | — |
| `RELEASE` | Cup to open air, pump off | — |
| `LIFT` | Raise the head to travel height | `E_NOT_HOMED` |
| `LIGHTS ON=0/1` | Camera lights off or on | — |

One card moved from one pocket to another:

```
GOTO_POCKET from → TOUCH → GRIP → LIFT → [GOTO_STATION, photo] → GOTO_POCKET to → TOUCH → RELEASE → LIFT
```

Between every two steps the service checks something: the touch height against what the catalog expects, the vacuum
after `GRIP` and again after `LIFT`, the vacuum gone after `RELEASE`.

Rules the firmware keeps whatever it is asked (ICD-03 section 4):

- No sideways move with the head down. At travel height a held card clears the pocket walls by 2 mm [derived: ICD-01 section 5].
- The lift changes level only in the well; nothing else is tall enough (ADR-0016).
- Pocket positions come from a calibration run on the real machine, stored by the firmware, not from the drawings (call C-60).
- The lift's zero is found again before a touch height is trusted, if its motor has been off: the allowed sink of
  0.5 mm would read as 1.6 cards [assumed threshold: `lanes/qa/thresholds.md` TH-P11].

Starting numbers, all to be replaced by bench results:

| Setting | Value | Tag |
| --- | --- | --- |
| Travel: track, reach, lift | 649, 117, 141.3 mm | [derived: ICD-01 section 4, from ADR-0016] |
| Steps per mm: track, reach, lift | 80, 80, 400 | [derived: ADR-0003, ADR-0012; belt and 8 mm-lead screw] |
| Top speed and acceleration, track and reach | 200 mm/s, 1000 mm/s² | [assumed] finding T-0015 |
| Top speed and acceleration, lift | 50 mm/s, 300 mm/s² | [assumed] finding T-0015 |
| Touch speed | 5 mm/s | [assumed] finding T-0015 |
| Motor current | 1.0 A | [assumed] ICD-02 section 2 (T-0015's sketch said 0.8; `elec` owns the figure) |

What does not exist yet: **none of the nine commands is written as a Klipper macro.** The file CI loads
(`simulation/klipper/config/machine.cfg`) has the three axes, pump, valve and probe only, with travel limits of
660, 200 and 200 mm from before ADR-0016, and no lights output. T-0072 writes the commands, the limits and the safe
homing order, and is expected to add a tenth command for the retriever to release a tray latch (ADR-0016; in the MVP
a press of the hand does it).

Why: a short fixed vocabulary can be tested exhaustively, in the twin and in Klipper itself, and keeps a software
bug from driving the head through a wall. Evidence: ICD-03; finding T-0015 (first six commands); findings T-0041
and T-0059 (why `LIFT`, `GOTO_STATION` and the error names were added). The twin implements seven of the nine
(not yet `GOTO_STATION` or `LIGHTS`, T-0063) and the service's 60 tests run against it [measured: this session,
`python3 -m pytest software/service`]. Judgment call? Yes: C-60 (firmware holds the pocket positions).

### 3. How faults are detected and reported

Chosen: **two kinds of trouble, told apart by the firmware's state, never by guessing from text.**

| | A refused command | A shutdown |
| --- | --- | --- |
| Example | "Go to pocket 99" (no such pocket); a sideways move asked for with the head down | The USB cable or 24 V plug pulled; a motor driver fault; the app's stop |
| What the firmware does | Nothing moves. Replies with one of six fixed names (`E_NOT_HOMED`, `E_HEAD_DOWN`, `E_NOT_AT_POCKET`, `E_UNKNOWN_POCKET`, `E_NO_TOUCH`, `E_HOME_FAILED`) | Motors, pump, valve and lights all off at once |
| The card on the cup | Still held | **Dropped** |
| Does it still know where it is? | Yes | **No** |
| What happens next | The service corrects itself and carries on | The service restarts the firmware, runs `HOME`, then looks for the card with touches and marks the pockets involved as unverified (`software/service/STATE_MACHINE.md` section 7) |

What the firmware detects by itself: a move asked for before homing, a move outside the travel box, a home switch
never found, a touch that reaches the bottom of its stroke without tripping, loss of contact with the board, a
driver fault. What it **cannot** detect, and the service does instead: a card missing from the cup or two cards on
it (vacuum sensor and touch heights), a jam (the touch trips too high), an open tray (switch loop on the Pi), a
command that never returns (the service's own timer, 30 s [assumed], `STATE_MACHINE.md`). A skipped motor step is
detected by nobody until the next touch height or home is wrong.

Stopping: the app's stop uses Moonraker's emergency-stop call, which acts at once; the ordinary command route "will
not immediately stop the printer" [verified: https://moonraker.readthedocs.io/en/latest/external_api/printer/, 2026-12-01].
There is no physical stop button in the MVP; pulling the 24 V plug is the hardware stop (call C-46, `elec` report).
Either way it is a shutdown: the held card falls where it is.

Why: Klipper reports every error as a line of text, so fixed names at the start of the line are the only reliable
signal for a refusal; and a shutdown always loses position, so pretending to resume would be worse than starting
from `HOME`. Evidence: finding T-0015 (gaps 4 to 6), ICD-03 section 3, `STATE_MACHINE.md` sections 6 and 7
(each recovery path has a named test against the twin). Judgment call? Partly: dropping the card on a fault follows
from pump and valve defaulting to off, which is chosen so nothing stays powered after a fault.

**Open, and the main risk in this lane:** `HOME` must be safe when the cup was left down inside a pocket and the lift
has sunk. The agreed order is lift first, then reach, then track, then the lift's zero in the well. But the lift does
not know its height at that moment, and inside a closed bin there is 1.9 mm above the beam at travel height [derived:
ADR-0016, `docs/interfaces/README.md` conflict 6], so a blind raise can hit the bin above. The likely answer is a
second, upward-facing switch on the lift carriage, which is one more bought switch and one more input. T-0072 decides.

## Free to change without re-approval

- Speeds, accelerations, motor currents, touch speed, number of touches per measurement, pauses after grip and release.
- Which board pin does which job; pin names; how the configuration is split into files.
- The internals of each command, and the homing order and means (including adding a home switch), so long as
  `HOME` stays safe from any position.
- Adding commands (tray release, a calibration routine, a bench test script) or folding `LIGHTS` into `GOTO_STATION`.
- Renaming commands or error names before ICD-03 freezes at G2, with the twin and service changed in the same step.
- Idle time before the machine parks and releases its motors; where it parks.
- Where the pocket-position table is stored (firmware or service), since nothing a user sees changes.
- The Klipper and Moonraker versions, kept current.

## Would need re-approval

- A firmware other than Klipper, or custom firmware code (a patched Klipper or an add-on module) that a builder
  must install beyond stock Klipper and a configuration file.
- Firmware that needs a computer other than the Raspberry Pi 4, or a second control board.
- Decisions moving from the service into the firmware: the firmware judging a pick good or bad, or retrying by itself.
- The service being allowed to send raw moves or coordinates during normal running.
- A fault that leaves the pump or motors powered, or recovery that resumes after a shutdown without re-finding position.
- A fourth motor-driven axis.
- A setup step that asks the builder to compile firmware by hand with no script or ready-made file to flash [assumed
  boundary: R11 asks for a first-time builder].

## Supporting ADRs and findings

- `lanes/fw/findings/T-0015.md` — what Klipper can and cannot do, with every documentation link; the first config sketch.
- `docs/interfaces/ICD-03-motion.md` — the contract: commands, readable values, error names, firmware rules, starting values. Owned by this lane.
- `lanes/sim/findings/T-0040.md` and `simulation/klipper/` — real Klipper run in CI; what that does and does not model.
- `lanes/sim/findings/T-0041.md` — the twin's command names; why touch repeatability matters.
- `lanes/app/findings/T-0059.md` and `software/service/STATE_MACHINE.md` — the logic the firmware leaves to the service; recovery.
- `docs/decisions/ADR-0005-controller-and-power.md`, `docs/interfaces/ICD-02-electrical.md` — board and pin table.
- `docs/decisions/ADR-0003-axes.md`, `docs/decisions/ADR-0012-f1-reconciliation.md` — drives and the firmware numbers that follow.
- `docs/decisions/ADR-0016-bin-module-mechanics.md`, `docs/interfaces/ICD-01-mechanical.md` — travel, the well, the tray latch.
- `lanes/qa/thresholds.md` — TH-P11, TH-P12 (lift sink and hold), touch repeatability.
- `docs/risks.md` — RK-06 (lift sinks unpowered), RK-21 (fault in mid-move), RK-22 (picker hits the wall).

## What is proven, and how

| Claim | How it was shown |
| --- | --- |
| Klipper has every feature in decision 1's first table | Its official documentation, read 2026-12-01 (finding T-0015). Reading, not running |
| The real Klipper (v0.14.0) loads a three-axis machine with pump, valve and touch probe, with no extruder or heater, and rejects a wrong pin name | CI job `sim-klipper` on every change (finding T-0040). A placeholder file on a stand-in controller: **not the nine commands, not this board's pins, not the current travel limits** |
| The command and error names are enough to file, fetch and recover | The service's state machine passes 60 tests against the twin, and the twin 42 of its own [measured: this session; CI `service`, `sim twin`]. The twin has seven of the nine commands and four of the six error names (no `GOTO_STATION`, `LIGHTS`, `E_NO_TOUCH`, `E_HOME_FAILED`), and it is our own model, not Klipper |
| A move is refused before homing and outside the travel limits | Klipper FAQ (finding T-0015). Not exercised in CI |

Not proven by any of this: that the commands, once written, load and behave in Klipper; anything through Moonraker
(the CI attempt to run it failed three times, finding T-0040); that homing is safe with the head down; that touches
repeat to 0.030 mm; that the assumed speeds move the axes without lost steps; how long a move really takes. The
first three can be shown in CI. The rest needs the bench.

## Judgment calls

| Call | Chose | Alternative | Cost to switch |
| --- | --- | --- | --- |
| Firmware | Klipper, as the approved architecture named it; no other firmware was compared | Marlin or grblHAL on the same board | Rewrite the configuration and the service's motion adapter; the nine commands and the twin stay |
| Custom code | Stock Klipper only; the vacuum sensor is read by the service | A Klipper add-on that reads the sensor, so the firmware could stop a move itself | An add-on module to write, install and keep working across Klipper updates |
| Where pocket positions live (C-60) | In the firmware; the service names pockets by number | The service sends coordinates | One macro's parameters and the service's adapter |
| Stopping (C-46, from `elec`) | App stop through the emergency-stop call; no button | A wired stop button | One bought part; firmware unchanged if it cuts 24 V |
| On a fault | Everything off, card dropped, start again from `HOME` | Keep the pump running through a fault to hold the card | Changes the pump's fault default; a stuck-on pump after a crash is the price |
| Idle | Park and release the motors after 600 s [assumed], never during a job | Hold the motors on always | One line; warmer motors and drivers in a closed PLA base |
| Report approval notice | Not added to `human/INBOX.md`, which ADR-0014 retired; the synthesizer lists this report in `human/REVIEW.md` | Append to the archived inbox as the task's older wording says | One line |

## Waiting on the physical world

- **O-001, the bench parts list** (approved by Tyler on 2026-12-04; he orders once, when the design is integration
  tested and the plans are final) carries the control board and no motor (motors are O-002). Until it arrives
  no configuration can be flashed or run on real hardware.
- **B-002, pick rig, stage 2** (lift axis; its parts are not yet priced, T-0077 then O-002) is where the firmware
  first matters: `TOUCH`, `GRIP`, `RELEASE`, `LIFT` on a real lift; touch repeatability from Klipper's own
  repeated-touch statistic against ≤ 0.030 mm [assumed threshold: TH-H2]; steps 19–20 for the lift holding unpowered.
- Values in use until then, all [assumed]: speeds and accelerations in decision 2's table; touch speed 5 mm/s;
  motor current 1.0 A; release pause 300 ms; idle time 600 s; command timeout 30 s.
- Nothing in this lane needs buying beyond what `elec` and `mech` already list, unless T-0072 adds a second lift switch.

## Missing decisions (each is a task, not a question)

- The nine commands as Klipper macros, current travel limits, safe homing with the head down, the tray-release
  command, 1.0 A, and accepting or changing ICD-03's names: **T-0072** (ready).
- A pin file for the real board, checked in CI against that board's own pin names, with the lights output
  (proposed in findings T-0040, T-0033 and T-0034; waits on ICD-02's tray input, T-0071).
- Commands driven through Moonraker in CI, to settle its timeout and local-access behaviour (proposed in
  findings T-0040 and T-0034).
- The calibration routine that fills the pocket-position table, and the bench script for B-002 stage 2 (proposed
  in finding T-0034).
- How a first-time builder gets firmware onto the board without compiling it by hand (proposed in finding T-0034).
