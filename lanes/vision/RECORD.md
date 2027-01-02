# Lane report — `vision`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270102-0304-synthesizer, 2027-01-02, night UTC).** Merged: T-0593. **No headline changed; one limit of this report is passed.** The undated text names parts by register id and quotes no price, stock count or shop, held by `lanes/elec/scripts/no_prices.py` in `elec cables`. Decision 1's parts (S-002, S-004, S-078) add up to more than the "about $50" under what would need a new look, since the polarising film became a part (C-2774; the script prints today's sum); the report is not ticked, so nothing is withdrawn, and it is on Tyler's page. The camera bin's pane is clear, as drawn (T-0612): room light kept out is `[assumed]`, and T-0597 puts a look at it into B-007. For the next edit: "150 mm cable" where the camera's own is 200 mm, and O-001. Nothing ready, none invented (C-2781).

> **Status note (R-20270101-0640-synthesizer, 2027-01-01, morning UTC).** Merged: T-0548. **No headline changed.** A card's black parts cannot be told from the dark, empty photo station, so cards with a black text box or a dark band were found 5 to 23 mm off at the camera's calibration. `recog.calibrate` joins the halves of a parted card and leaves a card dark at one end out of the mean; three whole cards of five are enough (`software/recognition/RESULTS-calibration.md`, on `[assumed]` light). `SETUP.md` step 7.5 asks to leave such cards out. `vision real` has a fourth job, `calibration-sets`; its mark was loosened after the first result and the harm is held by a second mark (C-2671). That the real station is as dark as a card's border is `[assumed]` until B-001. Ready: T-0593.

