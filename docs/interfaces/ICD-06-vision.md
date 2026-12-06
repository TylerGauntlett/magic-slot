# ICD-06: Vision — picture in, identification out; capture geometry and lighting

Status: Draft (T-0023, 2026-12-04; frozen at G2) · Owner lane: `vision` · Consumer lanes: `app`, `elec`, `mech`, `cad`, `qa`

Drafted by `sys` from ADR-0006, ADR-0013 and findings T-0016, T-0017 and T-0058. No real photograph has been taken:
B-001 does that. `vision` owns this file from here on.

## What crosses this boundary

Two things. **Outward to `mech`, `cad` and `elec`:** the geometry and light the photo station must provide.
**Inward to `app`:** one function that takes a picture and returns which printing it shows, how sure it is, and why.

## Definition

### 1. Capture geometry (what the station must provide)

| Quantity | Value | Tag |
| --- | --- | --- |
| Camera | Raspberry Pi Camera Module 3, standard lens (S-002); fallback Module 3 Wide (S-003) | [assumed] choice of ADR-0006; B-001 decides on measurements |
| View | From below, looking up at the face of the card held on the cup | [assumed] choice of ADR-0013 |
| Lens to card face | 110 mm (fallback lens: 60 mm) | [derived] ADR-0006 |
| Clear depth below the card | 125 mm (fallback: 75 mm) | [derived] ADR-0013 |
| Orientation | Card's long side along the sensor's long side | [assumed] choice of ADR-0006 |
| Field at the card | 143 × 82 mm; about 31.5 pixels per mm | [derived] ADR-0006 |
| Card position | Centred within ±5 mm; height within ±2.5 mm of the same value every time | [assumed] ADR-0006 |
| Focus | Fixed lens position, about 9.1 dioptres at 110 mm, set once at calibration; no autofocus per picture | [derived] ADR-0006 |
| Lights | Two 100 mm strips of 5 V, 4000 K, CRI ≥ 90 LED (S-004), parallel to the card's long edges, 60 mm either side of the lens axis and 40 mm below the card, behind a diffuser | [derived] ADR-0006 |
| Background and shroud | Matte black inside the station. **Behind the card, not black**: a black background cut name accuracy from 99.3 % to 92.0 % on stand-ins (finding T-0017, measured there) and to 93.5 % on real images | real-image figure [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47286504729, 2026-12-04] finding T-0058; what the camera sees behind a held card (the head and beam) is undefined (README, conflict 8) |
| Where the station is | Not settled (README, conflict 4; T-0088 decides) | [assumed]: open |

### 2. Identification call

In-process on the Pi (a Python call from the service; `software/recognition` today prints the same record as one JSON line per photo).

Input: one picture as captured (JPEG or array), no cropping or straightening required of the caller.

Output:

| Field | Type | Meaning |
| --- | --- | --- |
| `outcome` | `"exact"`, `"name_only"`, `"none"` | **New in this draft** (section 3). `exact`: printing identified. `name_only`: the card name is trusted, the printing is a best guess. `none`: nothing trustworthy |
| `id` | Scryfall id or null | The best printing; ICD-05's `scryfall_id` |
| `name`, `set`, `collector_number` | text or null | Of that printing |
| `confident` | boolean | As today: the pipeline's own flag. Equals `outcome == "exact"` once section 3 is implemented |
| `confidence` | number 0 to 1 | **A ranking aid, not a probability** (finding T-0017). Compare it only with thresholds `vision` publishes; never show it as a percentage |
| `reason` | text | Why it is not confident, for the review screen |
| `candidates` | list of Scryfall ids (text) | The printings the card may be, **best guess first and the best guess included**; `[id]` alone when the printing is certain. For the review screen; the service stores the list as JSON (ICD-05). *Corrected 2026-12-06 (T-0097): this row said a list of `{id, name, set, collector_number}` objects; the code (`software/recognition/recog.py`, `Result.candidates`) returns bare ids, as finding T-0073 records. The service accepts either form.* |
| `hash_distance`, `seconds` | numbers | Diagnostics |

A camera or pipeline failure is reported as `outcome: "none"` with a `reason`, never as an exception the service must guess about.

### 3. What "confident" may be trusted for

*Updated 2026-12-06 (T-0097): the table below is the first measurement, kept for the record. The printing rule it
called for has since been replaced (finding T-0073) and run against the full index (finding T-0074):*

| | Before (T-0058) | Rule replaced (T-0073) | Full index (T-0074) |
| --- | --- | --- | --- |
| Confident with the wrong printing, expected conditions | 110 of 1,200 | **0 of 1,200** | **0 of 1,200** |
| Confident and wrong, all five scenarios | 211 of 2,800 | **0 of 2,800** | — |
| Sent to review | 34.3 % | 51.5 % | 53.0 % |
| Tag | as below | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47361482695, 2026-12-04] | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47404038115, 2026-12-04] |

So `exact` can now be trusted for the printing **on degraded scans**; 0 of 2,800 bounds the rate below roughly 0.1 %
for cards like the sample. Real camera photographs are B-001's. The review rate (53.0 %) is above the 25 % target and
near the about 50 % accepted for the MVP (TH-R2b, `lanes/qa/thresholds.md`). The rule below still holds.

First measurement, on 1,200 degraded copies of real Scryfall images under expected conditions `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47286504729, 2026-12-04]` (finding T-0058):

| | Result |
| --- | --- |
| Card **name** right | 99.8 %; 0 confident with the wrong name |
| Exact **printing** right | 88.2 % |
| Reported confident, printing wrong | 110 of 1,200 (9.2 %): promo, prerelease-stamped and "The List" versions print the same collector number and set code as the ordinary card |
| Sent to review | 412 of 1,200 (34 %) |

On that first measurement `confident` was trustworthy for the **name** and not for the printing. The contract, kept
by the replaced rule:

- The service treats `exact` as final, `name_only` as "file the card, list it for review", `none` as "reject tray".
- `vision` must return `name_only`, not `exact`, whenever more than one printing shares the collector line it read.
- Requirement R1 ("identify each to the exact printing") is met for a `name_only` card only after a person picks the printing.

### 4. Time and resources

| Quantity | Limit | Tag |
| --- | --- | --- |
| Picture | 2 s or less | [assumed] B-001 A7 |
| Identification on the Pi 4 | 3 s mean or less | [assumed] B-001 B5; 149 ms measured on x86-64, not a Pi (finding T-0017) |
| Index | Built off the Pi (CI), shipped as a file: about 3.2 MB of hashes per 100,000 printings plus the record list | [measured on x86-64: finding T-0017] |
| Index refresh | New sets appear continually; how the Pi gets a new index is open. Today the full index lives only in a CI artifact that expires 2027-03-04 (T-0108) | [assumed]: open |

## Verification

- CI: `software/recognition` tests; the `vision-real` workflow on real Scryfall images (finding T-0058).
- Bench: B-001 part A (geometry, glare, focus), part B (accuracy and time on the Pi).
- Thresholds: `lanes/qa/thresholds.md` TH-R1a, TH-R1b, TH-R2a, TH-R2b, TH-R3 to TH-R5 (TH-R1 and TH-R2 were split by T-0090).

## Change log

- 2026-12-04, T-0023: first draft.
- 2026-12-06, T-0097 (sys, for `vision`): `candidates` corrected to the code's bare ids; section 3 gains the results of T-0073 and T-0074; five Tag cells given an evidence tag; threshold names updated. No behaviour changed.
