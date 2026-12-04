# R-20261204-0624-worker-vision — T-0058

- What: ran the T-0017 recognition pipeline on real Scryfall images in CI (`vision-real` workflow,
  `software/recognition/real_eval.py`); results in `software/recognition/RESULTS.md`, finding in `lanes/vision/findings/T-0058.md`.
- Result: card name right 99.8 % and never confidently wrong (2,800 photos). **Printing confidently wrong for 110 of
  1,200 (9.2 %)**: promo, prerelease and The List versions print the ordinary card's collector number and set code.
  94 ms per card, 102 MB with the index loaded, on an x86-64 runner.
- Surprising: the live bulk-data listing has no `download_uri`; it lists `jsonl_download_uri` (gzip, one card per
  line, 81 MB). Scryfall's documentation page still describes the old shape. `recog.read_bulk` now reads both.
- Surprising: hash without OCR made no confident mistakes; the OCR rule is what introduces them.
- Sample (6,956 JPGs, 984 MB) is in the Actions cache under `scryfall-sample-v1`; later runs download nothing.
- Touched outside the task's listed outputs, inside the lane's code folder: `recog.py` (two small changes),
  `README.md`, `real_eval.py` (new), `RESULTS.md` → `RESULTS-synthetic.md` for the stand-in results.
- Skipped: Scryfall's JPEG-deprecation blog post could not be fetched (client error); not retried.
- Seen, not mine: two `run lock` workflow runs on this branch ended `startup_failure` when the PR was opened.
