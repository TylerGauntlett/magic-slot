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
| `test_recog.py` | 17 tests |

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

`identify` prints one JSON line per photo: `id`, `name`, `set`, `collector_number`, `confident`,
`name_confident`, `candidates`, `confidence`, `reason`, `hash_distance`, `seconds`.

### Running it on real Scryfall data

This needs a machine that can reach Scryfall. In this project that is the `vision-real` workflow: it runs on any
pull request that touches `software/recognition/`, and by hand from the Actions tab. To refresh `RESULTS.md`,
copy `results-real.md` from the run's `vision-real-results` artifact (or its job summary).

```
python3 software/recognition/real_eval.py sample --out DATA      # 1 API request + the bulk file; writes sample.json
python3 software/recognition/real_eval.py fetch  --data DATA      # images of the sample; skips files already there
python3 software/recognition/real_eval.py annotate --data DATA --out LINES   # promo fields for the sample + a census of every printing
python3 software/recognition/real_eval.py eval   --data DATA --extra LINES   # prints RESULTS.md
```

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

**Real card images** (T-0058; full tables and the run link: `RESULTS.md`). 3,478 reference images of 1,018 card
names from Scryfall; test photos are degraded copies of the same scans, not camera photographs.

| Scenario | Name right | Exact printing right | Confident, wrong name | Confident, wrong printing | Sent to review |
| --- | --- | --- | --- | --- | --- |
| Expected conditions, 1,200 photos | 99.8 % | 88.2 % | 0 | **110** | 412 |
| Harsh conditions, 400 photos | 94.5 % | 80.8 % | 0 | 23 | 212 |
| Expected, hash only, no OCR, 400 photos | 99.5 % | 90.0 % | 0 | 0 | 192 |
| Expected, matte black background, 400 photos | 93.5 % | 80.0 % | 0 | 35 | 180 |

**The confident flag cannot be trusted for the printing yet.** 201 of the 211 confident-and-wrong results name a
printing with the same printed collector number as the true one: promo, prerelease and "The List" versions print
the ordinary card's number and set code. The card *name* was never confidently wrong. 94 ms per card and 102 MB
with the index loaded, on an x86-64 CI runner, not a Pi.


Stand-in cards (T-0017); full tables: `RESULTS-synthetic.md`. 2,000 stand-in printings, 40 % of them reprints sharing art; 1,500 test photos in all.

| Scenario | Name right | Exact printing right | Confident and wrong | Sent to review |
| --- | --- | --- | --- | --- |
| Expected conditions (±4°, ±5 mm, mild blur, glare, noise), 300 photos | 99.3 % | 99.3 % | 0 | 2 |
| Harsh conditions, 300 photos | 93.3 % | 87.7 % | 0 | 73 |
| Expected, hash only, no OCR, 200 photos | 100.0 % | 89.0 % (reprints: 67.2 %) | 0 | 69 |
| Expected, matte black background, 200 photos | 92.0 % | 90.5 % | 0 | 29 |

Speed on an x86-64 cloud machine, **not a Pi**: 149 ms per card on average, of which 123 ms is starting
tesseract. A search of 100,000 reference hashes takes 5 ms and the hashes occupy 3.2 MB. Streaming a 410 MB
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
