# recognition — offline prototype of card identification

Tasks T-0017, T-0058, T-0073. Takes a photo of one card and names the card, then the exact printing (a Scryfall
card `id`) when it can be certain of it; otherwise it says "name certain, printing one of these ids", or that it
found no card. It is the first working shape of the pipeline in
`docs/ARCHITECTURE.md`: card outline → straighten → perceptual hash against a reference library → OCR of the
collector line to tell reprints apart → low confidence goes to review.

**It has seen real card images, but never a photograph of a physical card.** Agent sessions cannot download
from Scryfall, so the unit tests and `RESULTS-synthetic.md` use stand-in cards drawn by `synth.py`. A GitHub
Actions job (`vision-real`, T-0058) downloads a cached sample of real Scryfall images and scores degraded copies
of them: that is `RESULTS.md`. Photographs from the machine's own camera are bench request B-001.

| File | What |
| --- | --- |
| `recog.py` | The pipeline: `locate`, `warp`, `hash_card`, `ocr_collector_line`, `printed_line` (what a printing prints), `Index.measure` + `Index.decide` (= `Index.identify`), and `read_bulk` (streams a Scryfall bulk file) |
| `synth.py` | Draws stand-in cards and turns them into "camera photos" at three difficulty levels |
| `cli.py` | `demo-data`, `build-index`, `identify` |
| `evaluate.py` | Runs the accuracy and speed scenarios on stand-in cards and prints `RESULTS-synthetic.md` |
| `real_eval.py` | Chooses a sample from Scryfall's Default Cards, downloads its images, scores degraded copies, prints `RESULTS.md`. Run by `.github/workflows/vision-real.yml` |
| `RESULTS.md` | Results on real card images, copied from the linked CI run |
| `RESULTS-synthetic.md` | Results on stand-in cards (T-0017) |
| `full_index.py` | The full-size index of every printing (T-0074) and the photo score against a stored one (T-0185). Run by `.github/workflows/vision-index.yml` |
| `index_refresh.py` | The monthly refresh of the published index, its photo gate and audit gate, and the release's `index.json` (T-0238). Run by the same workflow |
| `RESULTS-full-index.md` | The full index's build, name collisions, memory and search (T-0074) |
| `RESULTS-full-index-photos.md` | 1,500 test photos against the release `index-20261204`, with TH-R1a and TH-R1b's CI marks (T-0185), and the same photos at two other sizes (T-0315) |
| `RESULTS-camera.md` | The real sample photographed by the station camera model (`simulation/camera`) and by `synth.photograph`, per level, plus a tilt sweep (T-0160). Copied from the `station-camera` job's step summary; computed on [assumed] degradation |
| `RESULTS-bowed.md` | The real sample held in the photo station flat and bowed by the pick head (T-0508). Copied from the `bowed-cards` job's step summary; computed on [assumed] degradation |
| `RESULTS-calibration.md` | The camera's calibration on 100 sets of five real cards, before and after T-0548. Copied from the `calibration-sets` job's step summary; computed on [assumed] degradation |
| `test_real_eval_calibration.py` | The `calibration` command on stand-ins, and what turns it red (T-0548) |
| `test_bowed.py` | The bend `synth.StationBow` draws, and the `bowed` command on stand-ins (T-0508) |
| `test_real_eval_camera.py` | The `camera` command on stand-ins: every row of its report shows its own condition's numbers, and `--check` fails when it should (T-0160, T-0221) |
| `test_real_eval_check.py` | The `eval` command on stand-ins: its wrong counts are the pipeline's own rule's, and `--check` fails when it should (T-0455) |
| `test_vision_real_workflow.py` | Runs the shell text of `vision-real.yml`'s scoring steps: a crash, a failed check or a cache miss is red (T-0221, T-0455) |
| `test_recog.py` | 28 tests |

Needs Python 3 with `numpy`, `opencv-python` and `Pillow`, and the `tesseract` program with English data
(on Raspberry Pi OS: `sudo apt install tesseract-ocr python3-opencv python3-pil` `[assumed]`, not run on a Pi).

## Commands

Run from the repository root.

```
python3 -m pytest software/recognition                                            # tests, about 10 s
python3 software/recognition/evaluate.py --quick                                  # small run, about 2 min
python3 software/recognition/evaluate.py > software/recognition/RESULTS-synthetic.md        # full run, about 10 min

# the same steps on files, as they would run on real data
python3 software/recognition/cli.py demo-data /tmp/demo --n 200
python3 software/recognition/cli.py build-index --bulk /tmp/demo/bulk.json --images /tmp/demo/images --out /tmp/demo/index.npz
python3 software/recognition/cli.py identify --index /tmp/demo/index.npz /tmp/demo/photos/*.jpg
```

