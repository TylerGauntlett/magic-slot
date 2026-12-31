---
id: T-0594
title: See in CAD whether a short piece of silicone tube fits between the pick head's fitting and the clip, before the mount plate is sliced
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0586]
needs: none
outputs: [cad/parts/_head_tube.py, lanes/cad/tube_ways.py, lanes/cad/findings/T-0594.md]
claimed_by: R-20261231-2118-worker-T-0594
---

## Goal

By calculation the head still misses B-002's TH-P10 with the air tube on it: 106 g at the switch's trip against 80, 229 g at full travel against 150 `[derived from assumed]` (T-0586). Soft silicone tube (S-013, already on the parts list) would bring the push to about 0.04 N, but nobody has checked its room or its joints. After this task B-002 has a drawn second way to try on the same printed plate, or the finding says why there is none.

## Context

- `lanes/cad/findings/T-0586.md`: "The ways compared", "Silicone", "What would overturn it"; the row for S-013 in `lanes/cad/tube_ways.py`; `check_bow()`, `check_wall()`, `check_guide()` in `cad/parts/_head_tube.py`
- `cad/parts/pick_head.py` `TG_WAY`, `TG_CLIP`: the clip is made for the 4 mm tube, so the joint's place decides whether it still holds
- `release/bom/bom.csv` S-011, S-013

## Acceptance criteria

- [ ] The link is worked out with both joints: how the 3 mm bore goes onto the 4 mm tube and into the 4 mm fitting, the stiff length each joint takes, the free length left, and the push at rest, at the trip and at the hard stop.
- [ ] It holds the checks the tube holds (air to the pocket's wall with a 5 mm outside, room in the head and the lift's tower), or the finding names the one it fails and by how much. Least bend and flattening under vacuum are `[assumed]` unless a page gives them.
- [ ] If it fits, `pick_head_mount` takes both ways on one print, changed as little as that needs, and a test holds both. If it does not, no piece changes and the finding says so.
- [ ] The tube of T-0586 stays the first choice in the design and the guides; the finding tells qa (T-0589) in a few lines how to build and set the link on the rig.
- [ ] `cad`, `demo`, `release checks`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Making the link the first choice: B-002's scale decides that. The elbow fitting. The guide's text.

Created by R-20261231-1640-reviewer (2026-12-31) from the review of T-0586 (#838). It may change the mount plate, so T-0572 waits for it.
