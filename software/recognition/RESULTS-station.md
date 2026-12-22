# Time per card at the station (T-0237, T-0282)

A copy of what one run printed: https://github.com/TylerGauntlett/magic-slot/actions/runs/51000898721 (2026-12-22, pull request #375). The current figures are in the job summary of the newest `vision index` run, whose `remeasure` job runs `python3 software/recognition/full_index.py station-time --index index.npz --photos 40 --limit 1.0` on every pull request that changes the recognition code. The step is red over 1.0 s a card on average, on any confident and wrong answer, on fewer than 90 % named right, or on a calibrated place more than 3.0 mm off. If tesseract cannot be installed it times the card without OCR and warns. Stand-in cards (`synth`), not real photographs; a GitHub runner, not a Raspberry Pi.

Index: the stored one (102,848 rows) plus 40 stand-in cards, on a x86_64 GitHub-hosted runner (4 CPUs), **not a Raspberry Pi**. Pictures: `synth.station_photo` enlarged to the sensor's 4608 x 2592 px (30.7 px/mm). Calibration from one empty picture and 5 with a card: 0.15 s; its place is 1.56 mm from the drawn one at the worst corner.

| Way of finding the card | Find (crop, outlines) | Hash search | OCR | **Total, mean** | Slowest | Named right | Confident | Confident and wrong | Tag |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ICD-06 section 1a: 25 places + the empty station (`station=`) | 0.04 s | 0.24 s | 0.14 s | **0.41 s** | 0.47 s | 40 of 40 | 40 of 40 | 0 | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51000898721, 2026-12-22] |
| `locate` on the whole picture (no calibration) | 0.07 s | 0.02 s | 0.00 s | **0.09 s** | 0.10 s | 0 of 40 | 0 of 40 | 0 | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/51000898721, 2026-12-22] |

Budget: TH-R4, recognition 3 s mean and 6 s slowest on the Pi 4, 5 s of the 18 s a filed card takes (`lanes/qa/thresholds.md`). A Pi 4 is several times slower than this runner `[assumed]`: B-001 B5 measures it.
