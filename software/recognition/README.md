# recognition — offline prototype of card identification

Task T-0017. Takes a photo of one card and names the exact printing (a Scryfall card `id`) with a
confident / not-confident flag, or says it found no card. It is the first working shape of the pipeline in
`docs/ARCHITECTURE.md`: card outline → straighten → perceptual hash against a reference library → OCR of the
collector line to tell reprints apart → low confidence goes to review.

**It has never seen a Magic card.** Agent sessions cannot download from Scryfall, so the reference library and
the test photos are stand-in cards drawn by `synth.py`. The code paths for real data exist and are tested on
stand-in files in the real layout; the accuracy figures are for stand-ins only.

| File | What |
| --- | --- |
| `recog.py` | The pipeline: `locate`, `warp`, `hash_card`, `ocr_collector_line`, `Index.identify`, and `read_bulk` (streams a Scryfall bulk file) |
| `synth.py` | Draws stand-in cards and turns them into "camera photos" at three difficulty levels |
| `cli.py` | `demo-data`, `build-index`, `identify` |
| `evaluate.py` | Runs the accuracy and speed scenarios and prints `RESULTS.md` |
| `RESULTS.md` | Generated output of the last full run |
| `test_recog.py` | 11 tests |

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

`identify` prints one JSON line per photo: `id`, `name`, `set`, `collector_number`, `confident`, `confidence`,
`reason`, `hash_distance`, `seconds`.

### Running it on real Scryfall data (not done yet)

On a machine that can reach Scryfall:

1. Download the **Default Cards** bulk file. Its address changes daily and is listed by Scryfall's bulk-data
   endpoint `[verified: https://www.scryfall.com/docs/api/bulk-data, 2026-12-01]`.
2. Put each card's "normal" image (488 × 680 JPG `[verified: https://scryfall.com/docs/api/images, 2026-12-01]`)
   in one folder as `<id>.jpg`. No download script is included: Scryfall's rules for fetching images in bulk
   were not on the pages read, and must be checked first.
3. `cli.py build-index --bulk default-cards.json --images <folder> --out index.npz`
4. `cli.py identify --index index.npz <photos>`

Cards without an image file, or marked `missing` or `placeholder` by Scryfall, are skipped and counted.
Double-faced cards are not handled: where their images sit in the card object was not verified.

## How it decides

1. **Find the card**: the largest region that differs from the background colour (taken from the photo's
   corners). Two guesses are kept: that region, and that region grown by the border width, in case a black
   border vanished into a black background.
2. **Hash**: each guess is straightened to 488 × 680, both ways up, and reduced to a 256-bit perceptual hash of
   the card inside its border. The nearest reference hash gives the card **name**.
3. **Printing**: the collector line (bottom left) is read with tesseract and compared with every printing of
   that name. A printing wins only if its collector number was read and no other printing matches as well.
   Characters OCR commonly swaps (O/0, I/1, S/5, B/8, Z/2, G/6) are treated as equal in set codes.
4. **Confidence**: confident only if the hash is close, no other card name is nearly as close, and either the
   card has one printing or the collector line settled it. Everything else is "not confident" with a best
   guess and a reason, for the review queue.

All thresholds are at the top of `recog.py` and are `[assumed]`: they were set on stand-in cards.

## Results in short

Full tables: `RESULTS.md`. 2,000 stand-in printings, 40 % of them reprints sharing art; 1,500 test photos in all.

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

- **Accuracy on real cards.** Stand-in art is random shapes, so two different cards never look alike; real
  sets have near-identical art (basic lands, alternate frames, showcase versions). Name accuracy here is an
  upper bound.
- **OCR on real print.** The stand-in collector line is clean DejaVu Sans at about 1.4 mm; real cards use a
  different typeface, have set codes and numbers in formats not modelled here (letters, stars, promo marks),
  and old cards have no collector line at all `[assumed]`.
- **Camera effects**: lens softness in the corners, real glare on foil, curl, colour cast. The "photos" are
  drawn at half the planned camera resolution, which is the one pessimistic choice.
- **Speed and memory on a Raspberry Pi 4.**
- **Anything about a real index**: how many of the roughly 100,000 `[assumed]` printings collide at 256 bits.
