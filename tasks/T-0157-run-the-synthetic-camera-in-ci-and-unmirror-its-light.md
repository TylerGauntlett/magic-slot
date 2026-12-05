---
id: T-0157
title: Run the synthetic camera's tests in CI and fix its mirrored light map
lane: sim
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/, simulation/camera/, simulation/klipper/README.md, simulation/klipper/config/mcu-skr-mini-e3-v3.cfg, lanes/sim/findings/T-0157.md]
claimed_by: R-20261205-1844-worker
---

## Goal

T-0042 merged the synthetic camera with 17 passing tests that no workflow runs (`sim-twin.yml` runs only `simulation/twin` and its path filter excludes `simulation/camera`). The review of #151 also confirmed a geometry bug. T-0045 (the G2 suite) builds on this camera, so it must be under CI first.

## Context

- `lanes/sim/findings/T-0042.md`; `sync/runs/R-20261205-1809-synth.md` (review of #151)
- `simulation/camera/camera.py:274-280`; `.github/workflows/sim-twin.yml`

## Acceptance criteria

- [ ] A CI check runs `pytest simulation/camera` on every change to `simulation/camera/`, `simulation/twin/` or `software/recognition/`; it needs tesseract; the check's name is added to the required-check list in `meta/PROTOCOL.md` step 1 as a proposal in the finding (do not edit the protocol)
- [ ] **The light and glare maps are no longer mirrored across the card's long axis.** `light_maps` has v ascending but source columns map to v descending (line 280), so `diffuse.T` and `glare.T` need `[:, ::-1]` (check this yourself; do not take the fix on trust). A test with a tilted card (`tilt_x_deg=6`: the model puts glare at v = +31.5 mm, the picture showed it at image y about 75 instead of about 563) and an off-centre card pins which side is bright
- [ ] `accuracy.py`'s table is re-run after the fix and the finding says what moved
- [ ] `camera.py:40`: 88 x 63 mm is not ISO/IEC 7810 ID-1 (that is 85.6 x 54 mm); correct the comment
- [ ] Now false since T-0117 merged (`fw-board` loads the real pins in CI): `simulation/klipper/config/mcu-skr-mini-e3-v3.cfg:2-3` ("NOT loaded by CI") and `simulation/klipper/README.md:63` and `:84`; correct them
- [ ] `PiCamera` (written from memory, never run) is either deleted or clearly fenced as untested for T-0043 to own
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Scoring real Scryfall images (T-0160); evening out the station light (elec, proposed)
