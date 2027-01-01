---
id: T-0574
title: Bring B-006 in line with the plug's pocket as drawn, and have the first joint frame's three bars looked at
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0309]
needs: none
outputs: [human/bench/B-006-base-joint.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0574.md]
claimed_by: R-20270101-0816-worker-T-0574
---

## Goal

B-006 was written before the plug's pocket was drawn. It should measure what the drawn pocket needs, and the first printed joint frame should show whether its three thin bars stand and a wire goes behind them,
before the other two frames are printed.

## Context

- `lanes/cad/findings/T-0309.md`, "What is drawn" and Impacts (`qa`); `cad/parts/bin_shell.py` `PLUG_POCKET`, `PLUG_BARS`, `PLUG_LIP`
- `human/bench/B-006-base-joint.md`: the parts table's row for `bin_frame` (26.4 cm³, "T-0309 has drawn the pocket"), step 3.12, steps 4.5 to 4.7; `lanes/qa/thresholds.md` TH-J2o

## Acceptance criteria

- [ ] Step 3.12 and TH-J2o tell the bundle apart: beside the housings at most what the 4.0 mm pocket takes, and the **folded lead where it passes behind a bar** at most 2.6 mm (2.8 mm is open there) `[derived from CAD]`. "If not" says which of the two is wrong and
      no longer sends a redraw to T-0309.
- [ ] Part C reads on the first frame: the three bars printed whole and upright without a brim, a 28 AWG wire slips behind each from its free end, and the joined plug goes in between the two lower bars and stays behind the post's front face. Each has a pass line or "record only".
- [ ] The frame's row has the volume of `cad/manifest.lock.json`, and says it waits on step 3.12 only.
- [ ] `board`, `release checks` and `bom` pass where they start. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guides (T-0573). Changing the pocket.

Created by R-20261230-2046-reviewer (2026-12-30) from T-0309's review (#804).
