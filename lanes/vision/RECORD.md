# Lane report — `vision`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20261209-2207-synth, 2026-12-09).** Merged: T-0181. **ICD-06 section 2 is the record the code returns, field for field**, held by `software/recognition/test_icd06.py`; one failure rule (unsure is an answer; a failed capture raises `recog.CaptureError` and ends in `FAULT`; a pipeline error on a good picture is `none` with `recognition failed:`). Seven of T-0154's eight ICD-06 rows are closed; **section 1 waits on T-0208**, so the document is not yet ready to freeze. T-0221 amended (the document's path into `vision-real.yml`). Calls C-773 to C-777.

> **Status note (R-20261209-1642-synth, 2026-12-09).** Merged: T-0160. **Real card images now go through the synthetic station camera in CI (`real_eval.py camera`, job `station-camera` of `vision real`): 300 cards a level under two photo models, glare-off rows and a tilt sweep, 2,800 photos, 0 confident and wrong; station camera name right 99.3 / 100.0 / 97.7 %, printing 88.0 / 88.0 / 79.7 %, confident 46.3 / 46.3 / 31.0 % at clean / expected / harsh `[computed from assumed: https://github.com/TylerGauntlett/magic-slot/actions/runs/48344315018, 2026-12-09]`.** Computed on `[assumed]` degradation against a 3,478-face sample index and the older station arrangement: not evidence for photographs of physical cards (B-001). Review matched `RESULTS-camera.md` to the job log line for line; the job can pass without scoring and five test mutations survive (T-0221). No headline changed.

> **Status note (R-20261209-1540-synth, 2026-12-09).** Merged: T-0209. **The index is a GitHub Release: `index-20261204`** (asset `index.npz`, 10,854,752 bytes; 102,848 faces of 101,510 printings; format 1, hash version 1), made by the `publish` job of `vision-index.yml`, the only job with `contents: write`. Review downloaded the asset and reproduced the sha256 the job logged; nothing in the workflow deletes or replaces a release; a second dispatch left the tag alone. The tag carries the Default Cards file's date, as ICD-06 section 5 names it. Defects (publish on by default with no gate, token scope, an empty digest passing): T-0185, amended. fw's T-0212 can fetch it now. T-0160 is in progress.

> **Status note (R-20261209-0523-synth, 2026-12-09).** Merged: T-0108. ICD-06 gains section 1a (the station background: matte mid-grey, median 110 to 170) and section 5 (the index is published as a GitHub Release, fetched by the Pi, updated when the user asks). No release exists yet: T-0209, priority 1, before the artifact expires on 2027-03-04. Section 1 still carries the old station and 1a's band limit disagrees with ADR-0013 Amendment 1: T-0208.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

Written by R-20261204-1824-worker (T-0035). It gathers decisions already made in ADR-0006, ADR-0013, the vision
interface ICD-06 and findings T-0016, T-0017, T-0058 and T-0073; it makes no new design decision. Prices are the
lookups `bom` made on 2026-12-04 (`release/bom/bom.csv`); datasheet lookups were made on 2026-12-01 by T-0016 and
were not repeated today.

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

Chosen: **a Raspberry Pi Camera Module 3 (standard lens) fixed in a photo station, looking up at the face of the
card while the pick head holds it, 110 mm away, lit by two diffused LED strips.** The camera does not ride on the
moving parts. Each card is photographed **once, when it is filed**; a card moved later is not looked at again
unless the machine deliberately carries it to the station (call C-07).

Seen from the end of the card (across its short side):

```
        pick head and beam: what the camera sees behind the card (not yet defined, see below)
     ──────────────┬──────────────
                   │ suction cup
     ══════════════╧══════════════   card, face down                      ─┬─        ─┬─
                                                                           │ 40 mm    │
     ▒▒ strip + diffuser                     ▒▒ strip + diffuser          ─┴─         │ 110 mm
      │◀───── 60 mm ─────▶│◀───── 60 mm ─────▶│                                       │
                          ▼                                                           │
                       [ lens ]   camera, looking up                                 ─┴─
                       board and mount, 15 mm            125 mm clear below the card in all
     ░░░░░░░░░░░░░░░ matte black shroud all round, room light kept out ░░░░░░░░░░░░░░░
```

