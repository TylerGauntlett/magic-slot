---
id: T-0181
title: Bring the camera interface (ICD-06) and the recognition code into agreement, with a capture that cannot raise unseen
lane: vision
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-06-vision.md, software/recognition/, lanes/vision/findings/T-0181.md]
claimed_by: R-20261209-1638-worker-T-0181
---

## Goal

The freeze plan (T-0154) lists five rows between ICD-06 and Frozen, two with no task: its failure rule and its field names differ from the code. T-0156 has since decided that a capture that fails is a fault (`sensor_failed`) with the card held, not an unidentified card. Make the document and the code say the same thing so ICD-06 can be marked ready to freeze.

## Context

- `lanes/sys/findings/T-0154.md` (ICD-06 table), `docs/interfaces/README.md` 'Freeze plan'; `ls docs/interfaces` for the document's exact file name
- `lanes/app/findings/T-0156.md` (`SensorError`, cause `sensor_failed`); ADR-0008 (the `Camera` port; the real class will be `Picamera2Camera`)
- `simulation/camera/` and its 19 tests; `software/recognition/recog.py`

## Acceptance criteria

- [ ] Every ICD-06 row in T-0154's table is closed or has a named owner; field names in the document equal the code's, checked by a test that reads the document
- [ ] The failure rule is stated once: what `identify` returns when unsure, and what raises (`SensorError`) when the capture itself fails
- [ ] The recognition and camera suites stay green; the document's status line says 'ready to freeze' or lists what is left
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Writing `Picamera2Camera` against a real camera
- The full index (T-0074)

Created by R-20261206-0334-synth (2026-12-06).