`identify` prints one JSON line per photo: `outcome` (ICD-06: `exact`, `name_only`, `none`), `id`, `name`, `set`, `collector_number`, `confident`,
`name_confident`, `candidates`, `confidence`, `reason`, `hash_distance`, `seconds`.

### Running it on real Scryfall data

This needs a machine that can reach Scryfall. In this project that is the `vision-real` workflow: it runs on any
pull request that touches `software/recognition/`, and by hand from the Actions tab. To refresh `RESULTS.md`,
copy `results-real.md` from the run's `vision-real-results` artifact (or its job summary).

```
python3 software/recognition/real_eval.py sample --out DATA      # 1 API request + the bulk file; writes sample.json
python3 software/recognition/real_eval.py fetch  --data DATA      # images of the sample; skips files already there
python3 software/recognition/real_eval.py annotate --data DATA --out LINES   # promo fields for the sample + a census of every printing
python3 software/recognition/real_eval.py eval   --data DATA --extra LINES   # prints RESULTS.md; --check (as CI runs it) exits 1 if an answer the default rule was certain of is wrong or nothing was scored
python3 software/recognition/real_eval.py camera --data DATA --extra LINES   # prints RESULTS-camera.md, about 10 min on 4 cores; --check (as CI runs it) exits 1 if a certain answer is wrong or nothing was scored
python3 software/recognition/real_eval.py bowed --data DATA --extra LINES    # prints RESULTS-bowed.md; --check also exits 1 if the bow costs more than 3 names in 100
python3 software/recognition/real_eval.py calibration --data DATA --extra LINES    # prints RESULTS-calibration.md; --check exits 1 if sound sets are refused or a card out of place is taken
```

The full-size index is the `vision index` workflow's (`full_index.py`). Started by hand it does nothing to
Scryfall unless told to: `action` = `measure` (the default) checks the newest `index-*` release against its
`index.json` sha256 and measures memory and search; `score` also scores test photos (`photos`, default 1,500), each once more at
1280 and 720 px on its short side (reported, not judged), and is red unless TH-R1a and TH-R1b's CI marks are met; `refresh` hashes only what is new since the last release;
`rebuild-smoke` and `rebuild-full` hash Scryfall's images afresh. **Once a month the schedule runs `refresh` and
releases the result** past the photo gate and the audit gate; by hand, `refresh` and `rebuild-full` release only with
`publish` = true, on `main`, past the same gates. A pull request only measures.

When the monthly run is red, its summary says why. "Sets missing from recog.RENUMBERED_SETS": add them to that list in
`recog.py`, merge, and start `refresh` again with `publish` = true. "Faces to hash, over 10,000" or "hash differently
now": look at what Scryfall changed, then `rebuild-full`. Until then the last release stays in use.

The rules of Scryfall that these commands follow are quoted at the top of `real_eval.py`. In short: image
addresses come from the bulk file, not from the card API; files come from `*.scryfall.io`; everything is cached;
an HTTP 429 stops the download; no image, original or degraded, is stored outside the cache or published.

Things the first real run settled (details in `lanes/vision/findings/T-0058.md`):

- The bulk-data listing no longer carried `download_uri` on 2026-12-04; it listed `jsonl_download_uri`, a
  gzip-compressed file with one card per line. `recog.read_bulk` reads both shapes.
- A double-faced card has no top-level `image_uris`; each entry of `card_faces` has its own. The index holds
  one row per face, both with the card's `id`.

## How it decides

1. **Find the card**: the largest region that differs from the background colour (taken from the photo's
   corners). Two guesses are kept: that region, and that region grown by the border width, in case a black
   border vanished into a black background.
2. **Hash**: each guess is straightened to 488 × 680, both ways up, and reduced to a 256-bit perceptual hash of
   the card inside its border. The nearest reference hash gives the card **name**.
3. **What each printing prints** (`recog.printed_line`, T-0073). Scryfall's `collector_number` and `set` are its
   labels, not always what is on the card: a prerelease card is `pxln 243s` and prints `243/279 XLN`; a card
   from The List is `plst MM3-75` and prints `075/249 MM3`. The rule:
   - *number*: the text after the last `-`, then its first run of digits, leading zeros dropped. No digits, or a
     set whose cards Scryfall numbers afresh (`mb1`, `fmb1`, `mb2`, `cmb1`, `cmb2` `[assumed]`; `ulst`, seen in CI),
     means the printed number is unknown;
   - *set codes it may print*: Scryfall's `set`; the same without a leading `p` when it has four or more
     characters; the text before the `-` in the number. Frames other than 2015 and "future" print no set code
     in the collector line `[assumed]`;
   - *plain*: `promo` false, `promo_types` empty, `variation` false, `set_type` not promo or memorabilia, number
     digits only. Only a plain printing is taken at its word.
   Two printings **provably print different lines** only if their known numbers differ, or the numbers match and
   both are plain with different set codes. Anything unknown is not a difference.
