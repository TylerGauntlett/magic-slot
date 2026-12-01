---
id: T-0050
title: Resolve the F1 cross-lane contradictions
lane: sys
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0012-f1-reconciliation.md]
claimed_by: R-20261201-2054-worker
---

## Goal

The first eight F1 tasks ran in parallel and assumed different things. Decide each conflict below (or name the task that decides it) in one ADR, so T-0023 drafts the ICDs from a single set of numbers and the lane records agree with each other.

## Context

- `docs/decisions/ADR-0002-pick-head.md`, `ADR-0003-axes.md`, `ADR-0005-controller-and-power.md`, `ADR-0006-camera.md`
- `lanes/fw/findings/T-0015.md`, `docs/interfaces/ICD-05-catalog-schema.md`, `docs/evidence-audit.md`
- `human/bench/B-001-recognition-bench.md`, `human/bench/B-002-pick-rig.md`, `lanes/bom/LANE.md`
- Conflicts found by the synthesizer (R-20261201-2041-synth):
-   1. **Light voltage**: ADR-0005 switches lights from a 24 V board output (5 W); ADR-0006 chose a 5 V strip (0.32 A) and asks for a switched 5 V output.
-   2. **Lift drive in firmware**: the T-0015 skeleton has Z as `rotation_distance: 40` with a 5:1 gear; ADR-0003 chose a T8 screw (8 mm per turn, no gear). ADR-0005 also still lists a geared lift motor as an option.
-   3. **Vacuum sensor wiring**: ADR-0005 lands it on the board's spare inputs; T-0015 shows Klipper cannot read it, so it goes to the Pi's I2C.
-   4. **Pump location and X travel**: ADR-0002 keeps pump and valve in the plinth and sizes the tube for 648 mm of X travel; ADR-0003 counts the pump in the X moving mass and gives 576 mm of travel.
-   5. **Card size in use**: the audit says design for 63.5 × 88.9 mm; B-002's test pocket and `cad/parts/sample_tray.py` use 63 × 88 mm; ADR-0003 and ADR-0006 use the larger size.
-   6. **Camera position**: ADR-0006 needs about 125 mm under the held card; ADR-0003 assumed 56.5 mm of headroom and a camera on the lift carriage. Decided by T-0053; record the outcome or the dependency here.
-   7. **Part and bench IDs**: `B-xxx` means both a bench request (CLAUDE.md, PHASES.md) and a bought part (`lanes/bom/LANE.md`); B-001 labels bought items `P-xx` (the printed prefix); B-002 uses V-/M-/E- prefixes.
-   8. **Catalog state for double picks**: ADR-0002 needs a "suspect pocket" state and re-verify operation; ICD-05 has none.
-   9. **Architecture text**: `docs/ARCHITECTURE.md` still describes rack-and-pinion X, a geared climbing lift, a 5 V buck for the Pi, pick-and-place as firmware macros and a separator lip only. Do not rewrite headline rows that Tyler has not approved; mark each as "proposal pending in lane record" with a link.
- `lanes/sys/LANE.md`, `lanes/sys/INBOX.md`

## Acceptance criteria

- [ ] Each of the nine conflicts has a decision with its reason, or names the open task that decides it
- [ ] Every ADR, ICD, bench request or skeleton that the decision makes wrong is listed with the exact edit needed, and edits inside `docs/` and `human/bench/` are made
- [ ] Any change to `docs/ARCHITECTURE.md` is called out in `human/INBOX.md`
- [ ] One ID scheme for bench requests and parts is stated and applied to B-001 and B-002
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Choosing new parts or redoing a lane's ADR; pick between what the lanes already proposed
- Drafting the ICDs (T-0023)
