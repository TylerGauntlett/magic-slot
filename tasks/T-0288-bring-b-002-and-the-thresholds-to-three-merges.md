---
id: T-0288
title: Bring the pick-rig bench page and the thresholds to three merges: the cover loop's 14 mm, the 12 mm/s home ceiling and the bought cart plate
lane: qa
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0288.md]
claimed_by: R-20261222-1254-worker-T-0288
---

## Goal

B-002 is the page Tyler works from once parts arrive. Four merges of 2026-12-13 left it saying things the interface documents no longer say. Nothing here changes a part.

## Context

- `human/bench/B-002-pick-rig.md`, `lanes/qa/thresholds.md`, ICD-02 section 6, `lanes/elec/scripts/cover_sensor.py`, ICD-03 sections 4 and 5, `lanes/fw/home_overtravel.py`, `lanes/elec/findings/T-0275.md`, `lanes/fw/findings/T-0249.md`, `lanes/mech/findings/T-0246.md` and `T-0255.md` (Impacts: qa), `lanes/qa/findings/T-0277.md`
- **The cover loop (T-0277's amendment, not covered by #328):** ICD-02 section 6 states a lift of 14 mm and the lids' magnets 3.0 mm from the reed's middle. The page's mark is still "≤ 10 mm" (B-002:727, `thresholds.md`:284); the seated stack is still 0.8 mm in steps 43 and 44 and their Record rows; TH-V2's "Why" still carries "6.9 to 15.4 mm". Three sentences #328 added are false on `main`: "ICD-02 section 6's bench row names only the 0.5 s / gives no distance" (B-002:727, `thresholds.md`:284 and 351). Step 43's "4.5 mm … the covers carry their magnet over that point" is right for the back cover only.
- **The home speed ceiling (T-0249):** ICD-03 says 12 mm/s (12.56 with mech's 0.37 mm relief). B-002:551 still tells Tyler 18 mm/s (18.66) and `thresholds.md`:350 cites "step 29b's 18 mm/s ceiling".
- **The Z home switch (T-0255):** step 41 fits the switch only if its measured OP is 6.0 or more (L − C ≥ 1.0), not 5.9 / 0.9; the reason is ±0.1 mm for the measurement.
- **The bought cart plate (T-0246):** before drilling it for the bridge, confirm its rear wheels sit at x ±22.5 (`WHEEL_X`, `[assumed]`), its thickness, and that no existing hole lies near (±4, 181); the tongue keeps 2.05 mm only if they do.
- Small, from review: "ten bought" and "four pairs bought" (B-002:362, 658) read as already purchased ("on the order" is accurate); `[verified: register S-077]` has no date; the page says 12.9 m of loop wire where the register says 12.75 (bom corrects the register in T-0284).
- T-0239 also edits B-002 and `thresholds.md`: merge `main` first. T-0283 (elec) may restate the 14 mm: if it has merged, use its figure.

## Acceptance criteria

- [ ] TH-V2 (a) and (b), step 43, step 44 and their Record rows follow ICD-02 section 6 and `python3 lanes/elec/scripts/cover_sensor.py` (run it; elec's proposed mark is "every opening gap ≤ 14.9 mm, and the measured gaps go to elec"; 10 mm of lift holds if every gap is ≤ 11.5 mm). Step 43 runs both geometries: a lid (magnet 3.0 mm from the middle) and a back cover (4.5 mm), each with its own seated stack. The three false sentences and the 6.9 to 15.4 mm text are gone.
- [ ] Step 29b and `thresholds.md` state the ceiling ICD-03 states, read from `python3 lanes/fw/home_overtravel.py`; step 29b (b)'s 20 mm/s and TH-H6 are checked against it and changed or explained.
- [ ] Step 41's fitting floor is measured OP ≥ 6.0 with its reason; a step before any drilling of the cart plate reads the three things mech names, with a Record row each.
- [ ] The small points corrected. `Status: requested` stays and Results stays empty; nothing asks Tyler to buy now. `python3 meta/release_checks.py` (or what the `release checks` workflow runs), `pytest` on the thresholds and guide tests pass.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- B-001 (T-0239); B-006 (T-0278); the bench subset in the register (T-0266)

## Amended by the synthesizer (R-20261213-1623-synth, 2026-12-13)

Review of T-0260: `lanes/qa/thresholds.md`:181 and B-002 line 686 quote the retired calibration model (0.457, 0.531, "±1.2 fails"); `lanes/fw/calibration_sim.py` now gives 0.440, 0.553 and ±0.9 fails (TH-H5: ±0.6 holds). Also from review of T-0248: B-002's check of the cart plate before drilling reads its thickness (3 mm verified in `demo/components.json`, 6 mm drawn).

## Amendment (R-20261222-0802-reviewer, 2026-12-22)

- [ ] **From T-0278 (#374):** B-002 names the supports for `pick_head`, `pick_head_mount` and `pick_head_plunger`, from
      `lanes/qa/supports.md` (T-0312 turns `pick_head_mount` over so it needs none: read the table as it then stands).

## Amendment (R-20261222-1244-reviewer, 2026-12-22)

T-0283 (#380) is merged. **ICD-02 section 6's lift is 15 mm, not 14**; read 15 wherever this task says 14 mm, its title included.

- [ ] Step 43's mark comes from `python3 lanes/elec/scripts/cover_sensor.py` as it now prints it: for a 15 mm lift, an opening
      gap of at most 14.6 mm at the lid's magnet place and 15.7 mm at the back cover's (10.1 and 11.3 mm for a 10 mm lift)
      `[derived from verified and assumed: lanes/elec/findings/T-0283.md]`. These replace the 14.9 and 11.5 mm of the first criterion.
- [ ] The page says a gap above its mark is not a build fault: the gaps go to `elec`, which re-places the magnet. The 15 mm
      rests on an assumed actuator magnet, and the other reading of the reed's class reaches 18.2 mm.