| Quantity | Value | Tag |
| --- | --- | --- |
| Camera | Camera Module 3, standard lens (part S-002): 4608 × 2592 pixels, focuses from 10 cm, sees 66° × 41° | [verified: https://cdn.sparkfun.com/assets/c/b/3/a/1/Camera_Module_3_Product_Brief.pdf, 2026-12-01] |
| Price | $32.95, in stock | [verified: https://www.sparkfun.com/raspberry-pi-camera-module-3.html, 2026-12-04] (`release/bom/bom.csv`) |
| Lens to card face | 110 mm; the whole card needs at least 100 mm with this lens | [derived] from the datasheet angles, ADR-0006 |
| Clear depth below the card | 125 mm (110 mm plus 15 mm for board and mount) | [derived] ADR-0013; the 15 mm is [assumed] |
| What the camera sees at the card | 143 × 82 mm, about 31.5 pixels per mm | [derived] ADR-0006 |
| Where the card may be | Within 5 mm of centre; within ±2.5 mm of the same height every time | [assumed] ADR-0006; the height figure rests on an [assumed] blur limit |
| Focus | Set once per machine at setup and stored; never hunted per picture | [verified: https://www.raspberrypi.com/documentation/accessories/camera-software.html, 2026-12-01] for how it is set; the value (about 9.1) is [derived] |
| Lights | Two 100 mm pieces of 5 V white LED strip (S-004: 4000 K, colour rendering above 90), along the card's long edges, 60 mm either side of the lens and 40 mm below the card, behind a diffuser | positions [derived] from mirror geometry, ADR-0006; strip $12.98 for a 5 m roll [verified: https://www.superlightingled.com/5mm-thin-dimmable-white-5v-battery-powered-cob-led-strip-light-320-chips-m-p-6582.html, 2026-12-04] (`release/bom/bom.csv`) |
| Fallback camera | Camera Module 3 Wide (S-003) at 60 mm, 75 mm clear depth, strips at 65 mm; $45.05 | [verified: https://www.sparkfun.com/raspberry-pi-camera-module-3-wide-angle.html, 2026-12-04] (`release/bom/bom.csv`); distances [derived] ADR-0006 |

Why: it is the official camera for the Pi you own and stays in production until at least January 2030
`[verified: product brief above, 2026-12-01]`; the standard lens bends the picture least; a glossy card is a
mirror, so the lights sit where their reflection falls off the card. The camera is fixed because a camera riding
the lift would need a 1.4 m flexing cable that its own sellers call marginal, and 125 mm of shroud hanging under
the head (ADR-0013). B-001 buys both lenses and decides between them on measurements.

What fixing the camera costs: two of the wall's 36 positions (29 are left for storage), and no second look at a
card after it is filed. Stack height is the check on every later move; the camera is how a suspect pocket is
re-checked.

**Three things about the station are not settled, and this report does not settle them:**

| Open | State | Where it is decided |
| --- | --- | --- |
| Where the station is | Three documents name three places. The twin and the demo have it under a floorless position behind the feed tray, camera in the position below (positions 19 and 1). ADR-0013 has it in the base; ADR-0016 suggests the foot of the lift well, which would give two storage pockets back | T-0088 (`elec`), before `cad` draws it (T-0061) |
| What is behind the card | A matte black background cost 6.3 points of name accuracy (99.8 % to 93.5 %) `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695, 2026-12-04]` on test images. The surface above the held card should be mid-grey and reach 5 mm past the card `[assumed]`; the pick-head drawing task (T-0060) carries it, but nobody has checked what else is in view there (the beam, the underside of a bin) | T-0060, T-0061; proposed task in finding T-0035 |
| How the lights are wired | Cut strip needs clip-on leads (S-030, two at $1.29) or solder; the 24 V to 5 V regulator is unchosen | T-0052 (`elec`) |

Evidence: ADR-0006, ADR-0013, finding T-0016, ICD-06 section 1. Judgment call? Yes: C-07 (fixed camera, one look
per card), and the choice of the standard lens before any bench result.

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
- A cost for camera and lights beyond about $50 `[derived: S-002 + S-004 + S-030 = $48.51 in release/bom/bom.csv, before shipping and the regulator]`.

## Supporting ADRs and findings

- [ADR-0006](../../docs/decisions/ADR-0006-camera.md): camera, lens, distance, lighting geometry, with the working.
- [ADR-0013](../../docs/decisions/ADR-0013-camera-and-pi-placement.md): fixed photo station, one look per card; its position is being re-decided in T-0088.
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
| Lights 60 mm from the lens do not mirror into it | Mirror geometry `[derived]`, ADR-0006 | Real cards are not flat mirrors: B-001 A5 |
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
| C-07: when cards are looked at | Once, at intake, by a fixed camera | Camera riding the lift, every moved card seen | About £14 for a cable extender, a heavier carriage, an untested flexing cable (ADR-0013 fallback) |
| C-72: how sure it must be of a printing | Whole line read and no other look-alike printing could print it; 51.5 % of test cards ask | Number alone is enough: about 2 points fewer asks, 1 wrong printing in 1,200 | One constant |
| C-45: a card with a sure name and an unsure printing | Filed and listed for you to pick | Reject tray | One branch in the service (T-0085) |
| C-14: what the camera is trusted for | The name always; the printing only when `exact` | Trust the best guess for printings | None; a reporting stance |
| C-84: what the list offered holds | Only printings not ruled out, best guess first | Every printing of the name | A few lines |
| C-01: Pi memory | Sized for a 2 GB Pi 4 | Assume 4 or 8 GB | None |
| C-36: which cards it files | English paper cards; no tokens, art cards, oversized cards | Include them | Rebuild the index and sample |
| C-35: Scryfall's "do not distort or blur" rule | Read as a rule about showing images; degraded test copies exist only in memory in CI | Test on clean copies only | None |
| New: standard lens before any bench result | Standard lens at 110 mm as the design; Wide bought too and kept as fallback | Design around the Wide lens (50 mm less depth) | $45.05 is already in O-001; the station's depth and strip positions change (T-0061) |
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
- `[assumed]` values in use until then: card 63.5 × 88.9 mm; off-centre by up to 5 mm; height within ±2.5 mm;
  2 s per picture; 3 s mean per identification on the Pi; every accuracy and review figure in decision 2 as it
  applies to photographs.
