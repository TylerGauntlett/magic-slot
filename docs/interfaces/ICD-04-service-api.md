# ICD-04: Service API — between the web app and the service on the Pi

Status: Draft (T-0023, 2026-12-04; frozen at G2) · Owner lane: `app` · Consumer lanes: `app` (the web UI), `sim`, `docs`, `qa`

Drafted by `sys` from the eight screens of `lanes/app/RECORD.md`, ICD-05 and the service state machine (finding
T-0059). **No endpoint exists and no lane had proposed any**, so every path and field below is `[assumed]`: a first
shape for `app` to correct, not a record of a decision. `app` owns this file from here on.

## What crosses this boundary

The browser asks the service to search the catalog, start and watch jobs, settle review items, answer the machine
when it needs a person, and export. JSON over HTTP on the home network, served by the Pi with the app itself. No
accounts (`lanes/app/RECORD.md`, decision 1); not reachable from outside the home in the MVP (ADR-0011, Q-007).

## Definition

### 1. Conventions

- Base path `/api/v1`. Bodies are JSON, UTF-8. Times are ISO 8601 UTC. Ids are those of ICD-05 (`card_id`, `pocket_id`, `scryfall_id`, `deck_id`, `job_id`).
- Errors: an HTTP status of 4xx or 5xx with `{"error": "<code>", "message": "<for a person>"}`. Codes: `not_found`, `invalid`, `busy` (a job is running), `tray_open`, `needs_attention`, `machine_fault`.
- **One job moves cards at a time.** A second request gets `409 busy` or is queued; `app` decides which before G2.
- Nothing in this API deletes history: corrections are new rows (ICD-05).

### 2. Endpoints

| Screen | Method and path | Request | Response |
| --- | --- | --- | --- |
| Home | `GET /status` | — | `{state, job, counts: {stored, checked_out, review, attention}, trays_seated, pockets: {storage, suspect}}`; `state` is one of `idle`, `running`, `waiting_for_person`, `fault`, `tray_open` |
| Home | `GET /events` | — | Server-sent events: `status`, `job_progress`, `attention`, `review` — so the page does not poll |
| Home | `POST /stop` | — | Emergency stop (ICD-03 section 3). Always accepted |
| Add cards | `POST /jobs` | `{kind: "intake"}` | `201 {job_id}`; refused with `tray_open` if a tray is out |
| Retrieve | `POST /jobs/estimate` | `{kind: "retrieve", cards: [{scryfall_id \| name, count}] \| decklist: "<text>", deck_name?}` | `{moves, seconds, unavailable: [...], not_owned: [...]}`; moves nothing |
| Retrieve | `POST /jobs` | the same body | `201 {job_id}` |
| any | `GET /jobs/{job_id}` | — | `{kind, state, done, total, seconds_left, results: [...], stopped_because?}`; `state` is `queued`, `running`, `waiting_for_person`, `finished`, `cancelled`, `failed` |
| any | `POST /jobs/{job_id}/cancel` | — | The current card move finishes first; a dig in progress is finished or undone (finding T-0059, section 8) |
| Search | `GET /cards?q=<text>` | — | One row per printing owned: `{scryfall_id, name, set, collector_number, in_machine, checked_out, not_retrievable}` (ICD-05 section 4, "Search by name") |
| Decks | `GET /decks`, `GET /decks/{deck_id}` | — | Decks with the cards checked out to each |
| Review | `GET /review` | — | Cards whose identity needs a person: `{card_id, image_url, guess?, reason, candidates: [...]}` |
| Review | `POST /review/{card_id}` | `{scryfall_id}` | Appends a user row to `ident_log` |
| Needs attention | `GET /attention` | — | Open prompts: `{id, kind: "jam" \| "loose_card" \| "suspect_pocket" \| "fault", pocket_id?, choices: [...]}` |
| Needs attention | `POST /attention/{id}` | `{choice}` e.g. `"pushed_in"`, `"taken_out"`, `"looked"`, `"pocket_is_right"`, `"reverify"` | The service checks the answer with one touch before carrying on (finding T-0059) |
| Export | `GET /export/moxfield.csv`, `GET /export/decklist.txt` | optional `?deck_id=` | A file; moves nothing (ADR-0011, call C-06) |
| Setup | `POST /jobs` | `{kind: "calibrate", what: "columns" \| "levels" \| "camera_focus"}` | `201 {job_id}` |
| Setup | `GET /pockets` | — | Every pocket: `{pocket_id, role, col, row, level, count, state}` for the wall view |

Job kinds the service also starts by itself, visible through `GET /jobs/{id}`: `reverify`, `resolve` (finding T-0059).

### 3. What the app must not assume

- A card in a suspect pocket is still in search results, marked `not_retrievable` (ICD-05 section 3.6).
- A "confident" identification can still be the wrong printing (ICD-06 section 3); Review must let any card be corrected, not only the queued ones (R4).
- A first deck pull runs for hours (finding T-0019): the Retrieve screen shows the estimate before the user confirms, and a job survives the browser closing and the service restarting.

## Verification

- To add at F2: an OpenAPI file generated from the FastAPI service and checked in CI against section 2; the end-to-end suite (`sim`) drives intake, search, retrieve, review and a jam through this API against the twin.
- Cold-read: `docs` writes the user manual from this table and the eight screens only.

## Open in this draft

Queue or refuse a second job; whether the app or the service parses a pasted decklist; image storage and `image_url`
lifetime (ICD-05 section 5); the calibration procedure itself; any authentication if remote access returns (ADR-0011).

## Change log

- 2026-12-04, T-0023: first draft.
