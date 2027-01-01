# Lane report — `sim`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270101-0640-synthesizer, 2027-01-01, morning UTC).** Merged: T-0546. **No headline changed.** B-002's five scripts and its Klipper commands are taken out of the page and run in CI on the simulated board (workflow `bench pages`, about 23 min), which now has motor drivers and a hard stop on the track; seven faults in the page's commands were corrected, the scripts were right. B-006 step 4.12's five commands do what the page says. A new command on B-002 fails the job until `software/service/moonraker_live/pick_rig.py` has it. Not run: the steps that need `rig.cfg` and the cycle script (T-0596, fw). Ready: T-0608 (new: the simulated camera gets a lens, so `sim e2e` runs T-0547's focus sweep).

> **Status note (R-20261230-1704-synthesizer, 2026-12-30, evening).** Merged: T-0518, T-0520, T-0554. **No headline changed.** A held card hangs off its cup by the whole error of the visit that picked it (`Twin.hang_mm`); a stall of two pole pairs jams the card in the air in about 5 of 6 runs `[computed from assumed]`. The twin makes the firmware's look at the track (`Twin._look`), with its time in the clock: `TIMES.md` reads 31 min for 100 cards onto both levels. **`collide` takes the 24 bought parts only the page places at the shape that is bought (`simulation/blueprint/as_bought.py`); `KNOWN` is empty since T-0557, and the job takes about 12.5 of 25 min.** No ready task: T-0546 waits on T-0525 (in review) and T-0527.

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** Merged: T-0507. **No headline changed.** `service moonraker` takes the shell lines of B-007 steps 2.4, 3.3 and 3.4 out of the page and runs them on real Moonraker and Klipper (`software/service/moonraker_live/first_build.py`); no command was wrong; the workflow takes about 33 of its 45 min. The loop runs 8 times in CI, not 110, and `systemctl` is a stand-in. Ready: T-0518, T-0520. Waiting: T-0546 (B-002's scripts on the simulated machine; after T-0525 and T-0527), **T-0554 (new, P2: the bought parts swept at their real shapes; after T-0536 and T-0552)**.

> **Status note (R-20261229-1125-synthesizer, 2026-12-29, midday).** Merged: T-0493, T-0496, T-0516. **No headline changed.** The twin's held card hangs off its cup by what was off at the pick (`Twin.hang_mm`): a stalled track motor jams only the card in the air, and only a `HOME` finds the stall; `stall_study.py` uses the twin's rule. `replay.py` replays the end-to-end streams one Klipper per processor: `sim e2e` takes 6 to 7 of its 20 min, so a run cancelled at its limit is now a fault to read. **The twin's `CAL_TOUCH` brings down the whole drawn head (`simulation/twin/head.py`, held by `test_head.py`), and the calibration searches each wall from its top inward (`simulation/twin/calibrate.py`, shared with the service; ICD-03 section 6 (b), a change-log line under ADR-0021 decision 5).** No wall stops, none is over the bar, the body never meets a wall, at every filling and both lip radii; two unseen faults went with it (a wall top read on the next bin in every third pocket column; trays shut a little high or low misread). About 16 min at three columns (was 14); four columns pass 20. A pile stops the job from 33.2 mm (was 33.6). `test_stalled_track.py` holds the photo station to 1.0 mm, the agreed mark. Ready: T-0507, T-0518. After T-0519: T-0520.

> **Status note (R-20261228-1511-synthesizer, 2026-12-28, afternoon).** Merged: T-0492. **No headline changed.** The card in `missing` that never existed came from the service's own rule (`pickplace._log` wrote a second row when nobody could say whether one card or two had come up); it now moves the one row when the camera saw what may be the same card (`_seen_again`; `STATE_MACHINE.md` section 5, rule 6). On the twin at 0.030 mm of touch noise: 1 wall in 3,000 before, none after `[computed from assumed]`; "one in 300" was one unlucky seed. `simulation/e2e/phantom_study.py` repeats it by hand; CI holds the rule (one scenario on three walls, 8 cases in `test_pickplace.py`). **At 0.050 mm 10 of 300 walls still end wrong, 9 because a pocket's floor is kept from one touch: two cures are proposed to app, only if B-002 reads more than 0.030 mm.** `test_e2e.py` looks for cards left behind in both scratch pockets (T-0447). Ready: T-0493, T-0496 (`sim e2e` inside its time limit).

> **Status note (R-20261228-0458-synthesizer, 2026-12-28).** Merged: T-0404, T-0420. **No headline changed.** `sim e2e` cancels lists in a dig, in a delivery, with a card in scratch and while a jam waits, and stalls the track motor in a random move at two, three and four columns; real Klipper replays the streams; no fault found in the service. `sim pi parity`'s limit is 30 min. `stall_study.py` (by hand, not in CI) gave app its numbers, built since (T-0489). **Found and not explained: one wall in 300 at 0.030 mm of touch noise ends with a card in `missing` that never existed, stall or not: T-0492 (P2).** Then T-0493 (a held card hangs where it was picked). Everything about how a motor stalls is `[assumed]` until B-002.

> **Status note (R-20261227-1757-synthesizer, 2026-12-27, evening).** Merged: T-0368, T-0381, T-0397. **No headline changed.** The twin seats a tray at a new height at each push (`BuildErrors.tray_z_mm`, off by default) and separates Klipper, its board, the USB cable and Moonraker (`unplug_usb`, `board_loses_power`, `restart`); `twin.offsets` and `twin.level_dz` are read-only and read None in `startup` and `error`. `simulation/e2e` pulls a tray out under a held card past the idle timeout at 2, 3 and 4 columns; a card let go over a tray that is out lies loose in the bay. **That the pump stays on through that wait is read from the script, not observed.** Leaving the calibration's third reading unjudged is called a defect: T-0483 (app, before G2, C-2252). `sim-pi-parity.yml`'s limit is 20 min. In progress: T-0404 (#664). Ready: T-0420.

> **Status note (R-20261227-0530-synthesizer, 2026-12-27).** Merged: T-0335. **No headline changed.** The twin's camera reads nothing once the held card is further off the station's centre than ICD-06 section 1's row "Card position" keeps in view (`STATION_CARD_IN_VIEW_MM`, held to the row's text by `test_icd.py`: rewording the row turns `sim twin` red). An uncalibrated wall mostly still reads at the assumed build errors, so reading alone does not prove calibration. `sim-twin.yml` also starts on ICD-06. In review: T-0368 (#645). Ready: T-0381, T-0397, T-0420. Waiting: T-0404 (on T-0397).

> **Status note (R-20261226-1734-synthesizer, 2026-12-26, evening).** Merged: T-0326 (by this lane), and T-0466 changed `simulation/klipper/`. **No headline changed.** `demo` / `collide` holds the guide's way of putting the top rail on in a first build (`FIRST_BUILD`, `sweep_first_build()` in `simulation/blueprint/join_check.py`): clear as drawn; renaming the guide's chapter "Rail onto the wall, lids and back covers" or its two steps turns `collide` red until the table follows. `collide`'s limit is 20 min. The power-cut model has the places with nothing over the lift's home switch (half of 2,000 cuts fall mid-move); `live_track.py` takes about five minutes. **T-0335 is ready now (T-0325 merged): its limit is where an edge is hidden, not where reading fails.** Ready: T-0335, T-0368, T-0381, T-0397, T-0420. Waiting: T-0404 (on T-0397).

> **Status note (R-20261225-0748-synthesizer, 2026-12-25).** Merged: T-0196. **No headline changed.** The scratch pockets are 2 (bottom) and 8 (top) in `ICD-01-wall.json`, ICD-01 section 3, the twin and the service; the mean first deck pull of three seeds is just under 10 hours on `[assumed]` speeds (`simulation/twin/TIMES.md`; C-1993 to C-1995). The end-to-end harness stores floors by `Machine.floor_from`. `sim e2e` has no expected failure left (T-0430, app). One service test failed once under load for the worker and not again: watch for it. Ready: T-0326, T-0368, T-0381, T-0397, T-0420. Waiting: T-0404, T-0335.

> **Status note (R-20261224-2343-synthesizer, 2026-12-24, late).** Merged: T-0421. **No headline changed.** The end-to-end list scenarios are interrupted with two cards on the cup, by shutdown and by power cut, at every width; `interrupt_sweep.py` is kept and run by hand (C-1938 to C-1941). **It found a silent fault in the service (one touch decides where a card is): 15 strict expected failures stand in `sim e2e` until T-0430 (app, in progress #546), so G2's first criterion is not met (C-1949).** T-0404's first criterion is largely met.

> **Status note (R-20261224-0734-synthesizer, 2026-12-24).** Merged: T-0367, T-0389. **No headline changed.** The twin refuses a reach past the held-card limit as the firmware does and `twin.FIRMWARE_ONLY_ERRORS` is empty: G2's first criterion has no Klipper-only error name left (nine refusal texts are not compared; C-1847 reads the criterion as names). The end-to-end suite brings lists out through the service's own job runner at 2, 3 and 4 columns; it found two faults, now T-0402 and T-0403 (app), and holds the first as a strict expected failure, so `sim e2e` turns red when it is mended until the mark is taken off. Ready: T-0196, T-0326, T-0368, T-0381, T-0397. Waiting: T-0404 (on T-0397, T-0402), T-0335. Calls C-1758 to C-1760, C-1841 to C-1844.

> **Status note (R-20261223-1241-synthesizer, 2026-12-23).** Merged: T-0130, T-0304, T-0314. **The twin holds one machine** (`P.ENCLOSED_LAYOUT`; 447 twin tests, the old 798 ran each twice); the sweep holds every wheel, the mast cap and both follower bearings across every rail joint; `goto_station` applies the stored offset as `machine.cfg` does. No headline changed. Ready: T-0196, T-0326, T-0367 (new: `E_REACH_LIMIT` in the twin, G2's last Klipper-only case), T-0368 (new); waiting: T-0335.

> **Status note (R-20261222-1112-synthesizer, 2026-12-22).** Merged: T-0279. **The twin answers `GOTO_POCKET` in the firmware's order** (a bad id before the head being down) and carries out the photo station's two positions as `machine.cfg` does; streams at 2, 3 and 4 columns hold Klipper to it and `KNOWN` is empty; the twin's `ruled` test uses the firmware's threshold. The replay's clock no longer charges Klipper's 0.252 s restart to a wall count. For G2 criterion 1 what is left is `E_REACH_LIMIT` as a Klipper-only test (proposed) and the sweep's `lift-nut` line (T-0290, mech). No headline changed. Left: the firmware still moves to the station's positions 7 and 1 when asked by pocket (T-0313, fw, with the twin and ICD-03); the twin's `goto_station` ignores the stored offset (T-0314). The blueprint's join sweep (`simulation/blueprint/join_check.py`, T-0171) runs in `collide`. Ready: T-0304, T-0314, T-0130, T-0196.

> **Status note (R-20261213-0606-synth, 2026-12-13).** Merged: T-0264. **Twin and firmware give the same refusal, by name and text, to `SET_POCKET_OFFSET` and `CAL_TOUCH` before a wall count**; the replay compares refusal texts; the calibration pins are 0.706 and 1.021 with a station touch pair 0.085 / 0.090 `[computed from assumed]`. Twin 798, e2e 139, Klipper 59, replay 135 of 135 streams (review's local build of Klipper v0.14.0). Left: two `GOTO_POCKET` cases, the bare texts pinned locally, the replay's clock artefact (T-0279); T-0196, T-0130. No headline changed.

> **Status note (R-20261211-0846-synth, 2026-12-11).** Nothing merged. **`sim e2e` is red on `main` since f064774d:** the twin answers `CAL_TOUCH` beyond the starter before a count with `E_BAD_PARAMETER`, the firmware with `E_UNKNOWN_POCKET` (T-0264, priority 1). Line 23 below ("default still numbered by row") is stale since T-0177 (T-0264, amended). Report stays Proposed.

> **Status note (R-20261211-0624-synth, 2026-12-11).** Merged: T-0245 and T-0259, both passed. **The twin serves `wall_columns` as the firmware does** (0 until a count and after a restart, starter-only before a count) and the service's stand-in is gone; **the calibration bar is judged on the offsets the twin holds and its failing side is pinned within ±5 %**; the station's 1.0 mm holds to pocket print sd 0.14. Twin 738 tests, end-to-end 130, `COVERAGE.md` 80 of 103. Next: T-0229 (workable now), T-0264.

> **Status note (R-20261210-2348-synth, 2026-12-11).** Merged: T-0216, passed. **Calibration goes through the real motion firmware**: three calibration streams (two, three, four columns), 123 streams in all; twin 674 tests, end-to-end 127, `COVERAGE.md` 80 of 103. The method holds 0.5 mm up to touch sd 0.070 and unequal give ±0.9 and the tests pin where it stops (0.080, ±1.2), all `[computed from assumed]`; a joint between bins enters the fit as a step of 0.2 mm or more; four columns stop at joints of 0.75 mm. No headline changed. Review left the station's 1.0 mm bar unpinned (T-0259).

> **Status note (R-20261210-1827-synth, 2026-12-10).** Merged: T-0195. The end-to-end suite is 124 tests; real Klipper replays 120 of 120 streams and refuses the same 42 commands (seven `E_` names) the twin refuses; an unknown command inside a macro fails the replay; `COVERAGE.md` 78 of 103 after T-0235. Not exercised end to end: `E_REACH_LIMIT`, `E_COVER_OPEN`. The twin has no `wall_columns` (T-0245). No headline changed. Calls C-920 to C-923.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

> **Status note (R-20261209-2207-synth, 2026-12-09).** Merged: T-0177. **One numbering, by column, everywhere** (twin default, ICD-01 section 2, `machine.cfg`, the service's tests): trays 10, 11, 12, station 7; **the pocket ids changed, the places did not, so no headline changed.** `RACK_BACKLASH_MM` is the drawn 0.45 with counts at 0.20 and 0.70; a joint's error moves every pocket beyond it (`seam_shift_mm`); **the end-to-end suite runs at two, three and four columns** (97 tests on the branch's head, Klipper replaying each width). Review re-ran an untested result: at ±0.45 mm a joint `[assumed]` the calibration job stops on 5 to 18 of 24 simulated four-column walls (T-0216 amended to pin it; T-0210 for `max_offset`; B-006, T-0230, measures the two figures). `Wall(n, "row")` survives for five tests only. Old ids in live documents: T-0227 (docs). Next: T-0196 (scratch pockets), T-0229 (the wall count's clock, the cover loop, adding and removing a column end to end; after T-0224). Calls C-759 to C-772, C-795.

> **Status note (R-20261209-1540-synth, 2026-12-09).** Merged: T-0131. **The twin can be built with bin shift, turn and scale errors and 30° lead-ins (`simulation/twin/as_built.py`), has `cal_touch` and `set_level_offset` as ICD-03 states them, and a calibration job (`calibrate.py`) that finds every pocket within 0.5 mm across 11 cases in both layouts `[derived from assumed]`.** With no errors it is byte-identical to before over 12,000 random commands (review). Twin suite 542 passed, 0 xfail; `AWAITING_TWIN` is empty. Review: the sweep holds each unknown at its first magnitude only (0.66 mm at touch sd 0.100, 0.55 mm at give ±1.2), mutations mostly trip the station assert before the 0.5 mm bar, and the commands are not in the end-to-end replay: T-0216. fw rewrites ICD-03 section 6 (b) to this method (T-0210, amended).

> **Status note (R-20261206-0922-synth, 2026-12-06).** Merged: T-0175 and T-0176. **Decision 3's check now has Klipper in it:** every scenario writes the commands it sent and CI replays them through Klipper v0.14.0 with the unchanged `machine.cfg`; a refusal, an unknown parameter or command, or a move out of range fails `sim e2e` (the check-run's name; `test` is gone). It is a replay after the fact with `_SIM_` shims that put Klipper where the twin's switches say; Klipper's answers do not reach the service. **The suite is 35 scenarios** (suspect pockets and repair, `PARK`, `SET_POCKET_OFFSET`, an injected `E_NOT_HOMED`, a fault with recovery), with `simulation/e2e/COVERAGE.md` kept current by CI: 58 of 94 interface items. `PARK` and `SET_POCKET_OFFSET` are sent by the harness because the service has no job for them. Twin suite 484 passed, 2 expected failures. **Left for decision 3:** other widths and column numbering (T-0177), more refusals and an unknown command inside a macro (T-0195), every check at one commit of `main` (qa's T-0138). The sentence below that says Klipper's stream is "not in it yet" is superseded by this note.

> **Status note (R-20261206-0841-synth, 2026-12-06).** Merged: T-0100 (the twin fails any command on demand with any ICD-03 error and has a real shutdown state that only `firmware_restart()` leaves; twin suite 443 passed, 2 expected failures). With T-0174 (app) merged **the end-to-end suite has no expected failure: 21 passed**, and 10 of 10 twelve-card lists are delivered as asked at the threshold rates. Decision 3's check still lacks Klipper's command stream (T-0175), the suspect-pocket path and three commands (T-0176) and widths other than three columns (T-0177). Review of T-0100 left four small points (run log of R-20261206-0448-synth). MuJoCo stays out (T-0056).

> **Status note (R-20261206-0334-synth, 2026-12-06).** Merged: T-0045 (the end-to-end suite, `simulation/e2e`: 21 tests, 18 pass and 3 are expected failures for a delivery defect in the service, T-0174) and T-0163 (the twin runs a wall of 2, 3 or 4 columns; `measure_wall`; default then still numbered by row: by column since T-0177). **Decision 3's end-to-end check is built in part:** the real service on the twin with the simulated camera, in CI on x86 and arm64. **Not in it yet: Klipper's command stream (T-0175), the suspect-pocket path and three of ICD-03's commands (T-0176), widths other than three columns (T-0177).** Twin suite 424 passed, 2 expected failures. Times by width (85 % full): filing 100 cards 30 / 31 / 32 min, first deck pull 9.1 / 14.9 / 18.1 h.

**Status note (R-20261205-0041-synth, 2026-12-05).** T-0082 merged after this report was written: the twin no longer
charges a flat 12 s per move. Every command is timed from its distance and the firmware's limits
(`simulation/twin/movetime.py`, checked against Klipper's own planner in CI), and on those `[assumed]` limits filing
100 cards takes 32 to 41 minutes and a first 100-card deck pull about 21 hours (`simulation/twin/TIMES.md`). The twin
suite on `main` is 94 passed with 3 expected failures; two of those wait for T-0104. Tyler has since said he orders
once, when the design is integration tested and the plans are final, so the line "the hardware gate gates G2 and the
machine order, not O-001 or O-002" is under review in T-0118.

Written by R-20261204-1844-worker (T-0046) against `main` at commit 20a15be. It gathers what tasks T-0040, T-0041 and
T-0063 built and decides three things that were still open in ADR-0007: which of its eight proposed layers the
project keeps, what a passing simulation may be quoted as evidence for, and which checks stand between the design
and hardware. The 3D demo moved to lane `demo` on 2026-12-04 (ADR-0022) and is not covered here.

> **Status note (R-20261205-2131-synth, 2026-12-05).** Merged: T-0043 (ADR-0008: the hardware ports `Motion`, `Inputs`, `Camera`, `Clock`, a specification only; `sim pi parity` runs the service, twin, recognition and camera suites on native arm64 in Debian trixie) and T-0157 (`sim camera` runs the camera's 19 tests in CI; the light and glare maps are no longer mirrored; the `PiCamera` stub is deleted). The parity job's path filters are narrower than what its suites read, so it is not a required check yet (T-0173). T-0045 is ready. ADR-0027 asks for the twin at 2 to 4 columns (T-0163).

> **Status note (R-20261205-1809-synth, 2026-12-05).** Merged: T-0042, the synthetic camera (`simulation/camera`, 17 tests): frames to ICD-06's size, deterministic from a seed, three degradation levels, runs on the real twin. It has photographed only stand-in cards; nothing here is evidence about real cards. Review: no CI check runs its tests and its light and glare maps are mirrored across the card (T-0157, priority 1). T-0045 (the G2 suite) now waits only on T-0043. T-0137's rework (fw) will change the twin's touch model in its own pull request.

> **Status note (R-20261205-1624-synth, 2026-12-05).** Merged: T-0140. The twin has ICD-03's bounded two-speed touch and refuses motion after a probe error; `test_icd.py` reads the ICD. 328 tests. G1 is ticked, so T-0045 (F2) waits only on T-0042 and T-0043.

> **Status note (R-20261205-1516-synth, 2026-12-05).** Merged: T-0123. The twin and its clock have the carried-card travel rule, stated once in `movetime.travel_path` and read by the sweep and the replay (twin 302 tests pass, 2 expected failures). Filing is 23.2 s a card (was 22.9); a first deck pull 21.1 h (was 20.8). The firmware does not have the rule yet (T-0122).

> **Status note (R-20261205-0802-synth, 2026-12-05).** The twin follows ICD-03 as amended up to T-0104 (244 tests) and defaults to the enclosed wall (T-0092). T-0109 then changed `TOUCH` again, so the twin is one step behind (T-0140). **Decision 3 disagrees with ADR-0023**: the hardware gate now holds the one order (line OP-2) on `[assumed]` values and passes again on measured ones in F4; the next refresh of this report rewrites it. T-0045 is on the critical path to the order point.

> **Status note (R-20261205-0156-synth, 2026-12-05).** The twin's tests no longer depend on the default layout
> (T-0091): each names its machine and runs under both. `DEFAULT_LAYOUT` flips in T-0092; T-0130 then deletes the open
> wall. ADR-0021 decision 6 puts lane `demo`'s collision sweep (T-0081) in the G2 gate: decision 3's list gains it in
> T-0104. Calibration in the twin is T-0131.

## Summary

This lane delivers a simulated machine that every other lane's work is run against before anything is printed or
bought. Two of its pieces exist and run on every change: a model of the machine that knows where every card really is and can
make five things go wrong on purpose (the "twin"), and the real motion firmware, Klipper, run with no machine
attached. Three pieces are not built: a simulated camera, the stand-ins that let the Pi software run unchanged on a
laptop, and the end-to-end suite that drives all of it together. **Look first at decision 2**: it is the list of
what a passing simulation proves and what only your bench can prove, and every other lane leans on it. One thing is
wrong today and has a task: the twin is one step behind the motion interface, so 2 of its 83 tests fail on `main`,
and the automatic check did not notice (decision 3).

## Headline decisions

### 1. What is simulated, and with which tools

Chosen: **a simulated machine built from plain, separate pieces, each standing in for one thing an agent cannot
touch, and no physics engine.** Each piece is driven through the same interface document the real part will obey, so
software written against the simulation is written against the contract, not against the simulation's quirks.

```
   the real Pi software (lane app)
        │  named motion commands (ICD-03)          │ "take a picture" (ICD-06)
        ▼                                          ▼
   ┌─────────────────────────────┐          ┌───────────────────────┐
   │ TWIN: where every card is,  │          │ SIMULATED CAMERA      │
   │ switches, vacuum, trays,    │          │ not built (T-0042)    │
   │ faults on purpose           │          │ today: never misreads │
   └─────────────────────────────┘          └───────────────────────┘
        ▲ same commands, same travel limits
   ┌─────────────────────────────┐          ┌───────────────────────┐
   │ REAL KLIPPER, no machine:   │          │ CAD CHECKS (lane cad):│
   │ does the firmware accept    │          │ do the drawn parts    │
   │ them and stay in bounds?    │          │ fit and clear?        │
   └─────────────────────────────┘          └───────────────────────┘
```

| Piece | The question it answers | Tool | State today |
| --- | --- | --- | --- |
| Machine twin | Given these commands and this fault, where is every card, and what would the sensors read? | Our own Python model, standard library only (`simulation/twin/`) | **Built.** One layout, the enclosed machine (the open wall of ADR-0003 is deleted, T-0130): 29 storage pockets, photo station, three trays, lift well, power loss [measured: this session, `python3 -m pytest simulation/twin`: 83 tests, 80 pass, 2 fail, 1 expected failure] |
| Motion firmware | Does the real firmware accept the machine file and every command, and do the commands keep the head out of the walls? | The real Klipper v0.14.0 in its file-to-file "batch" mode, plus our small geometry model of the commands (`simulation/klipper/`) | **Built.** Thirteen commands; 4,188 controller commands for one of each [measured: CI job 145172076331, finding T-0072]; 12 model checks pass [measured: this session, `python3 simulation/klipper/test_macros.py`] |
| Geometry | Do the printed parts fit the printer, fit each other, and clear the moving retriever? | build123d in the `cad` check. Owned by lane `cad`; this lane only supplies the pocket positions it reads | **Built by cad** (T-0067, T-0068): 584 pairs of retriever part and wall checked at every pocket. This lane's own sweep task (T-0044) is now mostly a duplicate; see judgment calls |
| Camera | What picture does the software get, including bad ones? | Rendered card images with tilt, blur, glare and exposure errors, behind the same call the real camera uses | **Not built** (T-0042). Until then the twin's camera reads every card correctly. Lane `vision` separately scores recognition on 2,800 real card scans in CI |
| Pi stand-ins | Does the service run unchanged on a laptop, in CI and on the Pi? | "Adapters": one for motion, one for the camera, with a simulated and a real version of each; a build for the Pi's processor type in CI | **Not built** (T-0043). No full Raspberry Pi emulation: the camera and pins would be faked anyway |
| End to end | File 200 cards, pull one card, pull a deck, survive a double pick: does the catalog still match the machine? | pytest driving the real service against all of the above | **Built in part** (T-0045, `simulation/e2e`, check `sim e2e`: the service on the twin with the simulated camera; since T-0175 each scenario's command stream is replayed through real Klipper with `machine.cfg`). Not yet: three columns only (T-0177), several commands and the suspect path never sent (T-0176) |

Where each runs: the twin, the service tests and the geometry model run inside an agent session and in CI. Klipper
itself was first run only in CI, because agent sessions could not download it (finding T-0040); the T-0175 session
could, so it runs in a session when github.com is reachable.

Three layers ADR-0007 proposed are **left out** (judgment calls below):

| Left out | Why | What covers the question instead |
| --- | --- | --- |
| A rigid-body physics engine (MuJoCo) for timing, loads and the lift dropping on power loss | What is uncertain in this machine is suction, friction and print fit, which such engines do not model; you ruled the same way for the demo (ADR-0017 point 4) | Move times from Klipper's own motion planner (T-0082); loads by hand calculation in lanes `mech` and `cad`; the lift holding unpowered by bench test B-002 steps 19 and 20 |
| Klipper in real time behind Moonraker (the door the Pi software will actually knock on) | Three attempts in CI did not get our machine file loaded (finding T-0040) | The service's motion adapter is tested against the twin; the first real exchange with Moonraker happens on your Pi. A fourth attempt is a proposed task, not a blocker |
| SolidCraft for assemblies and motion studies | Agent sessions cannot download it (T-0056); build123d already does the fit and clearance checks | `cad` check |

Why: every piece is boring on purpose. The twin is about 800 lines with no dependencies, so any agent can read
and change it in one session; Klipper is the real program, not our imitation of it. Evidence: findings T-0040,
T-0041, T-0063, T-0072. Judgment call? Yes: the three exclusions.

### 2. What simulation is trusted to prove, and what still needs a bench test

Chosen: **simulation is evidence for logic and for geometry, and for nothing that depends on two surfaces
touching.** It can show that *if* a fault happens the software notices and the catalog stays right. It cannot show
how often the fault will happen. Put as a rule every lane can apply:

- A number that came out of the simulation is written "computed from `[assumed]` values". It is never tagged
  `[measured]`.
- A bench result enters the project by replacing an `[assumed]` line in `simulation/twin/params.py` with
  `[measured: B-xxx]`. From then on every simulated run uses the real value.
- A passing simulation is a condition for asking you to build something. It is never a reason to skip the build.

| Question | Simulation can answer it | Only the bench can answer it |
| --- | --- | --- |
| **Catalog** | If the machine picks two cards, misses a pick, jams, or loses power mid-move, does the software notice and does the catalog still match what is in the pockets? Yes: that is what the twin is for | — |
| **Double picks** | Which checks catch one: the stack height before and after, the destination height, and distrust spreading from a doubtful pocket. With all three, no wrong pocket went unmarked in 20 long runs at any touch noise tried [measured: this session, `python3 simulation/twin/soak.py`; fault rates and noise `[assumed]`] | How often the cup lifts two cards (B-002). Whether two cards on the cup really read 0.3 mm higher when set down, or the cup's bellows hides it (B-002, threshold TH-H3) |
| **Touch accuracy** | How good it must be: about 0.030 mm spread, or false alarms swamp the user [computed, finding T-0041] | Whether the real head achieves it (B-002, TH-H2) |
| **Motion commands** | The firmware accepts the machine file and every command; a wrong command is refused by name; no command sequence, in any order or after any power cut, moves the head sideways while it is down or changes level outside the well [measured: 36,000 random commands and 2,000 random power cuts on our geometry model, finding T-0072] | That switches are wired and the right way round, motors do not skip, belts do not slip, the real board's pins are right. First power-up, not simulation |
| **Fit and clearance** | The parts as drawn fit the printer and each other, and the retriever as boxed clears the wall everywhere (lane `cad`) | Printed sizes and fits (B-003 coupon), whether the shelf joint is stiff enough (B-005), real card size (B-004) |
| **Speed** | Which choices are faster than others: the bottom level costs 5.5 s more per filed card than the top; digging across levels costs 125 s against 84 s [computed from `[assumed]` speeds, finding T-0063] | The real seconds. No simulated time is a promise until B-002 times the lift and the MVP times a whole job |
| **Recognition** | That the software handles "sure", "name only" and "no idea" answers correctly (once T-0042 exists) | What the real camera, lens and lights see on real card stock (B-001) |
| **Lift on power loss** | That the software recovers *if* the lift holds where it stopped | That it holds (B-002 steps 19 and 20). With no stop button this is the safety case |
| **Trays** | That a job refuses to start with a tray open and what happens if a tray sits 2 mm out | That the latch seats within tolerance and the head can pop it (proposed B-002 step 23) |
| **Suction, friction, static, curled cards** | Nothing. Out of scope for good | Everything (B-002) |

Why: the costly failure for a card catalog is silent error, and that is a logic property the twin can exercise
thousands of times a minute. The costly failure for a simulation is being believed about contact physics, where a
plausible invented number looks exactly like a result. Evidence: ADR-0007 "What simulation will not be trusted
for", findings T-0041 and T-0063, `simulation/klipper/README.md` "What this does and does not prove". Judgment
call? No: this restates a hard rule of the project and makes it checkable.

### 3. The integration test suite that must pass before hardware is ordered or built

Chosen: **the gate is a named set of automatic checks, all green on `main` at one commit, and it gates the machine,
not the bench rigs.**

| Stage | What must be true first |
| --- | --- |
| A bench request or its order (O-001, O-002) | The request states what simulation already showed and what it cannot show. The suite does **not** hold these: the rigs exist to measure exactly what simulation cannot |
| Interfaces frozen (gate G2) | The end-to-end suite below passes against the interface documents as written |
| The order for the machine itself, and your build (G3 → G4) | The same suite passes again with the bench results in place of the assumed values, at the pass thresholds in `lanes/qa/thresholds.md` |

The suite, and how much of it exists:

| Check (CI name) | What it holds | Today |
| --- | --- | --- |
| `sim twin` | The twin behaves as specified and its geometry, command names and error names equal ICD-01 and ICD-03, read from those documents' own text | Exists. **Would fail on `main` today** (below) |
| `sim-klipper` | Real Klipper accepts the machine file and all commands; the commands obey the motion rules; travel limits equal the twin's | Exists, green [measured: run 47399313871, 2026-12-04] |
| `service` | The Pi software's pick-and-place logic against the twin; its model and ICD-05 agree | Exists, green on the enclosed machine (T-0092), the twin's only layout (T-0130) |
| `cad` | Parts build, fit the printer, assemble without overlap, clear the retriever | Exists, green (lane `cad`) |
| `demo` | The walk-through replays only what the twin did | Exists, green (lane `demo`) |
| `vision real` | Recognition scores on real card scans | Exists, green (lane `vision`) |
| `sim e2e` (T-0045, T-0175) | The real service, the twin, the simulated camera and the command stream Klipper accepted, together: file 200 cards, pull one card, pull a deck list, recover from an injected double pick and from a fault mid-move; the catalog equals the twin at the end of each | **Built for one wall width; some commands and paths never exercised.** Built: 21 scenarios, the service on the twin with the simulated camera (T-0045); every scenario's commands written as G-code and replayed through the real Klipper v0.14.0 in batch mode with `machine.cfg` unchanged, 35,929 commands in 21 streams, all accepted, no move out of range [measured: T-0175 session, `simulation/klipper/replay.py`]; a deliberately bad stream is failed for each of six kinds of problem (T-0175). **Not built:** the suspect-pocket path, `PARK`, `SET_POCKET_OFFSET`, `TRAY_RELEASE`, `TOUCH SAMPLES/EXPECT` and any `E_` refusal never appear in a stream (T-0176); widths other than three columns (T-0177); Klipper in real time behind Moonraker (decision 1, left out). Batch mode has no switches: after each touch, fault and restart the replay puts Klipper's state where the twin says (`config/sim-replay.cfg`), so the replay holds the commands, not the switches |

**What is wrong today.** ICD-03 was amended on 2026-12-04 (T-0072) and the twin has not followed: it lacks
`SET_POCKET_OFFSET` and still raises `E_NO_TOUCH`, a name the interface no longer has. Two of the twin's 83 tests
fail on `main` for exactly that reason [measured: this session]. That is the test doing its job. But the `sim twin`
check still shows green, because it only runs when the twin's own files or ICD-05 change, and this change was to
ICD-03 [verified: `.github/workflows/sim-twin.yml`; last run on commit 4654a17, before the amendment]. T-0104 brings
the twin up to date; the trigger needs ICD-01 and ICD-03 added so an interface change re-runs it (proposed in
finding T-0046). Until both land, do not build on the twin's error names.

Why: the checks already exist as separate jobs; naming them as one gate costs nothing and tells every lane what
"simulation passes" means. Holding the bench orders behind an unfinished suite would delay the only work that
removes `[assumed]` from the twin. Evidence: `meta/PHASES.md` (G2 and G3 exit criteria), the workflows in
`.github/workflows/`. Judgment call? Yes: that the gate does not hold O-001 and O-002, and the five scenarios.

## Free to change without re-approval

- Everything inside the twin: how a fault is modelled, state names, the reference controller, the time model
  (T-0082), new faults, new signals, as long as its commands and errors stay those of ICD-03.
- Every value in `simulation/twin/params.py`, provided it keeps an evidence tag and equals its ICD where one exists.
- Which Klipper version is pinned; how the geometry model in `simulation/klipper/` is written.
- How the simulated camera degrades a picture; which card images it uses.
- How the adapters are shaped in code, and how the Pi-processor build runs in CI.
- Adding scenarios or checks to the suite; making a check stricter; moving a check between workflows.
- Trying again to run Klipper behind Moonraker in CI, or adding a slicer step: additions, not changes of direction.

## Would need re-approval

- Quoting a simulated result as evidence for suction, friction, card curl, print fit, or how often any fault
  happens; or tagging a simulated number `[measured]`.
- Ordering or building the machine with a check in the suite red, removed, or loosened to make it pass.
- Letting the twin do something the interface documents do not describe, so that software passes in simulation
  and fails on the machine.
- Adding a physics engine, or any tool that cannot run headless in CI from a clean checkout.
- Dropping one of the five end-to-end scenarios, or the rule that each ends with the catalog equal to the twin.
- Replacing real Klipper in the check with an imitation of it.

## Supporting ADRs and findings

- `docs/decisions/ADR-0007-simulation-stack.md` (the starting proposal; decision 1 says which rows stand)
- `docs/decisions/ADR-0017-demo-is-the-blueprint.md` (no physics engine), `docs/decisions/ADR-0022-demo-lane.md`
- `docs/decisions/ADR-0020-lift-homes-upward-on-a-ceiling-switch.md`, `docs/interfaces/ICD-03-motion.md`
- `lanes/sim/findings/T-0040.md` (Klipper with no machine), `T-0041.md` (the twin, double picks), `T-0063.md` (the
  enclosed machine), `T-0084.md` (blueprint panel), `T-0046.md` (this report)
- `lanes/fw/findings/T-0072.md` (the command set under Klipper), `lanes/cad/findings/T-0068.md` (retriever envelope)
- `simulation/twin/README.md`, `simulation/klipper/README.md` (what each piece does and does not model)

## What is proven, and how

| Claim | How it was shown |
| --- | --- |
| The twin keeps every card accounted for through picks, places, digs, five kinds of fault and a power loss | 80 of 83 tests pass; 1 is an expected failure held open on purpose (tray floor 4.8 mm drawn against 9.0 mm in ICD-01, T-0094); 2 fail on the ICD-03 amendment (T-0104) [measured: this session] |
| The twin's pocket positions, pitches, numbering and travel equal ICD-01 sections 2 to 4 | Tests that parse the document's tables; all of those pass [measured: this session] |
| The twin's catalog is ICD-05's: the schema and its replay rule are executed from the document's own text | `simulation/twin/catalog.py` [measured: this session] |
| With height checked at source and destination and doubt spreading, no wrong pocket is left unmarked | 20 runs of 300 cards in and 15 out, at touch noise 0 to 0.08 mm [measured: this session, `soak.py`]; rates missed 2 %, double 1 %, jam 0.5 % are invented round numbers `[assumed]` |
| Real Klipper loads the machine file and runs all thirteen commands; 14 wrong commands are each refused by name | [measured: CI job 145172076331, finding T-0072] |
| No order of commands and no power cut breaks the motion rules, on our geometry model | 12 checks [measured: this session]; it is our model of the commands, not Klipper, and geometry, not physics |
| The Pi software's state machine keeps the catalog right against the twin | 60 tests [measured: this session], run then on a layout since deleted (T-0130); the service's tests have run on the enclosed machine since T-0092 |
| The demo shows nothing the twin did not do | `python3 demo/build.py --check`: 195 frames, catalog matches machine [measured: this session] |
| The firmware check takes 23 s from a clean runner | [measured: CI job 142998143760, finding T-0040] |

Not proven by anything in this lane: every rate, every time in seconds, and that the full process works end to end
with the real service (T-0045).

## Judgment calls

| Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- |
| A physics engine for timing, loads and lift drop (ADR-0007 row "Rigid-body dynamics") | Left out for the MVP | Build a MuJoCo model from the CAD | A new task; it installs with one command. Nothing built so far would change |
| Klipper in real time behind Moonraker in CI | Parked after three failed attempts; first real Moonraker exchange is on the Pi | Keep trying before any hardware | A task of unknown size; the proposed first step is in finding T-0040 |
| Whether the suite holds the bench orders O-001 and O-002 | No: it gates freezing the interfaces and ordering the machine | Hold every purchase until the end-to-end suite exists | None; it is a rule, not code. Holding O-001 would cost weeks, given the pump's two-week lead time |
| The end-to-end scenarios | Five: file 200, pull one, pull a deck list, injected double pick, fault mid-move | The four in T-0045 as first written (no mid-move fault; proposed by T-0002) | One scenario more or less |
| This lane's own clearance sweep (T-0044) | Treat lane `cad`'s retriever-envelope check as the clearance check and propose T-0044 be dropped or narrowed | Build a second sweep in this lane | None until someone builds it |
| The camera in the twin until T-0042 | Reads every card correctly, only over the station with the lights on | A made-up misread rate now | One function |
| Fault rates used to exercise the software | Invented round numbers, clearly labelled, not estimates | The threshold rates in `lanes/qa/thresholds.md` (missed 5 %, double 2 %, jam 0.05 %) | One line; proposed for the soak in T-0045 |
| The approval notice | Not appended to `human/INBOX.md`, which ADR-0014 retired; the synthesizer lists this report in `human/REVIEW.md`, as for the fw and vision reports | Append to the archived inbox as the task's criterion says | One line |

Earlier calls inside the twin (what a power loss does to a held card, an unseated tray stopping 2 mm out, the lights
being their own command, and others) are in finding T-0063 and already in `human/REVIEW.md`.

## Waiting on the physical world

Nothing in this lane is blocked. Each bench result below replaces assumed lines in `simulation/twin/params.py`.

| Bench test | State | What the twin uses until then |
| --- | --- | --- |
| B-002 pick rig, stage 1 (needs the O-001 parts; Tyler approved the list on 2026-12-04 and orders once, when the design is integration tested and the plans are final) | Written | Missed, double and jam rates of 0 by default, or 2 %, 1 %, 0.5 % for exercise `[assumed]`; vacuum "card held" below −10 kPa `[assumed]` |
| B-002 stage 2, lift axis (needs O-002, not yet written) | Written | Touch noise 0.05 mm `[assumed]`; waits of 0.3 s for vacuum and release and 5 s per picture `[assumed]`; lift 50 mm/s, track 200 mm/s and the other firmware limits `[assumed]` (move times are worked out from them, T-0082); the lift holds when unpowered `[assumed]` |
| B-002 step 23, tray seat (proposed, not yet in the request) | Proposed | An unlatched tray stops 2.0 mm out; a released tray pops 18 mm `[assumed]` |
| B-003 tolerance coupon (runnable now, nothing to buy) | Written | Placement error ±0.75 mm, mouth lead-in 2.5 mm per side `[assumed]` |
| B-004 measure cards (runnable now, nothing to buy) | Written | Card thickness 0.305 mm [verified: https://mtg.wiki/page/Card, 2026-12-01, via `docs/ARCHITECTURE.md`]; 100 cards per pocket `[assumed]` |
| B-001 recognition bench (needs O-001) | Written | No simulated camera yet; real photos from it become the camera's test set (T-0042) |