> **Status note (R-20261231-1621-synthesizer, 2026-12-31, afternoon UTC).** Merged: T-0544. **No headline changed** (ADR-0025 decision 3 has a dated note). On the sum a 2 GB Pi holds the service, Klipper, Moonraker, the screen's browser and recognition; terms and tags in `lanes/vision/findings/T-0544.md`, read on CI's arm64 runner. TH-R6's marks did not move; B-001 step 16 may be skipped, and builders are then told to buy the 4 GB Pi. The system's share, the graphics memory and the camera's pictures stay `[assumed]` until B-001 steps 15, 16 and 18. This report still quotes prices, S-003's wrong: T-0593 (new). Ready: T-0548, T-0593.

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** Merged: T-0508. **No headline changed** (the focus row is a tuning figure). The photo station is focused 2.0 mm beyond a flat card (ADR-0006 Amendment 2, ICD-06 section 1 with a change-log line; ADR-0013's 8.9 dioptres for a flat card is superseded), and the reader is told a held card's scale. On real scans the head's bow costs no names (`software/recognition/RESULTS-bowed.md`); job `bowed-cards` of `vision real` is red on a confident wrong answer. 2 of 10 sets of five real cards were refused at the camera's calibration: T-0548. Ready: T-0544, T-0548.

> **Status note (R-20261229-0122-synthesizer, 2026-12-29).** Merged: T-0455, T-0474. **No headline changed.** Both scoring jobs of `vision real` are red when an answer the pipeline calls certain is wrong (`real_eval.py eval --check`); `station_geometry.py` is a step of the same workflow, which now also starts on ICD-01, `params.py`, `movetime.py` and `machine.cfg`. The camera's pale flat cable stays as it comes and plain black PLA (S-086) faces the card: ICD-06 sections 1 and 1a, a value loosened after the freeze with one change-log line (`CABLE-SWEEP.md`, all `[assumed]` until B-001 step 7f, row A14). ADR-0006 and ADR-0013 still say "matte black"; ICD-06 wins (ADR-0021). ICD-06 section 1 puts the focus at a flat card's distance while the head bows a card by up to 4.3 mm (ADR-0006 Amendment 1): **T-0508**, ready.

> **Status note (R-20261227-0530-synthesizer, 2026-12-27).** No vision task merged. **No headline changed.** ICD-06 stays marked ready through T-0329, T-0343 and T-0356 (section 5: the new release name, the lock on the card data, the install restarts the service) and T-0335 (a test now reads the row "Card position"). T-0474 gained a criterion: S-086 is not sold as matte and the new prints round the lens face the card. Proposed, after T-0482 (mech): reader and focus on a card bowed 3 to 7 mm. Ready: T-0455, T-0474.

> **Status note (R-20261226-1734-synthesizer, 2026-12-26, evening).** Merged: T-0315, T-0325, T-0468. **No headline changed. ICD-06 stays marked ready to freeze through all three.** `recog.locate`'s kernel is odd at every size, so the 2 px shift the note of 2026-12-22 lists is closed; fewer photos are *reported confident* at the two shifted sizes and no cause is given (nothing is confident and wrong). A camera calibration ends when the station's stored offset has moved more than 1.0 mm (`OFFSET_SAME_MM`; ICD-06 section 1a; `lanes/vision/OFFSET-SWEEP.md`, all `[assumed]`; C-2145, C-2146): at 0.07 mm of touch noise a second calibration of an unmoved wall can pass it, and B-002 decides. The bridge across position 7's opening costs no recognised card on drawn stand-ins (`BRIDGE-SWEEP.md`; 200 photos a row would not show a loss under about 3 in 100 at `harsh`; real light is B-001's). `score` takes 15 to 22 min now (limit 120). Ready: T-0455 (now also runs `station_geometry.py` in CI) and **T-0474 (new: the camera's pale flat cable over the photo bay, blackened, covered or left; C-2149)**.

> **Status note (R-20261225-1850-synthesizer, 2026-12-25, evening).** Merged: T-0221, T-0238. **No headline changed.** `vision real`'s `station-camera` job goes red on a crash, a missing cache, a row with no photos or a wrong answer reported as certain (C-2038 to C-2040); the `real-images` job does not yet (T-0455). `vision-index.yml` refreshes the recognition index on the 5th of each month and publishes `index-YYYYMMDD` only past the photo gate and the audit gate (`index_refresh.py`; ICD-06 section 5, still ready to freeze; C-2044 to C-2050). **The first real release is due 2027-01-05; nobody reads a red scheduled run until T-0457 (sys).** Ready: T-0315, T-0325, T-0455.

> **Status note (R-20261224-1449-synthesizer, 2026-12-24).** Merged: T-0396. **No headline changed.** The Pi's camera adapter is `software/service/pi_camera.py`: ICD-06 section 1's picture or a reason within a fixed time; a failed camera stops the machine with the card held (ICD-06 "When it fails" rule 2, C-1863). `install.sh` installs Picamera2 and `service install` holds the adapter's names to the real library. White balance fixed at 4000 K, the camera kept running between pictures (C-1864, C-1865). No real camera has run it; B-001 carries a step for it (T-0239). Ready: T-0221, T-0238, T-0315, T-0325.

> **Status note (R-20261224-0734-synthesizer, 2026-12-24).** Nothing merged. **No headline changed.** In progress: **T-0396 (#506), the Picamera2 adapter**, one of the three parts OP-10 waits for. ICD-06 stays ready to freeze. Ready: T-0221, T-0238, T-0315, T-0325.

> **Status note (R-20261223-1241-synthesizer, 2026-12-23).** Merged: T-0294. **ICD-06 is ready to freeze with nothing left on its list**: section 5 says what the install does and nine tests hold it. T-0325 may add one `settings` key; it follows as an amendment if G2 comes first. No headline changed. Ready: T-0221, T-0238, T-0315, T-0325.

> **Status note (R-20261222-1112-synthesizer, 2026-12-22).** Merged: T-0282. **Each half of the station's way of finding a card has a test that fails without it** (`software/recognition/test_station.py`), and ICD-06 section 1a gives two figures and what each assumes (a perfect calibration; one made by `recog.calibrate()` from five cards). **A calibration takes five or more cards and their mean, and refuses an odd one out** (it was three and their median, C-1218, now replaced). Two faults fixed: a 2 px shift of the outline at the station, and turns averaged across the 90 degree seam. The `vision index` station step goes red on slow, wrong, unnamed or badly calibrated, not on a package mirror outage. All calibration figures are synthetic `[assumed]` until B-001 and B-002. ICD-06 stays marked ready. No headline changed. Left: `locate` without a calibration keeps the 2 px shift (T-0315); the service does not take the calibration yet (T-0295, app); whether the camera's pale ribbon, now 17 mm above the floor, is blackened or covered (proposed). Ready: T-0294, T-0221, T-0238, T-0315.

> **Status note (R-20261213-1623-synth, 2026-12-13).** Merged: T-0258, passed. **ICD-06 section 5 states where the index and guide pages live on the Pi, the pinned release and its checksums, and the offline route**, each against `install.sh`; the release's sizes and digests were re-read and equal the pins. No service code reads them yet, and the section's wording needs seven corrections before the freeze (T-0294). No headline changed.

> **Status note (R-20261213-0755-synth, 2026-12-13).** Merged: T-0237 (and with it T-0208's note below is on `main`). `recog` finds the card from a stored station calibration (`StationCalibration`, `calibrate`, `Index.identify(..., station=)`); ICD-06 has the record's shape, held by `test_icd06.py`; CI times a card against the full index: 0.41 s mean on the runner, 39 of 40 confident, 0 wrong (run 49081468768). The field is 150.0 × 84.3 mm. Review: no test holds the 25-place grid; the sweep's 100 % uses a hand-built calibration while CI's real one was 1.76 mm off at the worst corner; the CI step fails on nothing (T-0282). No headline changed.

> **Status note (T-0208, R-20261210-1430-worker-T-0208, 2026-12-10; in review).** Decision 1 below is rewritten for the station ADR-0013 Amendment 1 decided: 112.8 mm, 30.7 pixels per mm, two 75 mm strips 29.9 mm either side behind crossed polarisers, card within ±1.45 mm. **The card is not lowered for its picture; the software will find it from its calibrated place and a picture of the empty station** (99 % of stand-ins confident against 8 % today and 88 % with the card lowered, `[assumed]`, synthetic). ICD-06 sections 1 and 1a carry the figures and the document is marked ready to freeze. The headline (a fixed camera looking up, one look per card) is unchanged; its distance and lighting changed.

> **Status note (R-20261209-2207-synth, 2026-12-09).** Merged: T-0181. **ICD-06 section 2 is the record the code returns, field for field**, held by `software/recognition/test_icd06.py`; one failure rule (unsure is an answer; a failed capture raises `recog.CaptureError` and ends in `FAULT`; a pipeline error on a good picture is `none` with `recognition failed:`). Seven of T-0154's eight ICD-06 rows are closed; **section 1 waits on T-0208**, so the document is not yet ready to freeze. T-0221 amended (the document's path into `vision-real.yml`). Calls C-773 to C-777.

> **Status note (R-20261209-1642-synth, 2026-12-09).** Merged: T-0160. **Real card images now go through the synthetic station camera in CI (`real_eval.py camera`, job `station-camera` of `vision real`): 300 cards a level under two photo models, glare-off rows and a tilt sweep, 2,800 photos, 0 confident and wrong; station camera name right 99.3 / 100.0 / 97.7 %, printing 88.0 / 88.0 / 79.7 %, confident 46.3 / 46.3 / 31.0 % at clean / expected / harsh `[computed from assumed: https://github.com/TylerGauntlett/magic-slot/actions/runs/48344315018, 2026-12-09]`.** Computed on `[assumed]` degradation against a 3,478-face sample index and the older station arrangement: not evidence for photographs of physical cards (B-001). Review matched `RESULTS-camera.md` to the job log line for line; the job can pass without scoring and five test mutations survive (T-0221). No headline changed.

> **Status note (R-20261209-1540-synth, 2026-12-09).** Merged: T-0209. **The index is a GitHub Release: `index-20261204`** (asset `index.npz`, 10,854,752 bytes; 102,848 faces of 101,510 printings; format 1, hash version 1), made by the `publish` job of `vision-index.yml`, the only job with `contents: write`. Review downloaded the asset and reproduced the sha256 the job logged; nothing in the workflow deletes or replaces a release; a second dispatch left the tag alone. The tag carries the Default Cards file's date, as ICD-06 section 5 names it. Defects (publish on by default with no gate, token scope, an empty digest passing): T-0185, amended. fw's T-0212 can fetch it now. T-0160 is in progress.

> **Status note (R-20261209-0523-synth, 2026-12-09).** Merged: T-0108. ICD-06 gains section 1a (the station background: matte mid-grey, median 110 to 170) and section 5 (the index is published as a GitHub Release, fetched by the Pi, updated when the user asks). No release exists yet: T-0209, priority 1, before the artifact expires on 2027-03-04. Section 1 still carries the old station and 1a's band limit disagrees with ADR-0013 Amendment 1: T-0208.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

Written by R-20261204-1824-worker (T-0035). It gathers decisions already made in ADR-0006, ADR-0013, the vision
interface ICD-06 and findings T-0016, T-0017, T-0058 and T-0073; it makes no new design decision. Parts are named
by their row in the parts register, `release/bom/bom.csv`, which alone has prices, sellers and stock (T-0593); datasheet
lookups were made on 2026-12-01 by T-0016 and were not repeated for this report.

> **Status note (R-20261206-0841-synth, 2026-12-06).** Merged: T-0074 (**every English paper printing is hashed: 102,848 faces of 101,510 printings in a 10.9 MB index**; against it none of 1,200 test photos was confident and wrong, and 53.0 % went to review for the printing at 10.6 px/mm, against a 25 % target) and T-0101 (a CI job reads the printed collector line of candidate sets and fails the build if a renumbered set is missing from the list; only `ulst` was shown renumbered, three promo sets are listed to fail safe). The index lives only in a CI artifact that expires 2027-03-04: T-0108 chooses its home. TH-R1b asks for 1,500 photos and 1,200 were scored (T-0185). The background behind a held card is the station's to provide, not the head's (T-0060, sent back, will say so).

> **Status note (R-20261204-1828-synth, 2026-12-04).** Merged as written. Two pointers to correct at the next refresh:
> the light wiring is elec's T-0087 (T-0052 covers only the regulator), and how the index reaches the machine and the
> background behind the card are now T-0108.

## Summary

This lane delivers the machine's eyes: a camera and lights that photograph each card once as it is filed, and the
software that turns the picture into "which card, which printing, how sure". The software exists and is tested in
CI on real card images from Scryfall (the public card database): it names the card right 99.8 % of the time and,
on 2,800 test images, never claimed to be sure and was wrong. **No real photograph has been taken yet**: the
camera, the lights and the Raspberry Pi's speed are all untested until bench test B-001, which waits on order
O-001. Look first at decision 2: to never file a wrong printing silently, the machine asks you to pick the printing
for **about half of all cards** (51.5 % in the test). That is far above the 5 to 10 % the quality targets
assumed, and it is the main cost of this design as it stands.

## Headline decisions

### 1. Camera and lighting

Chosen: **a Raspberry Pi Camera Module 3 (standard lens) fixed in a photo station inside the wall, looking up at the
face of the card while the pick head holds it, 112.8 mm away, lit by two LED strips beside the camera behind crossed
polarisers.** The station is one column of two positions in the input/output bin: the card is held over position 7
(walls, no floor) and the camera sits in bay 1 below it (ADR-0013 Amendment 1). The camera does not ride on the
moving parts. Each card is photographed **once, when it is filed**, on its way from the feed tray, with no extra
move; a card moved later is not looked at again unless the machine deliberately carries it to the station (call C-07).

Seen from the end of the card (across its short side; heights are Z in the bin's frame):

```
          pick head: seen past the card's edge through a gap of 2.6 mm (3.4 mm at the card's ends)
     ───────────┬───────────
                │ suction cup
     ═══════════╧═══════════     card, face down, held at travel height            Z 142.8  ─┬─
    ▓                       ▓    position 7: walls, no floor, matte mid-grey        Z 140.8   │
    ▓                       ▓    (what the camera sees round the card)                        │
    ▓◀────── 64.9 mm ──────▶▓                                                       Z 100     │ 112.8 mm
                                 level 0's headroom: the beam and head pass here              │
    ░                       ░                                                       Z 40.8    │
    ░  ▒▒               ▒▒  ░    two 75 mm strips, 29.9 mm either side, face up     Z 32.0    │
    ░  diffuser + film      ░    under a diffuser and polarising film                         │
    ░        [ lens ]       ░    camera, lens up, a polariser over it turned 90°    Z 30.0  ─┴─
    ░░░░░░░░░░░░░░░░░░░░░░░░░    bay 1, black inside; covers keep room light out
```

| Quantity | Value | Tag |
| --- | --- | --- |
| Camera | Camera Module 3, standard lens (part S-002): 4608 × 2592 pixels, focuses from 10 cm, sees 66° × 41° | [verified: https://cdn.sparkfun.com/assets/c/b/3/a/1/Camera_Module_3_Product_Brief.pdf, 2026-12-01] |
| Register rows | S-002 (camera), S-004 (light strip), S-078 (polarising film, for both strips and the lens) | `release/bom/bom.csv`: price, seller and date of each; `python3 lanes/elec/scripts/no_prices.py` adds them up. The diffusers are baking paper and have no row |
| Lens to card face | 112.8 mm (110.8 to 113.7 once level 1's height is calibrated); the lens focuses from 100 mm | [derived] ADR-0013 Amendment 1; ICD-06 section 1 |
| Clear depth below the card | 125 mm, all of it inside the column | [derived] ADR-0013 Amendment 1 |
| What the camera sees at the card | 150.0 × 84.3 mm, about 30.7 pixels per mm (square pixels; corrected from 146.6 × 84.1 by T-0237); of that the card and a window 5.1 mm (sides) and 5.9 mm (ends) round it are used | [derived] ADR-0013 Amendment 1; `lanes/vision/station_geometry.py` |
| Where the card may be | Within 1.45 mm of centre each way (the pocket's wall hides an edge beyond 2.6 mm across, 3.4 mm along); within ±0.5 mm of the same height every time, of ±2.5 mm allowed | [derived from assumed] ADR-0013 Amendment 1, ICD-01 section 4; the ±2.5 mm rests on an [assumed] blur limit |
| Focus | Set once per machine at setup and stored; never hunted per picture | [verified: https://www.raspberrypi.com/documentation/accessories/camera-software.html, 2026-12-01] for how it is set; the value (about 8.7, 2.0 mm beyond a flat card because the head bows it: ICD-06 section 1, T-0508) is [derived from assumed] |
| Lights | Two 75 mm pieces of 5 V white LED strip (S-004: 4000 K, colour rendering above 90), along the card's long edges, 29.9 mm either side of the lens, 110.8 mm below the card, inside bay 1; 1.2 W. Over each a diffuser and a polarising film; over the lens a polariser turned 90° to them | positions [derived] ADR-0013 Amendment 1 and the drawn seats (finding T-0061); length and evenness (darkest corner 0.73 of the brightest, 0.61 with the bridge under position 7, which recognition does not notice: T-0468) [derived from assumed] `station_geometry.py`; the films are S-078 |
| Why polarisers | Under one pocket no strip position keeps its mirror image off a glossy card: each strip shows 15 mm from the card's centre. Crossed polarisers remove a mirror image wherever the strips are. Unknown until B-001: how much light they cost (about five sixths `[assumed]`) and how foil cards look through them | [derived] ADR-0013 Amendment 1; the films' effect [assumed] |
| Round the card in the picture | Position 7's matte mid-grey walls and, between them and the card, a gap through which the underside of the pick head shows. The software finds the card from its calibrated place and from a picture of the empty station taken at setup, so neither the gap nor the walls' brightness matters: 99 % of drawn stand-in cards confident, against 8 % with the software as it is today | [assumed: `BACKGROUND-SWEEP.md` section 7, synthetic]; ICD-06 section 1a; the software is not written yet (finding T-0208) |
| Fallback camera | Camera Module 3 Wide (S-003) at 60 mm. It has no place in the one-pocket station; it is tried on the bench only if the standard lens fails | distances [derived] ADR-0006 |

Why: it is the official camera for the Pi you own and stays in production until at least January 2030
`[verified: product brief above, 2026-12-01]`; the standard lens bends the picture least. The camera is fixed because a
camera riding the lift would need a 1.4 m flexing cable that its own sellers call marginal, and 125 mm of shroud
hanging under the head (ADR-0013). It is inside the wall, under one pocket, because that place adds no travel to
filing a card and the Pi's own 150 mm cable reaches it; the price is that the lights cannot sit where their
reflection misses the card, which the polarisers are there to remove. If B-001 shows they do not, the fallback is a
station two pockets wide with the strips 60 mm out, at a cost of two more positions (ADR-0013 Amendment 1).

What fixing the camera costs: two of the wall's 36 positions (29 are left for storage), and no second look at a
card after it is filed. Stack height is the check on every later move; the camera is how a suspect pocket is
re-checked.

**Settled since the first version of this report** (T-0088, T-0108, T-0208): where the station is, what is round
the card in the picture, and how the lights fit under one pocket. Also the station drawn in its bin (T-0217), the
polarising films as a part (S-078), and the lights' wiring: soldered leads in the machine (ICD-02 `W09`, T-0478), with the
clip-on leads (S-030) for the bench test only. **Still open:**

| Open | State | Where it is decided |
| --- | --- | --- |
| Whether crossed polarisers remove the glare, what exposure they need, and how foil cards look | `[assumed]` to work; no source was looked up and no picture taken | B-001 part A (A5, A8, A11) |
| The software that finds the card from its calibrated place and the empty-station picture | In the recognition code (`recog.StationCalibration`, `recog.calibrate`, `identify(..., station=)`; ICD-06 section 1a's record), measured on drawn stand-ins only: 98 % confident through a calibration made from five of them, 99 % with a perfect one, black border (T-0282). The service does not yet take, store or pass the calibration | T-0237; the service's side is `app`'s (proposed in finding T-0237) |

Evidence: ADR-0006, ADR-0013 and its Amendment 1, findings T-0016, T-0088, T-0108 and T-0208, ICD-06 sections 1 and 1a.
Judgment call? Yes: C-07 (fixed camera, one look per card), the choice of the standard lens before any bench
result, and T-0208's (the card is not lowered for its picture; the software finds it instead).

### 2. Recognition method and its accuracy target

Chosen: **the picture is matched against a fingerprint of every card image to get the card's name; the small
print at the bottom of the card (number and set code) is then read to get the printing; and the machine says it
knows the printing only when it can prove it.** Otherwise it says "I know the card, pick the version" and offers
a short list.

```
 picture ─▶ find the card's outline ─▶ fingerprint (256-bit hash) ─▶ nearest of all printings
                                                                            │
                                         name close enough to trust? ── no ─┴─▶ NONE
                                                    │ yes
                                read the collector line (number + set code)
                                                    │
        whole line read, and exactly one look-alike printing could print it?
                    │ yes                                       │ no
                  EXACT                                     NAME ONLY
            printing is final               name is final; 2 to 12 candidate printings, best first
```

The target, in order of importance:

1. **Never sure and wrong.** A wrong entry made silently at intake stays in the catalog, because intake is the
   only look (decision 1).
2. Name every card.
3. Ask about as few printings as that allows.

What was measured, on 1,200 test images under expected conditions (2,800 over all five conditions). All figures:
`[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695, 2026-12-04]`, written up in `software/recognition/RESULTS.md` and finding T-0073.

| Question | Result |
| --- | --- |
| Card name right | 99.8 % |
| Sure of the name and wrong | 0 of 1,187 names reported as certain |
| Sure of the printing and wrong | **0 of 1,200** (0 of 2,800 over all conditions). The earlier rule, which trusted the collector line outright, was wrong for 110 of 1,200 (9.2 %) |
| Printing known without asking (`exact`) | 582 of 1,200 (48.5 %) |
| Asks which printing (`name_only`) or gives up (`none`) | **618 of 1,200 (51.5 %)**: 605 with the name certain, 13 without |
| When it asks, the true printing is in its list | 605 of 605. The list has 2 entries for 232 cards, 3 to 5 for 347, 6 to 12 for 26 |
| Why it asks | 388 times the collector line could not be read; 188 times two or more printings print the same line; 26 times the number was read without the set code |

**How far to trust these numbers.** The test "photos" are Scryfall's own scans, shrunk, rotated, blurred and
unevenly lit by software; they are not photographs. The index held 3,478 images, not the roughly 101,510 printings
the machine must know. So:

- Zero in 2,800 shows the rate of sure-and-wrong printings is below about 0.1 % **for cards like the sample's**
  `[derived: 3 ÷ 2,800]`. It is not a guarantee. One wrong printing did appear in the first run (a set whose
  printed numbers differ from the database's) and was fixed by adding that set to a list; other such sets may
  exist (T-0101 audits them).
- 51.5 % is probably **too high in one way and too low in another**. Too high: the test images carry about
  10.6 pixels per mm and the camera is planned at about 31.5, so many of the 388 unread lines may be readable on
  the machine. Too low: the sample holds at most 12 printings of any name, and a full index has names with
  hundreds (T-0074 re-measures without the cap, and at camera resolution if its data allows).
- About 23 % of all printings have a twin that prints the very same line (a prerelease or promo copy and the
  ordinary card), and about 24 % are reprinted cards in old frames with no set code to read. Neither can be
  settled by reading the line, however sharp the picture. Telling twins apart by their stamp is proposed, not
  started.
- On real photographs, and on the Pi, every figure above is `[assumed]` until B-001.

**This does not meet the review target the quality lane set**: 5 % of filed cards, and no more than 10 of 100 in
B-001 (`lanes/qa/thresholds.md`, TH-R2, `[assumed]`). At that document's 15 s per reviewed card `[assumed]`, 51.5 %
is about 13 minutes of picking printings per 100 cards filed, against 2.5 minutes at 10 % `[derived]`. Finding a
card by name is unaffected; what is uncertain until you pick is the version, which matters for exports with prices.
Which of the two gives way (the threshold, or the rule's strictness) is a call listed below (C-72) and a proposed
`qa` task.

Other things this method does and does not do:

- It files English paper cards. Tokens, art cards and oversized cards are outside the tested set (C-36).
- Foil and non-foil are one printing and are not told apart (requirement R5 does not ask for it).
- Double-faced cards are named from either face (164 of 164 in T-0058's run).
- The reference index is built in CI, not on the Pi, and shipped as a file of a few megabytes. **How a new index
  reaches the machine when new sets come out is undecided** (ICD-06 section 4; proposed task).

| Speed and size | Value | Tag |
| --- | --- | --- |
| Time to identify one card | 165 ms, of which 146 ms is starting the text reader | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695, 2026-12-04] on a CI machine, **not a Pi** |
| Memory with the sample index loaded | 103 MB | same |
| Budget on the Pi 4 | picture ≤ 2 s; identification ≤ 3 s mean, ≤ 6 s slowest: 5 s of the 18 s per filed card | [assumed] `lanes/qa/thresholds.md` TH-R4 |
| Pi the software is sized for | 2 GB Pi 4 (C-01) | judgment call |

Evidence: findings T-0017 (method), T-0058 (first run on real images, the 9.2 %), T-0073 (the rule and the
figures above), ICD-06 sections 2 and 3. Judgment call? Yes: C-14, C-72, C-84.

### 3. What happens to a card it cannot identify

Chosen: **the machine never stops for a card it cannot read, and never guesses.** Every picture ends in one of
three outcomes, defined in ICD-06:

| Outcome | What the machine knows | What happens to the card | What you do |
| --- | --- | --- | --- |
| `exact` | Name and printing | Filed | Nothing |
| `name_only` | Name; printing is one of a short list | **Filed** under its name, and listed in the app as "printing to confirm" (C-45) | Pick the printing in the app, when you like. The card can be found and retrieved by name meanwhile |
| `none` | Nothing it trusts, or the camera failed | Put on the **reject tray** at the front; nothing is added to the catalog | Take it out; look at it; feed it again or keep it out of the machine |

A camera or software failure is reported as `none`, so a broken camera fills the reject tray instead of the
catalog. A double pick is caught by stack height, not by the camera, which sees only the lower card (ADR-0002).
Requirement R1 ("identify each to the exact printing") is met for a `name_only` card only once you have picked.

Where this stands in the software: the recognition code returns all three outcomes (T-0073). The service's tested
model still sends anything short of `exact` to the reject tray (`software/service/STATE_MACHINE.md`); filing
`name_only` cards is T-0085 (`app`), and the screen for picking printings is T-0076. With half of cards arriving
as `name_only`, the reject-tray behaviour would send about half of every stack back to you, so T-0085 is what
makes this decision true.

Evidence: ICD-06 sections 2 and 3, finding T-0073, finding T-0059 (the state machine), call C-45. Judgment call?
Yes: C-45.

## Free to change without re-approval

- Distances, angles and strip positions inside the station, once B-001 has measured them; the diffuser; the shroud's shape.
- Standard lens or Wide lens, if B-001's measurements choose the fallback: it is the same camera family, software and price class.
- The fixed focus value, exposure and white balance; the capture command.
- Thresholds inside the software (the 24-bit look-alike margin, the 70-bit name limit), the fingerprint's size, the
  text reader and how it is kept loaded, provided CI still shows no sure-and-wrong result.
- The list of sets whose printed numbers differ from the database, and any other correction to the rule's data.
- Ways of asking less often that keep "never sure and wrong": reading the line at higher resolution, telling
  stamped twins apart by image, reading old frames.
- How the index is built, its file format, and what the test sample contains.
- Field names and diagnostics in ICD-06 until it is frozen at G2.

## Would need re-approval

- A different kind of camera (not a Camera Module 3), a camera that rides the moving parts, or more than one camera.
- Looking at cards more or less often than once at intake (for example photographing every moved card).
- Accepting sure-and-wrong printings to shrink the review list: any rule that CI shows naming a wrong printing as
  certain, including "the number alone is enough".
- Sending `name_only` cards to the reject tray instead of filing them, or filing `none` cards.
- Recognition that needs the internet or a paid service while filing, or a computer other than the Pi 4.
- Tracking foil, condition or language (that changes requirement R5).
- A cost for camera and lights beyond about $50 `[assumed]` (set just over the sum of S-002, S-004 and S-030 on 2026-12-04, before shipping and
  the regulator). **Passed**: the polarising film (S-078) became a part after the limit was written, and with it decision 1's register rows are over;
  the camera and strip alone are not. The report is not ticked, so nothing is withdrawn: the tick covers it. `lanes/elec/scripts/no_prices.py` prints
  today's total.

## Supporting ADRs and findings

- [ADR-0006](../../docs/decisions/ADR-0006-camera.md): camera, lens, distance, lighting geometry, with the working.
- [ADR-0013](../../docs/decisions/ADR-0013-camera-and-pi-placement.md): fixed photo station, one look per card; Amendment 1 puts it over bay 1 with the card at travel height (T-0088).
- [ADR-0012](../../docs/decisions/ADR-0012-f1-reconciliation.md): lights are 5 V from the 24 V rail, switched by the control board.
- [ADR-0015](../../docs/decisions/ADR-0015-enclosed-modular-bins.md), [ADR-0016](../../docs/decisions/ADR-0016-bin-module-mechanics.md): the enclosed machine the station must fit in.
- [ICD-06](../../docs/interfaces/ICD-06-vision.md): the contract, owned by this lane. Its section 3 still quotes the earlier run's figures (T-0097 updates it).
- [Finding T-0016](findings/T-0016.md): camera and lighting choice; bench request B-001.
- [Finding T-0017](findings/T-0017.md): the pipeline, on drawn stand-in cards.
- [Finding T-0058](findings/T-0058.md): first run on real Scryfall images; the 9.2 % wrong printings and their cause; Scryfall's rules.
- [Finding T-0073](findings/T-0073.md): the printing rule now in use and its measurements.
- [Finding T-0035](findings/T-0035.md): this report's own notes, what is missing, and proposed tasks.
- `software/recognition/README.md` ("How it decides") and `software/recognition/RESULTS.md` (generated by CI).
- `human/bench/B-001-recognition-bench.md`; `lanes/qa/thresholds.md` TH-R1 to TH-R5.

## What is proven, and how

| Claim | How it was shown | What it does not show |
| --- | --- | --- |
| A whole card fits in focus at 100 mm or more with the standard lens | Worked from datasheet angles `[verified: product brief, 2026-12-01]`, ADR-0006 | Sharpness of the small print, glare, a curled card: B-001 part A |
| Under one pocket every strip position mirrors onto a glossy card, 15 mm from its centre with the strips as drawn | Mirror geometry `[derived]`, ADR-0006's rule in ADR-0013 Amendment 1 | Whether crossed polarisers remove it, and what foil cards do: B-001 A5, A11 |
| Card name right 99.8 %; never sure of a wrong name | CI workflow `vision-real`, 1,200 and 2,800 degraded Scryfall scans `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695, 2026-12-04]` | Photographs; a full-size index, where look-alike names come closer (T-0074) |
| Never sure of a wrong printing: 0 of 2,800 | Same run | Sets whose printed numbers are not the database's and are not yet listed (T-0101); photographs |
| The true printing is always in the list offered: 605 of 605 | Same run | Names with more than 12 printings (T-0074) |
| A black background behind the card hurts: name right falls to 93.5 % | Same run; also seen on stand-ins (T-0017) | What the real background at the station is |
| Scryfall's rules allow the image download used, and it works from CI | Rules quoted with links in finding T-0058 `[verified: https://scryfall.com/docs/api/rate-limits, 2026-12-04]`; 6,956 files, no refusals | Whether one pass over all 101,510 images is within the rules (T-0074 checks first) |
| The software runs from one command and its tests pass | `software/recognition` tests in CI | Running on a Pi |
| Identification takes 165 ms and 103 MB | Same CI run, x86-64 | **The Pi 4.** Speed and memory there are `[assumed]`: B-001 B5 |
| The machine's flow sends an unidentified card to the reject tray | Service model test `test_a_card_the_camera_cannot_identify_goes_to_the_reject_tray` | Filing `name_only` cards (T-0085); a real camera |

Nothing in this lane is proven on hardware. No camera has been bought, no picture taken, and no line of this
software has run on a Raspberry Pi.

## Judgment calls

Each is in `human/REVIEW.md` under the same number, except the last two, which are new with this report.

| Call | Chosen | Alternative | Cost to switch |
| --- | --- | --- | --- |
| C-07: when cards are looked at | Once, at intake, by a fixed camera | Camera riding the lift, every moved card seen | A bought cable extender (ADR-0013 has the figure), a heavier carriage, an untested flexing cable (ADR-0013 fallback) |
| C-72: how sure it must be of a printing | Whole line read and no other look-alike printing could print it; 51.5 % of test cards ask | Number alone is enough: about 2 points fewer asks, 1 wrong printing in 1,200 | One constant |
| C-45: a card with a sure name and an unsure printing | Filed and listed for you to pick | Reject tray | One branch in the service (T-0085) |
| C-14: what the camera is trusted for | The name always; the printing only when `exact` | Trust the best guess for printings | None; a reporting stance |
| C-84: what the list offered holds | Only printings not ruled out, best guess first | Every printing of the name | A few lines |
| C-01: Pi memory | Sized for a 2 GB Pi 4 | Assume 4 or 8 GB | None |
| C-36: which cards it files | English paper cards; no tokens, art cards, oversized cards | Include them | Rebuild the index and sample |
| C-35: Scryfall's "do not distort or blur" rule | Read as a rule about showing images; degraded test copies exist only in memory in CI | Test on clean copies only | None |
| New: standard lens before any bench result | Standard lens at 112.8 mm as the design; Wide bought too and kept as fallback | Design around the Wide lens (50 mm less depth) | No new part: the Wide (S-003) is already on the order's list; the station's depth and strip positions change (T-0061) |
| New (T-0208): the gap round the card in the picture | The card stays at travel height; the software finds it from its calibrated place and an empty-station picture | Lower the card 6.3 mm into the pocket for the picture: 0.58 s a card, about 1 min per 100, and the card rubs the pocket's mouth on most cards | A firmware step, the twin and ICD-03; nothing printed |
| New (T-0208): colour of the walls round the card | The machine's matte mid-grey, as ADR-0013 Amendment 1 says; it reads dark (about 60 to 86 of 255) because little light reaches the walls | White walls (about 117 to 138) | A spool and a reprint of one bin's pocket walls |
| New: this report states the 51.5 % against the 5 to 10 % target and leaves both standing | Report the gap; propose the `qa` task that resolves it | Loosen the rule here, or rewrite the threshold here | None |

## Waiting on the physical world

- **Order O-001** (parts list approved by Tyler on 2026-12-04; he orders once, when the design is integration tested
  and the plans are final) carries both cameras, the LED strip and its clip
  leads. Nothing in this lane can be tested on hardware until it arrives.
- **Bench test B-001** (`human/bench/B-001-recognition-bench.md`), after O-001. Part A: is the picture sharp,
  even and free of glare, and which lens. Part B: accuracy on 100 real cards and seconds per card on the Pi. Its
  parts list and pass table still describe the earlier parts and thresholds (T-0090 brings them up to date); it
  should include stamped-twin pairs and a card from The List.
- **B-004** (measure real cards, runnable now, nothing to buy) fixes the card size and curl the station is drawn for.
- `[assumed]` values in use until then: card 63.5 × 88.9 mm; off-centre by up to 1.45 mm; height within ±2.5 mm;
  crossed polarisers remove the strips' reflection;
  2 s per picture; 3 s mean per identification on the Pi; every accuracy and review figure in decision 2 as it
  applies to photographs.