4. **Printing**: the collector line (bottom left) is read with tesseract. Only printings of that name that also
   look like the photo (hash within 24 bits of the best) can be chosen. Characters OCR commonly swaps (O/0, I/1,
   S/5, B/8, Z/2, G/6) are treated as equal in set codes.
5. **Confidence**. The *name* is certain if the hash is close and no other card name is nearly as close. The
   *printing* is certain only if the name is, and either the card has one printing, or the whole line (number
   **and** set code) was read, exactly one look-alike printing prints it, and no other look-alike printing could
   print the same line. Everything else is "not confident": `name_confident` says whether the name stands and
   `candidates` lists the printings it may be, best first. A prerelease card and its ordinary twin therefore
   always come back as two candidates; telling them apart needs the stamp, which nothing here looks at yet.

`Index.decide(evidence, rule=...)` also keeps the old rule (`"legacy"`) and a looser one (`"number"`: a number
without its set code is enough), so `real_eval.py` can score all three on the same photos.

All thresholds are at the top of `recog.py` and are `[assumed]`: they were set on stand-in cards.

## Results in short

**Real card images** (T-0058, decision rule of T-0073; full tables and the run link: `RESULTS.md`). 3,478
reference images of 1,018 card names from Scryfall; test photos are degraded copies of the same scans, not camera
photographs. All figures `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695, 2026-12-04]`.

| Scenario | Name right | Confident, wrong name | Confident, wrong printing | Sent to review | …before T-0073: confident and wrong / review |
| --- | --- | --- | --- | --- | --- |
| Expected conditions, 1,200 photos | 99.8 % | 0 | **0** | 618 (51.5 %) | 110 / 412 (34.3 %) |
| Clean, 400 photos | 100.0 % | 0 | 0 | 217 (54.2 %) | 43 / 141 |
| Harsh conditions, 400 photos | 94.5 % | 0 | 0 | 265 (66.2 %) | 23 / 212 |
| Expected, hash only, no OCR, 400 photos | 99.5 % | 0 | 0 | 192 (48.0 %) | 0 / 192 |
| Expected, matte black background, 400 photos | 93.5 % | 0 | 0 | 254 (63.5 %) | 35 / 180 |

**The confident flag no longer named a wrong printing in this sample, and the price is the review queue: half of
all cards.** Of the 618 reviews at expected conditions, 605 are "name certain, printing one of these"; the true
printing was in the list every time (605 of 605), and the list has 2 entries for 232 and 3 to 5 for 347. The
rule's known weak point is a set that Scryfall renumbers and that is missing from `RENUMBERED_SETS`: the first
run found one (`ulst`). `renumber_audit.py` (T-0101) now looks for the rest in CI and fails the build if one is
missing; its verdicts are in `RESULTS-renumbered.md`. 165 ms per card in this run (94 ms in T-0058's; OCR start-up time on a shared runner),
103 MB with the index loaded, x86-64, not a Pi.


Stand-in cards (T-0017); full tables: `RESULTS-synthetic.md`. 2,000 stand-in printings, 40 % of them reprints sharing art; 1,500 test photos in all.

| Scenario | Name right | Exact printing right | Confident and wrong | Sent to review |
| --- | --- | --- | --- | --- |
| Expected conditions (±4°, ±5 mm, mild blur, glare, noise), 300 photos | 99.3 % | 99.3 % | 0 | 10 |
| Harsh conditions, 300 photos | 93.3 % | 87.0 % | 0 | 89 |
| Expected, hash only, no OCR, 200 photos | 100.0 % | 89.0 % (reprints: 67.2 %) | 0 | 69 |
| Expected, matte black background, 200 photos | 92.0 % | 90.5 % | 0 | 33 |

Speed on an x86-64 cloud machine, **not a Pi**: 157 ms per card on average, of which 127 ms is starting
tesseract (re-run for T-0073). A search of 100,000 reference hashes takes 5 ms and the hashes occupy 3.2 MB. Streaming a 410 MB
bulk-style file took 3.7 s and 63 MB of memory.

## What this does not show

The stand-in results do not show accuracy on real cards or OCR on real print; `RESULTS.md` now does, for scans.
Still not shown by either:

- **Photographs.** The real-image test degrades Scryfall's own scans; a camera photo differs in colour, focus,
  glare, foil and wear (B-001).
- **A full index.** 3,478 images were indexed, of about 101,510 printings; collisions at full size are unmeasured.
- **Camera effects**: lens softness in the corners, real glare on foil, curl, colour cast. The "photos" are
  drawn at half the planned camera resolution, which is the one pessimistic choice.
- **Speed and memory on a Raspberry Pi 4.**
