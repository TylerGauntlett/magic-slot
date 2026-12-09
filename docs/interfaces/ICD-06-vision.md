# ICD-06: Vision — picture in, identification out; capture geometry and lighting

Status: Draft (T-0023, 2026-12-04; frozen at G2) · Owner lane: `vision` · Consumer lanes: `app`, `elec`, `mech`, `cad`, `qa`

Drafted by `sys` from ADR-0006, ADR-0013 and findings T-0016, T-0017 and T-0058. No real photograph has been taken:
B-001 does that. `vision` owns this file from here on.

## What crosses this boundary

Three things. **Outward to `mech`, `cad` and `elec`:** the geometry, light and background the photo station must
provide (sections 1 and 1a). **Inward to `app`:** one function that takes a picture and returns which printing it
shows, how sure it is, and why (sections 2 to 4). **Onto the Pi:** the recognition index, a file built in CI and
fetched by the install and by an update the user starts (section 5; `docs` writes the user's side in
`release/guide/SETUP.md` chapter 6).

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
| Index on disk | 10.9 MB for 102,848 faces (hashes 3.3 MB of it) | [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47404038115, 2026-12-04] (finding T-0074) |
| Index in memory, loaded | Format 1: about 103 MB resident (176 MB with the process), peak 300 MB while loading. Format 2 (section 5): 40 MB or less, peak 80 MB or less | format 1 [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47606391664, 2026-12-06]; format 2 limits [assumed], measured by the task that writes it |
| Index build, delivery, refresh | Section 5 | — |

### 5. The recognition index: where it is built, how it reaches the Pi, how it is updated (T-0108)

The index is the one file recognition needs besides its code: a 256-bit hash of every face of every English paper
printing in Scryfall's Default Cards, with the fields that tell printings apart (`id`, `name`, `set`,
`collector_number` and `recog.LINE_FIELDS`). It holds no image and no rules text.

| Question | Decision | Tag |
| --- | --- | --- |
| Where it is built | **In GitHub Actions on this repository, never on the Pi.** A first build streams about 100,000 images (10.9 GB) at Scryfall's pace, 48 minutes on four runners; on one connection the 100 ms courtesy pause alone is 2.9 hours; and the renumbered-set audit (T-0101) that keeps `exact` honest runs in CI | build figures [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47404038115, 2026-12-04]; 102,848 × 0.1 s = 2.9 h [derived] |
| Its durable home | **A GitHub Release of this repository**, tag `index-YYYYMMDD` (the date in the Default Cards file's name), two assets: `index.npz` and its manifest `index.json`. A release file must be under 2 GiB, and there is no limit on a release's total size or bandwidth; GitHub's page on releases says nothing of release files expiring. A workflow artifact, where the index lives today, is kept at most 90 days on a public repository, so the one from run 47404038115 goes on 2027-03-04 | [verified: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases, 2026-12-09]; [verified: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository, 2026-12-09]; the repository is public [verified: `gh api repos/TylerGauntlett/magic-slot`, 2026-12-09] |
| The first release | Made **from the artifact of run 47404038115 before 2027-03-04**: no new pass over Scryfall's images. Until it exists, nothing on a Pi can be filled (B-001 part B included) | [derived] |
| Size | 10.9 MB today, about 106 bytes per face; new printings add well under 1 MB a year | 10.9 MB [verified: run 47404038115 above]; per face [derived]; growth [assumed]: a few thousand faces a year |
| Format | **Format 2 (decided here, not yet written): columns.** `hashes` (N × 32 bytes), one array per field, `name` as a number into a table of names, plus `format: 2` and `hash_version` inside the file. Format 1 (today's `recog.Index.save`: one JSON string of N records) stays readable, so nothing waits on format 2. Format 2 exists to bring the loaded cost down from about 103 MB to about the file's size, for the Pi that also runs the service and a full-screen browser (T-0125) | format 1 cost [verified: run 47606391664 above]; format 2's saving [assumed] until measured |
| Manifest `index.json` | `format`, `hash_version`, the Default Cards file name and its `updated_at`, `faces`, `printings`, `sha256` of `index.npz`, the `AUDIT_KEY` it was audited under and the audit's result, the URL of the run that built it, and the release it was built on top of (none for a full build) | [assumed] list; the task that writes the workflow may add fields, not remove these |
| Delivered at setup | **No step of the user's own.** The software install (`SETUP.md` chapter 2) downloads the newest release whose `format` and `hash_version` the installed software reads, checks the `sha256`, and keeps it in the service's data directory. The setup screen then shows the index's date and printing count. Without internet on the Pi, the same two files are copied in from another computer (USB stick or `scp`) and the service checks them the same way | [assumed] |
| Updated in CI | A **scheduled workflow on `main`, once a month, and on demand** (`workflow_dispatch`): reads Scryfall's bulk-data listing; if Default Cards is newer than the last release, hashes **only the faces whose id or image address is not in the last index** (a new set is hundreds of images, not 100,000), drops printings no longer in Default Cards, re-runs the renumbered-set audit with `AUDIT_KEY` set to the new file's name, scores the 1,200 test photos against the new index, and **publishes only if the audit passes and none of the test photos is confident and wrong** (TH-R1a, TH-R1b). A full rebuild happens only when `hash_version` changes (a change to `recog.hash_card`) | monthly [assumed]; the gates are TH-R1a/b [assumed in `lanes/qa/thresholds.md`] |
| Updated on the Pi | **Only when the user asks**, from the app's setup screen ("Card data: date, printings. Check for an update"). Never in the background in the MVP. The service downloads to a new file, checks `sha256`, `format` and `hash_version`, then swaps it in between two cards (never during an identification) and keeps the previous file for one step back. No catalog record is rewritten: a filed card keeps its Scryfall `id` | [assumed]; that Scryfall ids do not change across bulk files is [assumed] |
| A card newer than the index | Comes back `name_only` (another printing of a name the index holds) or `none` (a new name), **never `exact`**: the printed line names a set or number no candidate in the index prints. It is filed or rejected as section 3 says and fixed on the review screen, or re-run once the index is updated | [assumed] from T-0073's rule; not yet tested (a held-out-set test is proposed in finding T-0108) |
| Scryfall's terms | The index is a derived recognition aid (hashes, ids and the few fields that tell printings apart), not a copy of Scryfall's data or images; publishing it in a release is a judgment call recorded in finding T-0108. If Scryfall objects, the fallback is that the Pi builds its own index from the bulk file, a one-off of hours at setup | Scryfall's wording [verified in finding T-0074]; reading of it [assumed] |

## Verification

- CI: `software/recognition` tests; the `vision-real` workflow on real Scryfall images (finding T-0058).
- Bench: B-001 part A (geometry, glare, focus), part B (accuracy and time on the Pi).
- Thresholds: `lanes/qa/thresholds.md` TH-R1a, TH-R1b, TH-R2a, TH-R2b, TH-R3 to TH-R5 (TH-R1 and TH-R2 were split by T-0090).

## Change log

- 2026-12-04, T-0023: first draft.
- 2026-12-06, T-0097 (sys, for `vision`): `candidates` corrected to the code's bare ids; section 3 gains the results of T-0073 and T-0074; five Tag cells given an evidence tag; threshold names updated. No behaviour changed.
