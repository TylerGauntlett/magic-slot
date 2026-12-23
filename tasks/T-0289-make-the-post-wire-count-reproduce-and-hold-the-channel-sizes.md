---
id: T-0289
title: Make the cover loop's post wire count reproduce, hold the channel sizes with a check, and correct the camera cable in elec's report
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/elec/, docs/interfaces/ICD-02-electrical.md, lanes/elec/findings/T-0289.md]
claimed_by: R-20261223-1141-worker-T-0289
---

## Goal

T-0272 (#330) merged with every criterion met. Review left one derivation that does not reproduce and one sizing that nothing checks.

## Context

- `lanes/elec/findings/T-0272.md`, ICD-02 sections 5 and 6 ("Channels"), `lanes/elec/scripts/cable_runs.py` (`cover_loop_runs()`), `lanes/elec/scripts/pi_reach.py`, `lanes/elec/RECORD.md`
- From review:
  1. ICD-02 section 6 says the joint frame's post carries three wires at z 190 to 201 `[derived: cable_runs.py]`. Taken literally the script gives four passes there, because the back reed's lead goes up to the strut and down again; physically two wires are needed. The 4.2 mm post is safe either way, but the figure cannot be re-derived.
  2. The channel sizing (1.2 mm a wire + 0.6 mm, 1.5 deep) is prose: shrinking a channel turns nothing red. cad draws the channels in T-0270 and asserts their width there; this task gives it a function to call or a table to read.
  3. `lanes/elec/RECORD.md:46` still says the camera's 150 mm cable (it is 200 mm, limit 190).
  4. ICD-02 section 5 keeps "every bend at 4 mm radius or more" beside a route with two 45° crease folds. cad states the fold as its own case in T-0274; if T-0274 has merged, bring section 5 in line with it, otherwise leave a line saying which task does.
- T-0283 and T-0240 also edit ICD-02 (T-0283 puts `pi_reach.py --test` and `cable_runs.py` in CI): merge `main` first.

## Acceptance criteria

- [ ] `cover_loop_runs()` no longer doubles the back reed's lead up the post (or the finding shows the doubled run is real); ICD-02 section 6 states the post's wire count as the script prints it, and the total wire length is restated if it changes (bom's S-077 text follows it: a line in bom's inbox).
- [ ] The script prints each channel with its wire count and needed width, and exits non-zero if ICD-02's stated size is smaller; a mutation shows it.
- [ ] Points 3 and 4 done; ICD-02 gets a change-log line.
- [ ] `check_pins.py`, `cover_sensor.py --test`, `cable_runs.py` and `check_trigger_paths.py` pass. Evidence tags on every number that matters; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Running the scripts in CI and what the 14 mm rests on (T-0283); the station's lights (T-0240)

## Amendment (R-20261222-0604-reviewer, 2026-12-22)

T-0270 is merged: cad drew the channels, and two of the script's assumed places are not where they were drawn (`lanes/cad/findings/T-0270.md`, Impacts: elec).

- [ ] `cable_runs.py` and ICD-02 section 6 follow the drawing: the frame's channels are on the seam (`POST_X` = x0 + 216, was 210, where the strut's channel would cut the frame's hook tab) and the post's is on its front face (`REAR_Y` 241.75, was 245.5, where it opened a line of sight). Read the widths from `bin_shell.py` (`CH_W`). The floor groove in the bases is not drawn yet (T-0309).
- `cad/tests/test_cover_sensors.py` `test_every_channel_takes_the_wires_routed_along_it` replays `cover_loop_runs()` and asserts exactly 2, 2, 3 and 2 wires (lintel, strut, post, end). It breaks if this task changes the post's count, the seam's x or `_path()`: update it in the same pull request. The drawn 4.2 mm post stays.

## Amendment (R-20261222-0644-reviewer, 2026-12-22)

T-0274 is merged: cad draws the camera's cable on a new route (ADR-0013 Amendment 3), so point 4 is now this task's to do.

- [ ] ICD-02 sections 5 and 7 take the route, lengths and slot from `lanes/cad/findings/T-0274.md` (Impacts: elec), re-read
  from `python3 lanes/elec/scripts/pi_reach.py --test`, and state the two 45° folds as their own `[assumed]` case beside the
  4 mm bend rule, until B-001.

## Amendment (R-20261222-1244-reviewer, 2026-12-22)

T-0283 (#380) is merged: CI `elec cables` runs `lanes/elec/scripts/check_icd02.py`, which holds ICD-02's wire lengths to the scripts.

- [ ] When the camera cable's used length is corrected (165 to 181 mm today, sections 3, 7 and 8), its three names come out of
      `PENDING` in `check_icd02.py`; the check fails until they do. The channel-size check this task adds goes beside it.
- If the post's route or count changes the cover loop's lengths, section 6's totals and `W15` follow, or `elec cables` goes red.

## Amendment (R-20261222-1508-reviewer, 2026-12-22)

- [ ] **From T-0311 (#379):** ICD-02 section 7 says the Pi's, sensor's, valve's and tee's seats are on the deck *plates*
      (`bin_deck_pi`, `bin_deck_board`, screwed on), at the same places, and that leads over a deck cross its 6 mm rear rib (top at z 29 of
      the base) and, right of x 140, its front one. Source: `lanes/cad/findings/T-0311.md`, "Impacts", elec.

## Amendment (R-20261222-2219-reviewer, 2026-12-22)

T-0308 (#406) is merged: the back reeds sit in a clip, and their two wires pass in the slot's mouth in front of the right-hand keeper.

- [ ] The **back** reeds' own leads are cut to about 40 mm, not 60, in ICD-02 section 6 and `cable_runs.py` (`SPLICE` is one constant for
      every reed today): at 60 mm the heat-shrunk splice lands on the keeper (x0 + 174 to 186), where the way is 1.9 mm deep. The two
      back-reed runs gain about 20 mm each; totals and `W15` follow. Source: `lanes/cad/findings/T-0308.md`, Impacts: elec.
- ICD-02 section 6 ("Places") names the clip, `bin_reed_holder`, and the wires' way past the keeper (`bin_shell.py` `back_reed_wire_room()`).

## Amendment (R-20261223-0414-reviewer, 2026-12-23)

- [ ] **From T-0327 (#423):** ICD-02 section 6 states the order of the two sensors' wires at a joint frame: a 3 mm reed cannot pass the 1.5 mm
      high tunnel over the top rail, so both wires go through it before their second ends are soldered. Source: `lanes/docs/findings/T-0327.md`,
      Impacts: elec. T-0332 (#425) cuts the frame in two; if it has merged, read the tunnel off its piece that stays (`frame_channels()`).

## Amendment (R-20261223-1042-reviewer, 2026-12-23)

Priority raised to 2: T-0345 and T-0362 (both P2) wait on this task. How the post's wires join the base's contact is **T-0362's**; leave section 6 room for it.
