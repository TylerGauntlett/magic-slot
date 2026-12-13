# Time per card at the station (T-0237)

Copied from the job log of the `vision index` workflow's `remeasure` job (step "Time a card at the station against the full index"), which runs `python3 software/recognition/full_index.py station-time --index index.npz --photos 40` on every pull request that changes the recognition code. Stand-in cards (`synth`), not real photographs; a GitHub runner, not a Raspberry Pi.


Index: the stored one (102,848 rows) plus 40 stand-in cards; measured by https://github.com/TylerGauntlett/magic-slot/actions/runs/49081468768 · commit `94b43413a8`, on a x86_64 GitHub-hosted runner (4 CPUs), **not a Raspberry Pi**. Pictures: `synth.station_photo` enlarged to the sensor's 4608 x 2592 px (30.7 px/mm). Calibration from one empty picture and three with a card: 0.09 s; its place is 1.76 mm from the drawn one at the worst corner.

| Way of finding the card | Find (crop, outlines) | Hash search | OCR | **Total, mean** | Slowest | Confident | Confident and wrong | Tag |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ICD-06 section 1a: 25 places + the empty station (`station=`) | 0.04 s | 0.24 s | 0.14 s | **0.41 s** | 0.43 s | 39 of 40 | 0 | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/49081468768, 2026-12-13] |
| `locate` on the whole picture (no calibration) | 0.07 s | 0.02 s | 0.00 s | **0.09 s** | 0.10 s | 0 of 40 | 0 | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/49081468768, 2026-12-13] |

Budget: TH-R4, recognition 3 s mean and 6 s slowest on the Pi 4, 5 s of the 18 s a filed card takes (`lanes/qa/thresholds.md`). A Pi 4 is several times slower than this runner `[assumed]`: B-001 B5 measures it.
