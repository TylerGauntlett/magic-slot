---
id: T-0165
title: Re-place the tray's seated switch and magnet seats, give the Z home switch adjustment, and carry the magnet tray hold into the mech report
lane: mech
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0164]
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/section_check.py, lanes/mech/RECORD.md, lanes/mech/findings/T-0165.md]
claimed_by: R-20261206-0428-worker
---

## Goal

T-0069 (merged, partly met) replaced the tray's hook and springs with a magnet pair and a lip, and placed three seated switches and the lift's home switch. Review found four placements that do not hold as written (review note at the top of Amendment 4). After this task each has a position that passes a check able to fail, and the mech report states the new tray hold.

## Context

- Review note under "Amendment 4" in ADR-0016; `sync/runs/R-20261205-2131-synth.md` (review of #155); `lanes/mech/findings/T-0069.md`
- `cad/parts/bin_shell.py` (lines near 114, 145 to 175, `_lintel()`), `cad/bought/d2f.py` (operating-point datum `[assumed]`; T-0151 reads the drawing), `lanes/cad/magnet_pull.py`
- Depends on T-0164 only because both edit `section_check.py` and ADR-0016
- O-5 / ADR-0027: the tower stop on the top-rail socket and the three-wide input/output bin predate per-column rails; place things so they survive, or say what T-0166 must move

## Acceptance criteria

- [ ] The seated switch's whole case (with its adjustment slots), not only its nose, clears a held card by the amendment's 2 mm rule and sits in solid material; the check covers the case
- [ ] Both magnet seats leave a floor (no through hole in the 3.0 mm lip; no breakout below z 45.1), with the pull at the resulting gap recomputed by `magnet_pull.py`
- [ ] The Z home switch has an adjustment range that covers its ±1.5 mm operating point, drawn inside the 15 mm band; the tube loop's 0.9 mm to that switch (review of #152) is checked
- [ ] Machine depth: say whether the tray lip makes the footprint 250 mm (from 247) or the lip goes flush, as a judgment call
- [ ] `lanes/mech/RECORD.md` lines that still say hook and pop are corrected; the sim, demo and qa follow-ups (remove the pop from the twin, TH-Y7) are proposed with exact file lines
- [ ] `section_check.py` passes
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- CAD (proposed: draw Amendment 4, after this task)
- ICD-02's three tray inputs (elec, T-0071)
