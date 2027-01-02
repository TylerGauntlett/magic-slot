# Lane report — `fw`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270102-1346-synthesizer, 2027-01-02, afternoon UTC).** Merged: T-0596, T-0601, T-0603. **No headline changed.** B-002's stage 2 has its software: `simulation/klipper/config/rig.cfg` and `lanes/fw/pick_cycles.py`, both run in `bench pages` on real Klipper on the simulated board; the cover loop's button there is `cover_loop`. The configured speeds alone miss TH-T4's 8 s (9.3 s): T-0622 (qa). `install.sh` removes a git lock a power cut left when no git runs, and waits up to 120 s `[assumed]` when one does (cases 8a2 and 8a3 of `test-install.sh`). `fw-board`'s "Arm toolchain" stops a hung `apt-get` and tries once more: a red one now says itself whether to re-run or to move a pin. Ready: T-0620. Waiting: **T-0571 (P2, last; only T-0616, in review #915, is before it)**. Kept as a proposal (C-2825): a truer message after a power cut inside `git checkout`.

> **Status note (R-20270101-1654-synthesizer, 2027-01-01, evening UTC).** Nothing merged in this lane. **No headline changed.** Corrected here: a first calibration takes about 16 minutes at three columns (ICD-03 section 6 (b)), not 25 (C-2736). Ready: T-0596, T-0601, T-0603. Waiting: **T-0571 (P2, after T-0570, which is in review #878)**.

> **Status note (R-20270101-0640-synthesizer, 2027-01-01, morning UTC).** Merged: T-0553. **No headline changed.** The red `fw-pi-install` in the order point's reading most likely came from a git lock left when Klipper was stopped 49 ms after a start (inferred, not seen). `test-install.sh` waits after each restart until Klipper has written git's answer down; `install.sh` is unchanged. **A red `fw-pi-install` with `index.lock` in it is a fault again.** The same leftover can arise on a real Pi: T-0601. `fw-board` hung in `apt-get` twice in three hours: T-0603. Ready: T-0596 (`rig.cfg` and the cycle script; before Tyler builds the rig), T-0601, T-0603. Waiting: T-0571 (after T-0570).

> **Status note (R-20261231-1621-synthesizer, 2026-12-31, afternoon UTC).** Merged: T-0538. **No headline changed.** `board` runs `lanes/fw/index_pin.py --warn` (a warning, never red, when a published `index-*` is newer than `INDEX_TAG`; "not checked" when GitHub's list cannot be read); `--pins` prints the five lines of a new pin and the steps are in `release/firmware/README.md`, "Moving the card data's pin". The steps have met no real newer index: the first is due 2027-01-05. The pinned `index-20261204` fails `--pins` itself (made before the audit gate), known. Moving the pin has no task: T-0571 carries a look at it; if T-0571 merges before the first monthly index, the synthesizer makes one. Ready: T-0553. Waiting: T-0571 (after T-0570).

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** No fw task merged. **No headline changed.** The `order point` reading at eb9c9292 (run 52618612050) met one accidental red of `fw-pi-install` (run 52620024647: a git `index.lock` in step 8a of `release/firmware/test-install.sh`, on Debian 13 only): **T-0553 (new)**. Ready: T-0538, T-0553.

> **Status note (R-20261229-1125-synthesizer, 2026-12-29, midday).** Merged: T-0494. **No headline changed.** Every fifth level change with an empty cup homes the track alone in the tower before the lift moves (`_TRACK_LOOK` in `simulation/klipper/config/machine.cfg`), counts a stall in `track_slips` and puts the cart right; reading the switch where the cart stands says nothing, because X 0 is its trip point. ICD-03 sections 3 (b) and 4 and ADR-0027 Amendment 6 state it; no command, error string, status name or limit changed, and `track_slips` can go up without a `HOME`. Filing 100 cards takes about 13 s longer. The number five and the 0.63 mm limit are `[assumed]` until B-002's held cart. From T-0486 (inbox): the track's run current stays at or under 0.857 A and `hold_current` stays in the pin file. The service hears it with T-0519 (app, in review); the twin with T-0520 (sim). **No fw task is open.** OP-10's guide pin is published once more as the last change before the order point (no task).

> **Status note (R-20261229-0122-synthesizer, 2026-12-29).** Merged: T-0480. **No headline changed.** `release/firmware/check-motors.py` starts a stopped Klipper once by itself, so after the 24 V plug was out the reader types the same command again; `SETUP.md` chapter 4 says the same and `lanes/docs/test_check_guides.py` holds script and guide equal. `install.sh` ends by naming the motor check until it is done. `fw-pi-install` runs steps 4.1 to 4.4 as printed and starts on an edit of `SETUP.md`. Whether a real board answers after one restart is `[assumed]` until the first build. No release published; the guide pin is further behind (OP-10). Ready: T-0494.

> **Status note (R-20261228-0458-synthesizer, 2026-12-28).** Merged: T-0405. **No headline changed; the firmware is unchanged.** ICD-03 section 6 (b) says the wall is calibrated with cards stored, up to a full pocket, and `test_icd.py` holds the sentence to both jobs; section 2 has its row for `_CC.grip`. ICD-03 stays marked ready after T-0483 and T-0489 edited sections 6 (b) and 4 (no command, limit or value changed). The margin is thin: the job starts to stop between a pile of 33.2 and 33.6 mm, and B-004's rule B deepens the pocket from 33 mm on. That a cup pressing near a pile's edge moves no card is `[assumed]` (T-0488, qa). Next: T-0480, and T-0494 (new: whether the track's home switch can be read on a level change).

> **Status note (R-20261227-0530-synthesizer, 2026-12-27).** Merged: T-0329, T-0343, T-0356. **No headline changed.** `versions.env` pins the guide release `guide-20261226` (`lanes/fw/guide_pin.py` names each page behind the pin; OP-10 reads `not met` then) and the board's `firmware.bin` as a file on the release `firmware-20261227` (`fw-board`'s dispatched `publish` job; a new `FIRMWARE_SHA256` needs a new `FIRMWARE_TAG`, dispatched on the branch before the merge). Install and service take one kernel lock, `~/card-catalog/.card-data.lock`, before the `.index.*` and `.guide.*` names (ICD-06 section 5); the install restarts a running service after it replaced the index. **The guide pin is already behind (T-0355, T-0363, T-0476 edited guides since): published and pinned once more as the last change before the order point, no task (OP-10 holds it).** ICD-03: T-0405 is the one thing before its freeze. Ready: T-0405, **T-0480 (new: `check-motors.py` says what `SETUP.md` chapter 4 says after the 24 V plug was out)**.

> **Status note (R-20261226-1734-synthesizer, 2026-12-26, evening).** Merged: T-0466. **No headline changed.** The power-cut model in `simulation/klipper/test_macros.py` knows where the lift's home switch has nothing over it, held to ICD-01 section 5: on the wall as T-0465 drew it every stop at a pocket column homes; in the tower crossing `HOME` ends in Klipper's `No trigger on stepper_z after full movement` and passes once the cart is slid into the well, on the model and on real Klipper. How far Klipper drives before giving up is measured there (ADR-0020 Amendment 1 item 3). ICD-03: only "Verification" and the change log changed; **T-0405 is the one thing before its freeze** (T-0465 no longer holds it). In review: T-0329 (#623). Ready: T-0343, T-0356, T-0405.

> **Status note (R-20261226-0603-synthesizer, 2026-12-26).** No fw task merged. **ICD-03 sections 1 and 4 changed in words (T-0464, ADR-0020 Amendment 1: where `HOME`'s first raise has nothing over the switch); no command or value. Its "ready" mark stands, and it is not frozen before T-0405 and T-0465 (C-2107).** New: T-0466 (P2), the power-cut model gets the places without a ceiling (its 2,000 random cuts missed the fault because the model has a ceiling everywhere) and reads Klipper's homing distance, on which about 22 s of pushing rests. T-0405 can cite ICD-01 section 6 for where a joined bin may sit (amended). T-0329 should cut its release after T-0303's merge (`page.html` changed). Proposed, no task: whether Klipper can write a later firmware file over the USB cable to a card left in the board. Ready: T-0466, T-0329, T-0343, T-0356, T-0405.

> **Status note (R-20261225-1850-synthesizer, 2026-12-25, evening).** Merged: T-0448. **No headline changed.** A new machine no longer homes at the end of an install: `card-catalog.service` does not start without `~/card-catalog/motors-checked`, which only `release/firmware/check-motors.py start` writes after a person has pressed the four switches and seen each axis move 5 mm the right way (`SETUP.md` steps 4.7 to 4.12; `CHECK_MOTOR AXIS=X|Y|Z` in `machine.cfg`; C-2028 to C-2033). **`CHECK_MOTOR` is the one move that runs with a cover open** (ICD-03 section 4). ICD-03's "ready" mark stands; T-0405 is the one thing before the freeze. From January a newer `index-*` release may appear each month; the install takes only its pin in `versions.env`. Ready: T-0405, T-0329, T-0343, T-0356.

> **Status note (R-20261224-0734-synthesizer, 2026-12-24).** Merged: T-0213, T-0348, T-0369. **No headline changed.** `fw-pi-install` runs the install on the pinned Raspberry Pi OS Lite image's files as well as Debian 13; a calibration file damaged by a power cut is moved aside before Klipper starts; the motors let go after 600 s by design (ADR-0027 Amendment 5) and a stalled track motor is counted in `track_slips` at `HOME`. ICD-03 keeps its ready mark through all of it and through T-0349, T-0353 and T-0367 (text, one status value, `HOME`'s 60 s; no command or error name). Ready: T-0343, T-0356 (amended: restart the service after the index is replaced) and **T-0405 (new: section 6 (b) says "pockets empty" where everyone calibrates with cards stored)**. Waiting: T-0329 (on T-0301). Calls C-1739 to C-1743, C-1765 to C-1767, C-1788 to C-1791.

> **Status note (R-20261223-1241-synthesizer, 2026-12-23).** Merged: T-0293, T-0299, T-0313, T-0340. **ICD-03 is marked ready to freeze**: `GOTO_POCKET` refuses the station's two positions, section 6 (b) describes the calibration job that runs and a test reads its figures from the text. The install pins guide release `guide-20261213`; Moonraker is shown serving `save_variables` in CI. Found: a variables file cut in the wrong place stops Klipper until a person moves it (T-0348); the motors let go after 600 s where ADR-0027 says they hold (T-0369, new). No headline changed. Ready: T-0213 (raised to P2: T-0343 and T-0348 wait on it), T-0356, T-0369; waiting: T-0329.

> **Status note (R-20261214-1504-synth, 2026-12-14).** Merged: T-0263. **`_GOTO` decides the travel rule and the overshoot with one threshold (`eps` 1e-6 mm, the twin's `ARRIVE_EPS_MM`); `_CC.cols` is gone and one config replays 2, 3 and 4 columns; a restart zeroes `wall_travel`.** ICD-03 sections 1 and 4 edited (Draft); no command, refusal or limit changed. No headline changed. Ready: T-0293, T-0299 (pin the guide release, the README's one-minute wait, `wall_travel` when a cover opens), T-0213.

> **Status note (R-20261213-1623-synth, 2026-12-13).** Merged: T-0256, passed, and T-0260, after review corrected two sentences. The install's archive check reads listings from files, a re-run keeps an index newer than the pin unless `CARD_CATALOG_INDEX=pinned`, and the swap survives a kill at any point; three edge defects left (T-0213). **ICD-03 section 6 (b) is now the calibration the twin runs and Klipper replays**; `calibration_sim.py` runs that job and its second model is retired; with every joint at ±0.45 the job stops on about half of three-column walls `[computed from assumed]`. Left: T-0293 (what review found, and a check holding the section to the code). No headline changed.

> **Status note (R-20261213-0914-synth, 2026-12-13).** Merged: T-0249, passed review. The home speed ceiling is 12 mm/s with mech's 0.37 mm relief (was 18), read from mech's file; homing stays at 10. The driver currents are held to ICD-02 section 2 by `driver_currents.py`. ICD-03 and `machine.cfg` say `MEASURE_WALL` takes 18 / 49 / 80 s (comment only; no behaviour changed). T-0260 is ready. Calls C-1264 to C-1267.

> **Status note (R-20261211-0624-synth, 2026-12-11).** Merged: T-0224, passed. **Every pocket, the station and every `CAL_TOUCH` point is reached with the last track move to +X** (`_CC.arrive_over` 1.0 mm; placing along the wall 0.24 mm, not 0.94; 2.7 s per 100 cards at three columns `[derived from assumed]`); ids 1 to 48 are held to the measured wall; `TRAY_RELEASE` checks the cover first. ICD-03 carries it and stays Draft. Next: T-0256, T-0249, T-0213 (now with the install test's start-up race), T-0263.

> **Status note (R-20261210-2348-synth, 2026-12-11).** Merged: T-0212, partly met. **The install places the recognition index on the Pi**: a pinned release (`index-20261204`, two SHA256s in `versions.env`) into `~/card-catalog/index/`, one earlier pair kept, an offline route through `incoming/`, exit codes 2 and 3; CI installs it from the release and a second run changes nothing. Guide pages are wired the same way and not pinned yet (nothing publishes them: demo, proposed). Review found the guide-archive check bypassable, a re-run replacing a newer index with the pin, and a swap that is not safe against interruption (T-0256). Not run on the Pi OS image (T-0213).

> **Status note (R-20261210-2205-synth, 2026-12-10).** Merged: T-0244 and T-0201. **The five position switches are read `^PIN`, as ICD-02 section 2 wires them** (normally closed: a pressed switch and a broken wire both read pressed, so a broken wire refuses `HOME`, `TOUCH` and `MEASURE_WALL` before anything moves); `check_pins.py` holds the polarity to ICD-02 (check 9), each pin name to its function (check 7) and refuses a board pin written directly (check 8). **Reach `rotation_distance` 32** (the 16-tooth pulley as drawn; was 40). Currents as one number each: track 0.8 A run and 0.4 A hold, reach 0.49 A, lift 0.306 A, checked against what Klipper programs (`driver_currents.py`). `HOME` is checked against the carried-card travel rule. Left: the home speed ceiling falls to about 12.6 mm/s with mech's relief (ICD-03 still says 18; the configured 10 holds) and the currents are not yet held to ICD-02 itself (T-0249). ICD-03 is not marked ready (T-0224). No headline changed. Calls C-947 to C-952 and C-961 to C-965.

> **Status note (R-20261209-2207-synth, 2026-12-09).** Merged: T-0169, partly met. **The track is driven by the rack** (`rotation_distance` 62.61, `position_max` 880; strikers at 438 / 654 / 870) and **`MEASURE_WALL` counts the columns** by a stepped search of the wall-end switch (0.5 mm steps in ±10 mm windows, 12 / 27 / 42 s at two, three and four columns), faulting `E_WALL_COUNT`; **the cover loop stops a new move with `E_COVER_OPEN`**, lets a running one finish and leaves the machine not homed. Track current 0.8 A. Review found: **before a count the firmware allows three columns, so a two-column wall can drive the cart into the end cap, and a dead wall-end switch stalls into it: T-0223, priority 1**; pocket arrival is still from either side (0.94 mm against ±0.75 on `[assumed]` backlash): T-0224 with the fourth column's id bound and `TRAY_RELEASE`'s refusal order. ICD-03 sections 1 to 5 updated. T-0201 is workable. Calls C-738 to C-746, C-790, C-791.

> **Status note (R-20261209-1415-synth, 2026-12-09).** Merged: T-0158, `release/firmware/install.sh` with pinned versions, run twice on arm64 Debian 13 in CI and homed through Moonraker (not yet on the Pi OS image: T-0213; the index and guide pages on the Pi: T-0212); and T-0129, the lift's homing over-travel, which closes at 10 mm/s with 0.201 mm to spare on `[assumed]` inputs (ICD-03's ceiling reads 19 mm/s, 18 is right: T-0210; bench step in T-0161). Earlier today: T-0128, `CAL_TOUCH` and `SET_LEVEL_OFFSET`; section 6 (b)'s centring cannot run as written (T-0210). No headline changed.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

First written by R-20261204-1528-worker-fw (T-0034). **Refreshed by R-20261205-1648-worker (T-0117), 2026-12-05**:
the five status notes the synthesizer left on this page (T-0072, T-0098, T-0109, the orders, the twin) are folded
into the text below and removed, and decision 4 (how the firmware is installed) is new. T-0137 (the touch finds the
surface with its switch live, and three-sample touches that work) is in review as PR #142. Where this page names
it, it says so.

> **Status note (R-20261209-0410-synth, 2026-12-09).** Merged: T-0099 and T-0122. **The travel rule is on `main`:** with the pump on, `_GOTO` and `PARK` draw the head back to the rear row before the track or lift moves and reach out after; the path equals the twin's `travel_path`; 0.627 s mean extra on Klipper's clock (812 travels); ICD-03 section 4 states it. "Being added" below is done. **The pin file** `mcu-skr-mini-e3-v3.cfg` is held to ICD-02 section 2 by `check_pins.py` in CI, with aliases `COVER`, `WALL_END` and `LIGHTS`. Review: the lift's `run_current: 0.31` is 0.306 A in Klipper, not 0.337 as the file's comment says; the checker does not tie a name to its function; both T-0201, with the reach's `rotation_distance` 32. The cover loop moved to T-0169; T-0128 is ready.

> **Status note (R-20261205-2131-synth, 2026-12-05).** Merged: T-0137 (the rework). The guarded two-step touch this page describes is now on `main`: find at 20 mm/s with the switch live, rise 2 mm, measure at 5 mm/s; `samples_tolerance` 0.15, one retry, mean; `lift_speed: 5` (set in review). Macro checks 22. Next for the track: the rack drive and `MEASURE_WALL` (T-0169, after T-0071); the reach's `rotation_distance` becomes 32 with the NEMA 11 (after T-0168).

> **Status note (R-20261205-1809-synth, 2026-12-05).** Merged: T-0117 (decision 4: Pi OS Lite, our own pinned install
> script, board firmware prebuilt by CI; Klipper v0.14.0, Moonraker v0.11.0 and the Pi image are pinned in
> `release/firmware/versions.env`, and CI rebuilds the board firmware to a pinned hash). The install script itself is
> T-0158. **T-0137 did not merge (pull request #142 closed, rework):** its work passed review on its own branch, but
> on today's `main` it breaks the simulated machine, and one rise is not capped at travel height. So two warnings
> this refresh dropped are still true on `main`: **`TOUCH EXPECT=` must not be used** (its fast approach ignores the
> switch), and **`TOUCH SAMPLES=3` is refused 21 to 58 % of the time** at the touch noise the pass marks allow. Where
> the text below describes T-0137's touch, it describes the rework's target, not `main`. From T-0052: the lift's
> current should come down to about 0.31 A `[assumed]` (T-0122).

## Summary

This lane delivers the firmware: the software on the control board that turns "go to pocket 14" into motor steps, switches the pump, valve and lights, and feels for the top of a stack. It is stock Klipper with eleven named commands written as macros, and they run in the real Klipper in CI on every change; every decision that depends on a measurement stays with the service on the Pi. No motor has turned yet. Since T-0117 the board's firmware is built in CI from pinned sources and checked byte for byte, so the builder copies one file to a microSD card and compiles nothing. Look first at decision 3: after any firmware fault the machine drops the card it is holding and has to find its position again.

## Headline decisions

### 1. Firmware choice and where it runs

Chosen: **Klipper, unmodified, with Moonraker as the door the service knocks on.** The thinking half runs on your
Raspberry Pi 4; a small fixed half runs on the control board and does the precise timing. No custom firmware code:
the machine is one configuration file (`machine.cfg`) plus a short pin file for the board.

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
      └─ home switches + the cup's touch switch
```

| What the machine needs | How Klipper provides it | Tag |
| --- | --- | --- |
| Three axes, no hot end or heated bed | Cartesian X, Y, Z; no extruder or heater section is required | [verified: https://www.klipper3d.org/Config_Reference.html, 2026-12-01]; run in CI on every change (`sim-klipper`) |
| Pump, valve, lights on and off | A named output pin each; all go off on any fault | [verified: same page, 2026-12-01] |
| "Lower until the cup touches, tell me the height" | Its probe command, with the cup's switch as the probe, bounded by the macros (T-0109) | [verified: https://www.klipper3d.org/G-Codes.html, 2026-12-01]; source read, finding T-0109 |
| Send a command, wait, learn if it worked | Moonraker's script call returns when the command has finished or failed | [verified: https://moonraker.readthedocs.io/en/latest/external_api/printer/, 2026-12-01] |
| Runs on the Pi you own | A Raspberry Pi 4 is a recommended host; Pi OS Lite 64-bit lists the 4B | [verified: https://www.klipper3d.org/FAQ.html, 2026-12-01; https://raspberrypi.com/software/operating-systems, 2026-12-05] |

The axis letters are fixed: **X = track, Y = reach, Z = lift.** Z has to be the lift because the probe only moves
Z, downward. Heights are measured from the lift's home at the top of the tower, so they are negative (ADR-0020).

Four things Klipper cannot do shaped the rest of the design. None forced a different firmware.

| Klipper's limit | What the design does about it |
| --- | --- |
| It cannot read the vacuum sensor | The sensor is wired to the Pi and the service reads it (ADR-0012). "Is a card on the cup?" is asked between commands |
| A command cannot act on what it has just measured | No single "pick" command. A move is eight short commands, nine with a photograph, and the service decides between them (ICD-03 section 1) |
| Its probe always heads for the bottom of the lift's travel | The touch macro shifts the lift's frame for the length of the probe, so it never goes more than 2.0 mm `[assumed]` under a level's empty floor (T-0109) |
| It cuts motor power on a fault and after 600 s idle | The lift must hold its place unpowered (B-002 steps 19–20), and nothing moves after a fault, an idle or a restart until `HOME` |

Why: free, widely documented, the board ships with a stock Klipper pin file, and everything needed is a documented
feature. Evidence: finding T-0015, finding T-0040, ADR-0005, ADR-0012. Judgment call? Yes: no other firmware was
compared, and "stock, no custom code" is a choice.

### 2. The set of motion commands the service uses

Chosen: **eleven named commands and nothing else.** The service never sends coordinates or raw motion codes; it names
a pocket by number and the firmware knows where that is. The contract is ICD-03, owned by this lane. All eleven
are Klipper macros in `simulation/klipper/config/machine.cfg` (T-0072, T-0109).

| Command | In plain words |
| --- | --- |
| `HOME` | Find all three axes, then wait in the well. Safe from any position, the cup down in a pocket included (ADR-0020) |
| `PARK` | Go and wait in the well |
| `GOTO_POCKET POCKET=n` | Put the cup above pocket *n*, head up. Changes level only in the well |
| `GOTO_STATION` | Hold the card over the camera |
| `TOUCH` (`SAMPLES=`, `EXPECT=`) | Lower until the cup's switch trips; the height is then readable. Bounded. With T-0137 it first finds the surface at 20 mm/s with the switch live, then measures at 5 mm/s `[assumed]` |
| `GRIP`, `RELEASE` | Pump on and cup to vacuum; cup to open air and pump off |
| `LIFT` | Raise the head to travel height |
| `LIGHTS ON=0/1` | Camera lights |
| `SET_POCKET_OFFSET` | Calibration: store how far a pocket really is from its drawn centre |
| `TRAY_RELEASE` | Upgrade, not in the MVP: press a tray's latch |

Two more are proposed for calibration, not yet written (`CAL_TOUCH`, `SET_LEVEL_OFFSET`; T-0128). Calibration
itself is decided: everything is found by touch, offsets per pocket live in the firmware, about 16 minutes for a
first calibration at three columns `[derived from assumed]` (ICD-03 section 6 (b); 25 before T-0516's figures).

One card moved from one pocket to another:

```
GOTO_POCKET from → TOUCH → GRIP → LIFT → [GOTO_STATION, photo] → GOTO_POCKET to → TOUCH → RELEASE → LIFT
```

Rules the firmware keeps whatever it is asked (ICD-03 section 4): no sideways move with the head down; a level change
only in the well; with a card held, no reach past 108.2 mm, where it would meet the bin's front wall
`[derived: cad/parts/retriever_envelope.py]`; nothing moves after a fault, an idle or a restart until `HOME`.
Being added: while a card is held the track moves only with the cup over the rear row (T-0122).

Starting numbers, all `[assumed]` until B-002: track and reach 200 mm/s and 1000 mm/s²; lift 50 mm/s and 300 mm/s²;
touch 5 mm/s. Motor currents are ICD-02 section 2's, one number each (T-0201): track 0.8 A run and 0.4 A hold,
reach 0.5 A, lift 0.31 A, which Klipper sets as 0.795 / 0.398, 0.490 and 0.306 A `[derived: Klipper v0.14.0
tmc2130.py, simulation/klipper/driver_currents.py]`. Steps per mm 51.11 (track, the rack's pinion), 100 (reach, the
16-tooth pulley), 400 (lift) `[derived: ADR-0027 section 1, ADR-0016 Amendment 3, ADR-0012]`.

Why: a short fixed vocabulary can be tested exhaustively, in the twin and in Klipper itself, and keeps a software bug
from driving the head through a wall. Judgment call? Yes: C-60 (the firmware holds the pocket positions).

### 3. How faults are detected and reported

Chosen: **two kinds of trouble, told apart by the firmware's state, never by guessing from text.**

| | A refused command | A shutdown |
| --- | --- | --- |
| Example | "Go to pocket 99"; a sideways move with the head down | The USB cable or 24 V plug pulled; a driver fault; the app's stop |
| What the firmware does | Nothing moves. The message contains one of seven names (`E_NOT_HOMED`, `E_HEAD_DOWN`, `E_NOT_AT_POCKET`, `E_UNKNOWN_POCKET`, `E_CARD_HELD`, `E_BAD_PARAMETER`, `E_REACH_LIMIT`) | Motors, pump, valve and lights all off at once |
| The card on the cup | Still held | **Dropped** |
| Does it still know where it is? | Yes | **No** |
| What happens next | The service corrects itself and carries on | Restart the firmware, `HOME`, look for the card, mark the pockets involved as unverified (`STATE_MACHINE.md` section 7) |

Between the two sit Klipper's own messages, with no `E_` name: a touch that never trips ("No trigger"), a switch
already pressed, three-sample touches that disagree, a home switch not found. ICD-03 section 3 (b) lists each and
what follows; CI fails if Klipper's source stops containing any of them (`facts.sh`). After any of these, `HOME`
comes first.

What only the service can detect: a card missing from the cup or two on it (vacuum and touch heights), a jam (the
touch trips in the pocket's mouth), an open tray, a command that never returns (its own 30 s timer `[assumed]`).
A skipped motor step is detected by nobody until the next touch height or home is wrong.

Stopping: the app's stop uses Moonraker's emergency-stop call, which acts at once
[verified: https://moonraker.readthedocs.io/en/latest/external_api/printer/, 2026-12-01]. No stop button in the MVP;
pulling the 24 V plug is the hardware stop (C-46). Either way the held card falls where it is.

Why: a shutdown always loses position, so pretending to resume would be worse than starting from `HOME`.
Judgment call? Partly: dropping the card follows from pump and valve defaulting to off after a fault.

### 4. How the firmware gets onto the machine (T-0117)

Chosen: **the builder copies two ready-made things and runs one script; nobody compiles.**

| Piece | What the builder does | Where it comes from | Pinned at |
| --- | --- | --- | --- |
| Pi operating system | Writes Raspberry Pi OS Lite (64-bit) to a microSD card with Raspberry Pi Imager | raspberrypi.com | the 2026-12-05 image, Debian 13, its SHA256 `[verified: https://raspberrypi.com/software/operating-systems, 2026-12-05]` |
| Board firmware | Copies `firmware.bin` to a microSD card, puts it in the board, powers it once | this project's release, built by CI (`fw-board`) | Klipper v0.14.0 `[verified: https://www.klipper3d.org/Releases.html, 2026-12-05]`, SHA256 checked on every build |
| Klipper, Moonraker, the machine config on the Pi | Runs one install script | the script fetches the pinned commits; updates switched off | Klipper v0.14.0, Moonraker v0.11.0 `[verified: https://moonraker.readthedocs.io/en/latest/changelog/, 2026-12-05]` |

Every version is in `release/firmware/versions.env`, so changing one is one reviewed line. CI rebuilds the board
firmware on every change and fails unless it is byte-identical to the pinned SHA256; two CI runs agreed. The same job loads the real
board's pin file against the real board's processor description, which no check did before: every pin name exists,
and a wrong one is rejected [measured: this session, `release/firmware/build.sh`]. The Pi install script is
`release/firmware/install.sh` (T-0158): CI (`fw-pi-install`) runs it twice with systemd, on arm64 Debian 13 and on the
files of the pinned Pi OS image (T-0213), the
second run changes nothing, and `HOME` plus `smoke.gcode` go through Moonraker to a simulated board built from the
real board's command set. A calibration file cut short by a power loss is moved aside before Klipper starts (T-0348). Moonraker listens on the Pi's own address only; the service installs after it, by its own
script. OP-10's "runs on a clean Pi OS image" is met in a
container of that image's files; the Pi's own kernel and first start are not run.

Why: a prebuilt file is the only way to keep the "no compiling" promise to a first-time builder (C-113). Plain Pi OS
plus our script keeps every version ours to pin. Alternatives: MainsailOS (Klipper and Moonraker come preinstalled,
but at the image's versions, with a printer web interface we do not use); KIAUH (an interactive installer menu,
unpinned by default). Judgment call? Yes; see the table below.

## Free to change without re-approval

- Speeds, accelerations, motor currents, touch speeds, samples per touch, pauses after grip and release.
- Which board pin does which job; pin names; how the configuration is split into files.
- The internals of each command, and the homing order and means, so long as `HOME` stays safe from any position.
- Adding commands (calibration, a bench test script), or renaming commands or errors before ICD-03 freezes at G2,
  with the twin and the service changed in the same step.
- Idle time before the machine parks and releases its motors; where it parks.
- Where the pocket-position table is stored (firmware or service).
- The pinned Klipper, Moonraker and Pi OS versions, raised together in `versions.env` with CI green.

## Would need re-approval

- A firmware other than Klipper, or custom firmware code (a patched Klipper or an add-on module) a builder must install.
- Firmware that needs a computer other than the Raspberry Pi 4, or a second control board.
- Decisions moving from the service into the firmware: the firmware judging a pick or retrying by itself.
- The service being allowed to send raw moves or coordinates during normal running.
- A fault that leaves the pump or motors powered, or recovery that resumes after a shutdown without re-finding position.
- A fourth motor-driven axis.
- A setup step that asks the builder to compile firmware or to choose versions themselves.

## Supporting ADRs and findings

- `docs/interfaces/ICD-03-motion.md`: the contract. Owned by this lane.
- `lanes/fw/findings/T-0015.md` (what Klipper can do), `T-0034` (first report), `T-0098` (calibration), `T-0109`
  (bounded touch, held-card limit), `T-0117` (install route); `T-0137` in review.
- `docs/decisions/ADR-0020-lift-homes-upward-on-a-ceiling-switch.md`: safe homing from any position.
- `simulation/klipper/README.md`: what the real Klipper in CI does and does not prove. `release/firmware/README.md`: the install route.
- `docs/decisions/ADR-0005-controller-and-power.md`, `docs/interfaces/ICD-02-electrical.md`: board and pin table.
- `docs/decisions/ADR-0003-axes.md`, `ADR-0012-f1-reconciliation.md`, `ADR-0016-bin-module-mechanics.md`.
- `lanes/qa/thresholds.md`: TH-H2 (touch repeatability), TH-H4 (lift zero), TH-P11, TH-P12.

## What is proven, and how

| Claim | How it was shown |
| --- | --- |
| The real Klipper (v0.14.0) accepts the config and all eleven commands, and refuses exactly the 17 bad commands of `refuse.gcode` | CI `sim-klipper` on every change. Batch mode: no switches, no motors |
| The macros keep the head out of the walls whatever the service sends | `test_macros.py`, a model of the machine: 36,000 random commands, 2,000 power cuts, a dead switch, the held-card limit against the CAD. Our model, not physics |
| The real board's pins exist on its processor, and the config runs against the real board's command set | `fw-board` (T-0117), batch mode against the board's data dictionary |
| The board firmware is reproducible from the pinned source | Two CI runs (Python 3.11 and 3.12, same compiler and zlib), same SHA256; CI rebuilds and compares every time |
| The twin's move times match Klipper's own planner | `check_klipper_clock.py`: 31 moves, 0 problems |
| The commands are enough to file, fetch and recover | The service's 93 tests against the twin, which has all eleven commands (`service`, `sim twin` in CI) |

Not proven by any of this: anything through Moonraker (no CI run yet); that the lift stops on a switch without losing
steps; that touches repeat to 0.030 mm; real move times; the install script (not written). The first can be shown
in CI; the rest needs the bench.

## Judgment calls

| Call | Chose | Alternative | Cost to switch |
| --- | --- | --- | --- |
| Firmware | Klipper; no other firmware was compared | Marlin or grblHAL on the same board | Rewrite the configuration and the service's motion adapter; the commands and twin stay |
| Custom code | Stock Klipper only | A Klipper add-on that reads the vacuum sensor | An add-on to install and keep working across updates |
| Where pocket positions live (C-60) | In the firmware | The service sends coordinates | One macro's parameters and the service's adapter |
| Stopping (C-46) | App stop through the emergency-stop call; no button | A wired stop button | One bought part |
| On a fault | Everything off, card dropped, start again from `HOME` | Keep the pump running to hold the card | The pump's fault default |
| Idle | Park and release the motors after 600 s, never while a card is held | Motors always on | One line |
| Install route (T-0117) | Pi OS Lite + our install script with pinned commits; board firmware prebuilt by CI | MainsailOS image; KIAUH | Rewrite one script and setup chapter 3; the board file is unchanged |

## Waiting on the physical world

- Everything is bought once, at the order point (ADR-0023): the control board, then the motors and lift parts for
  B-002 stage 2. Until then nothing is flashed or run on hardware.
- B-002 stage 2 is where the firmware first matters: touch repeatability (TH-H2), whether the lift stops on the switch
  from 20 mm/s without slipping (step 11), the lift holding unpowered (steps 19–20), the home spread (TH-H4).
- The first flash of `firmware.bin` on a real board: the file is checked against the board's command set, not on a
  board. Values in use until then, all `[assumed]`: speeds, touch speeds, motor currents (above), release pause
  300 ms, idle time 600 s, command timeout 30 s.

## Missing decisions (each is a task, not a question)

- The Pi install script, tested in CI on the pinned Pi OS (proposed by T-0117).
- Commands driven through Moonraker in CI (proposed by findings T-0040 and T-0034).
- The travel rule in the firmware (T-0122), the calibration commands (T-0128), the lift's 0.38 mm under the ceiling
  after `HOME` (T-0129).
