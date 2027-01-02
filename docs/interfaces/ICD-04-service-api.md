# ICD-04: Service API — between the web app and the service on the Pi

Status: **Frozen** (gate G2, 2026-12-28, R-20261228-1511-synthesizer: names, shapes, frames and pin tables change only by an ADR naming every lane affected; a bench measurement may replace an `[assumed]` value with one change-log line; tuning values stay outside the freeze: ADR-0021 decision 5, `README.md`). Before the freeze: Draft, **ready to freeze** (T-0491, 2026-12-28). History: (T-0023, 2026-12-04; brought up to the sketched screens by T-0150, 2026-12-09; the wall's columns and
capacity by T-0170, 2026-12-09; made consistent and machine-readable by T-0219, 2026-12-11; its last open decisions taken by T-0261, 2026-12-13;
when the retrieved tray is asked about, 2a and 2b, by T-0342, 2026-12-23, and the reject tray, by T-0382, 2026-12-24;
a re-verify that goes on after a stop, 2d, by T-0306, 2026-12-26; pages, 2.1, by T-0383, 2026-12-27;
frozen at G2) · Owner
lane: `app` · Consumer lanes: `app` (the web UI, on a phone and on the machine's screen), `sim`, `docs`, `qa`

Drafted by `sys` from the eight screens of `lanes/app/RECORD.md`, ICD-05 and the service state machine (finding
T-0059); T-0150 added what the wireframes (`software/app/wireframes.html`, T-0076) draw and the service state machine
(`software/service/STATE_MACHINE.md`) now reports. **These routes exist** (`software/service/api.py`): `GET /status`
and `GET /guide/{path}` (T-0341); `POST /jobs`, `POST /jobs/estimate` (with the kind `retrieve`, T-0360), `GET /jobs`, `GET /jobs/{job_id}`,
`POST /jobs/{job_id}/cancel` and `POST /stop` (T-0352); `GET /attention`, `POST /attention/{id}`
and `POST /pockets/{pocket_id}/suspect` (T-0359; the choice `reverify` and its job, T-0366); `GET /cards`, `/printings/{scryfall_id}/copies`, `/decks`, `/decks/{deck_id}`,
`/review`, `/pockets` and `/calibration` (T-0351); `GET /events` (T-0376); `POST /cards/{card_id}/identity`, `POST /review`,
`GET /printings` and the two exports (T-0441); the photo, the write-off and the two of `/settings` (T-0454). That is every path below, and the service sends
every field of every answer (T-0491). T-0219 removed the places where the document disagreed with itself and wrote it out as
`software/app/openapi.yaml`, held to this text by a test.

## What crosses this boundary

The browser asks the service to search the catalog, start and watch jobs, settle review items, correct the
catalog, answer the machine when it needs a person, and export. JSON over HTTP on the home network, served by the
Pi with the app itself. Two clients use it at once: a phone or laptop, and the machine's own touch screen
(ADR-0025), which is the same app in a full-screen browser on the Pi. No accounts (`lanes/app/RECORD.md`,
decision 1); not reachable from outside the home in the MVP (ADR-0011, Q-007).

## Definition

**The same contract, machine-readable: `software/app/openapi.yaml` (T-0219).** `software/app/test_icd04_openapi.py`
fails CI when an endpoint, a field, an error code or an enumerated value (fault cause, attention kind, job end) is in
this document and not in the file, or the other way round, and when one field name has two types. Since T-0261 it
also fails when a quoted vocabulary of an object differs from the file's `enum` for that field, and when a field's
`?` differs from the file's `required`, in every object and every object written in place inside one. Edit both
together; this document is the one people read, the file the one code is built and tested against.

**How objects are written.** Every object is named and written once, in a block `Name = {field, field?, ...}`
(`?` marks a field that may be left out, or sent as null; a field without `?` is always sent, and is null only where
its note says so: `Tray.cards_estimate`, `covers.closed`, `Wall.travel_mm`, `DeckSummary.deck_id`). A field followed
by `: Other` or `: [Other]` holds that object or a list of them; `: {...}` is an object written in place, `{...}`
alone one with any fields. Quoted values are the field's whole vocabulary; `["a" | "b"]` is a list of them. A
vocabulary kept in a table instead (attention kinds and choices, error codes, fault causes, `stopped_because`) is
not repeated in the block. Tables refer
to objects by name in backticks. A request or response written in place in a table cell, as `{field, ...}`, follows
the same rules.

### 1. Conventions

- Base path `/api/v1`. Bodies are JSON, UTF-8. Times are ISO 8601 UTC. Ids are those of ICD-05 (`card_id`,
  `pocket_id`, `scryfall_id`, `deck_id`, `job_id`); a `pocket_id` is ICD-01 section 2's number by column.
- **Where a pocket is**, everywhere in this API, uses ICD-01 section 2's numbers and nothing else: `column` 0 at the
  tower (a bin column, ADR-0027), `k` 0 to 2 from the left, `level` **0 bottom, 1 top**, `row` **0 rear, 1 front**,
  all integers. The app words them for a person ("top level · column 2 · back row"), counting columns from 1.
- Errors: an HTTP status of 4xx with an `Error` body. Each endpoint in section 2 lists the codes it can answer; a code
  not in its list is a bug in the service. A 5xx, or no answer, is the service itself failing: the app shows "The
  machine's software is not answering" and retries; it has no body to rely on.

```
Error = {error, message, detail?: {...}}
```

  | Code | HTTP | When | What the app shows |
  | --- | --- | --- | --- |
  | `invalid` | 400 | A body or query the service cannot use (an unknown `kind`, a count below 1, a choice not in the item's `choices`, a write-off of a card that is in a pocket) | The `message`, next to the field; nothing moved |
  | `not_found` | 404 | An id that does not exist, or a job or attention item already closed | "That … is no longer there", then the list it came from, reloaded |
  | `busy` | 409 | A job is running and another was asked for (below) | "One job at a time: <the running job>", with its progress |
  | `tray_open` | 409 | A job was asked for while a tray is out; `detail.tray` names it | "Shut the <feed / retrieved / reject> tray" |
  | `cover_open` | 409 | The cover loop reads open (`covers.closed` false, 2a) and the request needs it closed: a job, or an answer to a prompt that is checked by a touch or homes | The "put it back" step of the prompt, with the loop's other causes (2a, `covers.closed`) |
  | `needs_attention` | 409 | A job was asked for while a prompt is open | The banner and the prompt |
  | `machine_fault` | 409 | A job was asked for in `fault`; `detail.cause` is the cause (section 2c) | The fault prompt |
  | `wall_full` | 409 | Intake asked for with no storage pocket able to take a card: `wall.capacity.free` is 0 in the `ready` columns (2a); or "Empty a column" whose cards do not fit in the other columns; or a re-verify with fewer than two empty pockets that nobody doubts (T-0366: `message` says so) | "The machine is full", with Retrieve, Export and "Add a column" |
  | `wall_changing` | 409 | A job was asked for while the wall is being changed: parked for "Add a column" or "Empty a column", or being counted. A column's check is a job: `busy` (T-0359) | "Finish adding the column first", with its progress |
  | `reject_tray_full` | 409 | Intake or a re-verify asked for with the reject tray at its capacity | "Empty the reject tray" |
  | `retrieved_tray_full` | 409 | A retrieval asked for whose cards would not fit on the retrieved tray with what is already there; or `calibrate` `camera` while delivered cards lie on it | "Empty the retrieved tray first", or the estimate splits it |
  | `camera_uncalibrated` | 409 | A job that reads cards at the photo station (intake, a re-verify) asked for without a usable camera calibration: `camera.calibrated` is false (2a). Retrievals do not need one | "Calibrate the camera first", with why (`camera.why`) and the button that starts it |
  | `wall_uncalibrated` | 409 | A job that moves cards (intake, a retrieval, "Empty a column", a re-verify) or `calibrate` `camera` asked for while the wall's calibration is lost and the service will not make it again by itself: `wall.calibration_lost.waits_for_person` is true (2a; T-0390). Or on a machine whose wall was never calibrated as a whole (2a; T-0426) | "Calibrate the wall first", with what 2a says for the cause, or the `message` on a machine never calibrated, and the button that starts `calibrate` `full` |
  | `no_card_data` | 409 | The service has no card data (`card_data.loaded` false, 2a) and the request needs it: a job that reads cards (intake, a re-verify), or naming a card's printing. Asked before `camera_uncalibrated`. Retrievals do not need it (T-0324) | "No card data on this machine", with why (`card_data.why`): run the install again with the network connected, then restart |
  | `guide_not_installed` | 404 | `GET /guide/{path}` with no guide pages on the Pi (no `guide/index.html`) | "The guide pages are not installed on this machine", where the page would be |
  | `wrong_address` | 403 | Any request, so no endpoint lists it: it does not come from this machine's own page ("Whose requests" below; T-0352) | The app never gets it at an address it was opened from; a person who typed an unknown name sees "Open the app at the machine's own address" |

- **One job moves cards at a time, and a second request is refused with `409 busy`, not queued** (decided by T-0150,
  judgment call in its finding). The screens grey the start buttons while a job runs. Jobs the service starts itself
  (`reverify`, `check_columns`, `calibrate` `full`, `tidy`) count as the running job.
- **`busy` is a job-level answer** (T-0219). The service answers `409 busy` when a job is in state `running` or
  `waiting_for_person` (2d), before it asks the state machine for anything. It is not the state machine's
  `Stop("busy")` (`pickplace.py`): that is the model refusing one card cycle, or a count, because the machine is not
  `IDLE`, and it never reaches the app as `busy`. With no job and the machine not `IDLE`, a job request gets the code
  for the state it is in, checked in this order: `machine_fault` (`FAULT`), `needs_attention` (`JAMMED`, `LOOSE`, an
  open item), `cover_open` (the loop open), `tray_open` (`TRAY_OPEN`), `wall_changing` (`WALL`, or parked for "Add a
  column"); a request that arrives in `BOOT` or `RECOVER` gets `busy` with `detail.job` null, and the app shows
  "Starting up". Inside a job, a cycle the model refuses with `Stop("busy")` is the job's own business (it waits and
  asks again, `STATE_MACHINE.md` section 8), not an error.
- **Which open items refuse a job** (T-0352): `needs_attention` is for the prompts the machine itself waits in (`jam`,
  `loose_card`, `cover_open`, and `tray_open` with a card held). An open `suspect_pocket` or `column_missing` refuses nothing: jobs work round both.
  `busy` carries the running `Job` in `detail.job`, a check the service started by itself included (T-0359).
  A request the service cannot use at all is `invalid` before any of these.
- **A retrieval waits until the retrieved tray is known** (T-0360), because what lies on it counts towards the list: `needs_attention` while a
  `retrieved_tray_not_empty` item is open, `busy` with `detail.job` null in the second before the machine looks at that tray. Other jobs go on beside both.
- **An intake waits in the same way until the reject tray is known** (T-0382), because the cards a person took off it are likely the next on the
  feed tray, and a card taken unnoticed would be in the catalog twice: `needs_attention` while a `reject_tray_not_empty` item is open, `busy`
  with `detail.job` null in the second before the look. An intake that is already running waits (`waiting_for_person`). No other job waits for it.
- **Whose requests** (T-0352). There is no password, so the service answers only this machine's own page, and no page at
  all (an address typed, a program). It checks two headers of every request; anything else is `wrong_address`:
  - `Host` must be one of the machine's own names, any port: `localhost`, its host name, its host name with `.local`,
    `.lan`, `.home`, `.internal` or `.home.arpa`, a name given to the service with `--name`; **or any number** (IPv4 or IPv6).
    The host name may carry `-<number>`, alone or with those endings and no others (T-0388): a network's name service adds it when the
    name is taken (`card-catalog-2.local`), and counts on from a number that is there (`cards-2` becomes `cards-3`). A `--name` may not.
    A page of a stranger can be pointed at this address only under a name (DNS rebinding), so a number is safe here.
  - `Origin`, if sent, must be `http://` and exactly the address in `Host`. Browsers send it with every request but a plain `GET`
    or `HEAD` `[verified: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Origin, 2026-12-23]`.
  - A request that changes something must have a body of `application/json`, or none and no `Content-Type`: `invalid` otherwise.
    `POST /jobs` always has one. So the app calls the API by relative addresses and is served by the service itself.
- Nothing in this API deletes history: corrections and write-offs are new rows (ICD-05).

### 2. Endpoints

Every endpoint, with its request, the body of its success answer and its own errors. "—" is none.

| Method and path | Screen | Request | Response | Errors | What it does |
| --- | --- | --- | --- | --- | --- |
| `GET /status` | Home | — | `200` `Status` (2a) | — | The machine's state. The machine screen reads `screen_dim_after_s` from it at boot |
| `GET /events` | Home | — | `200` `text/event-stream`, one event per change: `status` (`Status`), `job_progress` (`Job`), `attention` (`AttentionItem`, with `closed_at` set when it closed), `review` (`ReviewCount`) | — | Server-sent events, so the page does not poll: section 2g |
| `POST /stop` | Home | — | `202`, no body | — | **Stop now**: the firmware's stop (ICD-03 section 3), everything off at once, pump included; a carried card drops and becomes a `loose_card` prompt after the fault is answered. Always accepted, in every state. It is a software stop, not a hardware one, and screens and guides call it "Stop now" and nothing else (ADR-0025 decision 4). Afterwards `state` is `fault` with cause `stopped`, until a person answers. The app sends it only after a press held for **1 s** `[assumed: T-0150, kept by T-0302: long enough that a brush of the panel does not drop a card, short enough to use in a hurry]`; this is the one place that sets it |
| `POST /jobs` | Add, Retrieve, Setup | `JobRequest` | `201` `JobCreated` | `invalid`, `busy`, `tray_open`, `cover_open`, `needs_attention`, `machine_fault`, `wall_changing`, `wall_full`, `reject_tray_full`, `retrieved_tray_full`, `camera_uncalibrated`, `no_card_data`, `wall_uncalibrated` | Starts a job of one of the kinds in 2.1; which codes each kind can get is there |
| `POST /jobs/estimate` | Retrieve | `JobRequest` (kind `retrieve`) | `200` `Estimate` | `invalid` | Moves nothing. What a retrieval would bring out, how many moves and how long (2.1) |
| `GET /jobs/{job_id}` | any | — | `200` `Job` (2d) | `not_found` | One job, running or ended |
| `GET /jobs` | Home, Add | `?limit=` (1 to 100, default 20 `[assumed]`) | `200` `JobList`, newest first | `invalid` | For the "last job" lines on Home and Add |
| `POST /jobs/{job_id}/cancel` | any | — | `202` `Job` | `not_found` | **Stop after this card**: the current card move finishes first; a dig in progress is finished or undone (`STATE_MACHINE.md` section 8). The job ends `cancelled`. A calibration or a column's check ends before its next pocket, and what it was making usable stays as it was; a re-verify leaves the cards where they are (2d); "Add a column", and "Empty a column" once it has parked, count the wall again and leave it as it was. A job that waits for a person ends at once, and the prompt stays open. The answer may still read `running`. `not_found` for a job that has already ended (T-0352) |
| `GET /cards` | Search | `?q=<text>&limit=&after=` (`limit` and `after` optional: "Pages", 2.1) | `200` `SearchResult` | `invalid` (no `q`, an empty one, or two; another `limit` or `after`) | One row per printing owned whose name contains `q`, by name, then set and number (ICD-05 section 4, "Search by name"). Capitals, accents and a phone's curly quotes make no difference (T-0351); `%` and `_` are ordinary characters. `in_machine` counts every copy in a pocket or on a tray. Of those, `not_connected` are in a column that is not on the wall or not calibrated yet (as in `Estimate`; ICD-05 3.10) and `not_retrievable` in a suspect pocket; no copy is in both. `printing_sure` false means at least one of the row's copies is filed under a best guess (ICD-05 3.4, `name_only`; `/copies` says which); `printings_possible`, 1 otherwise, is then the number of candidate printings, which the screen words as "one of N printings (not reviewed)" |
| `GET /printings` | Search, Review | `?q=<text>` | `200` `PrintingList` | `invalid` (no `q`, an empty one, or two), `no_card_data` | Every printing in the card data, owned or not, for "which one is it really?" (T-0441). Each word of `q` must be in the name, or be the set's code or the collector number, and at least one must be in the name: `lightning bolt 2x2`. Compared as `GET /cards` compares. Names that are the words come first, then those that begin with them, then the rest by name, set and number. At most 50 `[assumed]`; `count` is how many there are |
| `GET /printings/{scryfall_id}/copies` | Search | — | `200` `CopyList` | `not_found` (no copy owned) | Every copy of one printing, with where it is (`place`). The way to a single card, for a correction or a write-off |
| `POST /cards/{card_id}/identity` | Search, Decks, Review | `IdentityRequest` | `200` `Identity` | `not_found` (no such card, or one that left the catalog: a `remove` row), `invalid` (a `scryfall_id` not in the card data), `no_card_data` | **Correct a card (R4)**: appends a `source = 'user'` row to `ident_log` with `printing_sure = 1` (ICD-05 3.4), whatever the card's outcome was, `exact` included. Any printing is allowed (the person holds the card); a different name is allowed too. Moves nothing. Taken at once, also in the middle of a card's move |
| `POST /cards/{card_id}/write_off` | Decks | — | `200` `WriteOff` | `not_found`, `invalid` (the card is in a pocket or on a tray: take it out with a retrieval first) | Writes off a card that is **missing or checked out**: a `remove` row with both pockets NULL (ICD-05 3.3, 3.7), and its photo is deleted. Moves nothing, and no other card changes. Taken at once, also in the middle of another card's move; a card on the cup still counts as in its pocket (T-0454). Fed in again, it is a new card |
| `GET /decks` | Decks | — | `200` `DeckList` | — | Decks with the cards checked out to each, and the missing cards (ICD-05 `missing` view), newest first. A deck with no card out is not listed. Cards out with no deck are one row, last: `deck_id` null, `name` "No deck". `out_since` is when the first of the cards still out went |
| `GET /decks/{deck_id}` | Decks | — | `200` `Deck` | `not_found` (no such deck, or none of its cards is out any more) | One deck and its copies that are out. **`GET /decks/none` is the cards out with no deck** (T-0383), the row of `GET /decks` whose `deck_id` is null; the answer's `deck_id` is null and its `name` "No deck" too |
| `GET /review` | Review | `?outcome=&candidates=&limit=&after=` (all optional: `outcome` `name_only` or `none`; `candidates=2` for the two-choice lane; `limit` and `after`: "Pages", 2.1) | `200` `ReviewQueue` | `invalid` (another value) | The `review_queue` view (ICD-05), oldest card first. `count` is the whole queue's, as in `Status`, also when only a part was asked for; `matching` is how many cards the two filters leave. `candidates` is `ident_candidate`, best guess first; empty for `none` and `exact` |
| `POST /review` | Review | `ReviewAnswers` | `200` `ReviewCount` | `invalid` (an answer whose `scryfall_id` is not in the card data, no answer, or two for one card), `not_found` (a card no longer in the queue), `no_card_data` | Bulk confirm: one identity row per answer, as `POST /cards/{card_id}/identity`, all in one transaction (one bad answer refuses them all); returns the queue's new count. A page of best guesses is confirmed only by the person's tap; the service never confirms a guess by itself |
| `GET /attention` | Needs attention | — | `200` `AttentionList` | — | Open prompts, section 2b |
| `POST /attention/{id}` | Needs attention, prompts | `Answer` | `202` `AttentionItem` | `not_found`, `invalid` (a choice not in its `choices`; `taken` without a `column` from `ask_which`), `cover_open` (the loop open and the answer is followed by a touch or `HOME`: every kind but `retrieved_tray_not_empty`'s `put_back`, `pocket_is_right` and `fault` with cause `cancelled`; also `reverify`), `machine_fault` (Stop now was pressed after the answer was sent: `detail.cause` `stopped`; or `took_all`, `taken` or `reverify` in a fault), `needs_attention` and `wall_changing` (`took_all`, `taken` or `reverify` while the machine waits for another answer, or for "Add a column"), `tray_open` (`took_all` with the retrieved tray out, a `jam`'s answer with the tray it is on out, `taken` and `reverify` with any), `busy` (`taken` or `reverify` while a job runs: the item stays open), `camera_uncalibrated` or `no_card_data` (`reverify` without a usable camera calibration, or without card data: the item stays open), `wall_uncalibrated` (`reverify`, 2a: the item stays open), `wall_full` or `reject_tray_full` (`reverify` with no two empty pockets that nobody doubts, or with the reject tray full: the item stays open) | The service acts as 2b says and closes the item, or keeps it open while its check runs. The answer comes within about 2 s `[assumed]`, done or not: with `closed_at` if the item has closed by then |
| `POST /pockets/{pocket_id}/suspect` | Search, Setup | — | `200` `PocketRow` | `not_found` (no such pocket, or one in a `gone` column), `invalid` (not a storage pocket: trays and scratch have no catalog to doubt) | A person says a pocket was disturbed ("I moved cards in here by hand"): a `suspect` row, cause `user` (ICD-05 3.6). The planner works round it and a re-verify is offered. Taken at once, also in the middle of a card's move, and the next move goes by it; a pocket already suspect keeps its first `cause` (T-0359) |
| `GET /pockets` | Setup | — | `200` `PocketList` | — | Every pocket, for the wall map; pockets of a `gone` column are left out |
| `GET /photos/{card_id}` | Review, Search | — | `200` `image/jpeg` | `not_found` (no such card, or no photo kept of it) | The machine's own photo of the card, as section 2f keeps it. The app never builds this path: it uses the `photo_url` it was given |
| `GET /guide/{path}` | Help link, every screen | — | `200`, the file | `not_found` (no such page), `guide_not_installed` | The guide pages from `~/card-catalog/guide/` (ICD-06 section 5; `card_data.Guide.page`), each with its own media type. `path` may contain `/`; the help link opens `/guide/index.html`, and the pages' own links are relative. Read from the folder at each request, so newly installed pages need no restart; only files inside that folder, never one whose name starts with a dot |
| `GET /calibration` | Setup | — | `200` `CalibrationRecord` | — | What the service holds from its calibrations (ICD-05 3.11, `Machine.calibration_record`) and how the last one that stopped stopped. Moves nothing |
| `GET /export/moxfield.csv` | Export | `?deck_id=` (optional) | `200` `text/csv` | `not_found` (no such deck) | A file; moves nothing (ADR-0011, call C-06). Every card in the machine or out of it; with `deck_id`, the cards out in that deck. Missing cards and cards never read are left out; `name_only` cards are exported by name only, in a row of their own (ICD-05 3.4, 3.7). Columns below |
| `GET /export/decklist.txt` | Export | `?deck_id=` (optional) | `200` `text/plain` | `not_found` (no such deck) | The same cards, one line a printing: `4 Lightning Bolt (STA) 42`, or `4 Lightning Bolt` for `name_only` ones (ADR-0011 decision 3); 2e reads it back |
| `GET /settings` | Setup | — | `200` `Settings` | — | The machine screen's one setting (ADR-0025) |
| `PUT /settings` | Setup | `Settings` | `200` `Settings` | `invalid` (outside 30 to 3,600 s `[assumed]`) | Sets it; the machine screen picks it up from the next `status` event |

Job kinds the service also starts by itself, visible through `GET /jobs/{id}` and the `job_progress` events:
`reverify` (2d), `check_columns` (after a count that added or brought back a column), `calibrate` with
`what` `full` (after the track motor stalled with no job running: 2a, `calibration_lost`; T-0390), `tidy` (2d; T-0384), and the
cover-loop touches of 2b's `cover_open` (inside the paused job, not a job of their own).

### 2.1 Requests and answers of section 2

```
JobRequest      = {kind: "intake" | "retrieve" | "calibrate" | "add_column" | "check_columns" | "empty_column",
                   wanted?: [{scryfall_id?, name?, count}], decklist?, deck_name?, what?: "full" | "bin" | "camera",
                   column?, level?}
JobCreated      = {job_id}
JobList         = {jobs: [Job]}
Estimate        = {cards, moves, seconds, unavailable: [Unavailable], not_owned: [{name, count}],
                   already_on_tray: [{card_id, scryfall_id}]}
Unavailable     = {scryfall_id, name, count, reason: "checked_out" | "missing" | "not_retrievable" | "not_connected",
                   check_seconds?}
SearchResult    = {count, rows: [SearchRow], next?}
SearchRow       = {scryfall_id, name, set, collector_number, in_machine, checked_out, missing, not_retrievable,
                   not_connected, printing_sure, printings_possible}
CopyList        = {copies: [Copy]}
Copy            = {card_id, scryfall_id?, place: "pocket" | "checked_out" | "missing" | "retrieved_tray" | "reject_tray",
                   pocket_id?, deck_id?, outcome: "exact" | "name_only" | "user" | "none", photo_url?}
Printing        = {scryfall_id, name, set, collector_number}
PrintingList    = {count, rows: [Printing]}
IdentityRequest = {scryfall_id}
Identity        = {card_id, scryfall_id, name, printing_sure, source}
WriteOff        = {card_id, written_off_at}
DeckList        = {decks: [DeckSummary], missing_cards: [MissingCard], printing_list: [Printing]}
DeckSummary     = {deck_id, name, cards, out_since}
Deck            = {deck_id, name, out_since, copies: [Copy], printing_list: [Printing]}
MissingCard     = {card_id, scryfall_id?, name?, last_pocket, lost_at}
ReviewQueue     = {count, matching, items: [ReviewItem], printing_list: [Printing], next?}
ReviewItem      = {card_id, photo_url?, outcome: "name_only" | "none" | "exact", reason, guess?, candidates}
ReviewAnswers   = {answers: [{card_id, scryfall_id}]}
ReviewCount     = {count}
AttentionList   = {items: [AttentionItem]}
Answer          = {choice, column?}
PocketList      = {items: [PocketRow]}
PocketRow       = {pocket_id, role: "storage" | "input" | "output" | "reject" | "scratch", column, k, level, row, count,
                   state: "ok" | "suspect" | "uncalibrated" | "absent", cause?}
Settings        = {screen_dim_after_s}
CalibrationRecord = {r_eff?, calibrated_at?, level_cal: [{level, dz}], pocket_cal: [PocketCal], camera: CameraCalibration,
                   last_stop?: {job_id, pocket_id?, message, stopped_at}}
CameraCalibration = {calibrated, taken_at?, why?: "not_taken" | "unreadable" | "picture_size" | "settings",
                   changed?: ["px_per_mm" | "exposure_us" | "gain" | "lens_position" | "level_offset_mm" |
                              "station_dx_mm" | "station_dy_mm"]}
PocketCal       = {pocket_id, dx?, dy?, top_z?, floor_z?}
```

- **Job kinds** (`JobRequest.kind`) and what each can be refused with, besides `invalid`:

  | `kind` | Fields | Refused with | What it does |
  | --- | --- | --- | --- |
  | `intake` | — | `busy`, `tray_open`, `cover_open`, `needs_attention`, `machine_fault`, `wall_changing`, `wall_full`, `reject_tray_full`, `camera_uncalibrated`, `no_card_data`, `wall_uncalibrated` | Reads and files every card on the feed tray; ends `input_empty` |
  | `retrieve` | `wanted` (each a `scryfall_id` or a `name`, and a `count` of 1 or more) or `decklist` (the pasted text, parsed by the service: section 2e), `deck_name` optional | as intake, without `wall_full`, `reject_tray_full`, `camera_uncalibrated` and `no_card_data`, with `retrieved_tray_full` | Brings the cards out to the retrieved tray; the estimate first, always (`POST /jobs/estimate`, the same body) |
  | `calibrate` | `what`: **`full`** (T-0098's full calibration: every pocket with a floor, the station from its bin's fit, both levels), **`bin`** with `column` and `level` (that one bin's pockets; the cup's radius and the levels' heights are kept from the record, a level only ever raised), or **`camera`** ("Calibrate the camera": the station calibration of ICD-06 section 1a, below). Nothing else is a `what`: ICD-03 section 6's *restore* the service does by itself before each count (T-0323), and its *verify* is not built and would be added as any change to a frozen document is (T-0491) | as intake, without `wall_full`, `reject_tray_full`, `camera_uncalibrated` and `no_card_data`; neither `full` nor `bin` is refused with `wall_uncalibrated`; `camera` also `retrieved_tray_full` | ICD-03 section 6 through the service's motion port (`software/service/calibration.py`; `Machine.calibrate_wall`). `full` and `bin` need the wall counted, and count first if it is not, or if the firmware has lost its count since (a restart nobody reported; T-0281). The job ends `finished` with the record in `GET /calibration`, or `failed` with `stopped_because` `calibration_stopped` and `message` naming the pocket and why (ICD-03 section 6 (b) step 5) |
  | `add_column` | — | as calibrate `full` | "Add a column" (ADR-0027 section 3): the retriever parks in the tower and holds; an `add_column` item (2b) says what to do; the job waits for the cover loop to close, then counts, calibrates and touches the new column (`STATE_MACHINE.md` section 11) and ends with the new `wall` |
  | `check_columns` | — | as calibrate `full` | Calibrates and touches every `uncalibrated` column and every pocket doubted for `wall_changed`. Like `calibrate` it needs the wall counted, and counts first if it is not, or if the firmware has lost its count since (a restart nobody reported; T-0242), so what it touches is read after the count. What it calibrates (the uncalibrated columns and the third pocket column before each, ADR-0027 Amendment 1) is read from the catalog each time it runs. The service starts it by itself after any count that finds a column `uncalibrated` (the start-up count, a job's first cycle, the cover loop closing, after a fault; T-0226), and after a `column_missing` answer `taken`. A check whose calibration stopped twice in a row (`CHECK_TRIES` 2 `[assumed]`, T-0265) is not started by itself again until a person changes the wall or the service restarts: the column stays `uncalibrated` and Setup offers "Check the column again", which is this request |
  | `empty_column` | `column`: 2 or more (the starter does not come off) and `ready` | as calibrate `full`, and `wall_uncalibrated`, and `wall_full` before anything moves when its cards do not fit | "Empty a column" (ADR-0027 section 6): moves the column's cards to free pockets in the other ready columns (`Machine.empty_one`, the reference choice of pockets), then **parks in the tower and holds**, as `add_column` does, and only then says that the column can come off, with a `take_column_off` item (2b). The job waits for the cover loop to open and close, counts, and works out by touch which column went (2b, "One answer when a column has come off"). A column that is empty already is not an error: the job parks at once. A cancel at that point leaves the column on the wall, empty and in use again (T-0361) |

- **"Calibrate the camera"** (`calibrate`, `what: "camera"`; `Machine.calibrate_camera`, T-0295). The person puts **five
  or more different cards** on the feed tray (`recog.CALIBRATION_CARDS`, ICD-06 section 1a), with the retrieved tray
  empty. The machine photographs the empty station, then five cards one after another, looking for the lens's focus on each, each set down on
  the retrieved tray, then the empty station again at that focus (about two minutes in all `[derived from assumed]`, T-0547); the person takes them from there and may feed them again to file them. They are not catalogued and no `results`
  list them; `done` counts pictures, `total` is 5. It ends `finished` with `camera.calibrated` true, or `failed` with
  `calibration_stopped` and `message`: the feed tray ran out, a picture shows no card or one far from the others, a card had no sharpest focus, or a
  setting changed meanwhile. A calibration that does not finish leaves the earlier one in use. Do it after the first `full`, which
  moves the station's level and offset and so ends the camera's calibration (`why` `settings`); a later `full` that finds the
  level within 0.15 mm and the offset within 1.0 mm each way of where they were leaves it in use (ICD-05 3.12, T-0390, T-0325).
- **`CameraCalibration`**, in `Status` (2a) and `CalibrationRecord`: `calibrated` is whether cards may be read at the
  photo station now; `taken_at` when the stored one was taken. When false, `why`: `not_taken`; `unreadable` (its file is
  missing or damaged); `picture_size` (the camera's pictures changed size: found by a picture, which ended in the fault
  `sensor_failed`); or `settings`, with `changed` naming what differs from when it was taken: `px_per_mm`,
  `exposure_us`, `gain`, `lens_position`, `level_offset_mm`, `station_dx_mm`, `station_dy_mm` (ICD-06 section 1a). The service never retakes one by
  itself, since it needs cards on the feed tray: the app asks, with the same button for every `why`.
- **`Estimate`** (T-0360) is the retrieval as it would go from here with nothing going wrong: the job plans with the same code
  (`software/service/retrieval.py`), so `cards`, `moves` and the copies are those the job starts with. It can be asked for at any time, also
  during a job. `seconds` prices each move from where the head then is and how high both stacks are, with the twin's clock
  (`simulation/twin/movetime.py`): the speeds in `machine.cfg` and the waits in `params.py`, all `[assumed]` until B-002 measures them, no
  retries, no counting; the `HOME` before the first move and after every 100 is in it (T-0489), and so is the firmware's look at the track on every fifth
  level change with an empty cup (ICD-03 section 4; T-0569). So it is `[derived from assumed]`, and the screen should say "about". `unavailable` lists each card that cannot be brought out, with why: `checked_out`, `missing`,
  `not_retrievable` (in a suspect pocket; `check_seconds` is what a check would add, 31 s for each card in the pocket
  `[derived from assumed]`; without it, the card lies on the reject tray and is taken from there by hand) or `not_connected` (in an
  `absent` or `uncalibrated` column, ICD-05 3.10: put the column back, or let its check finish). `already_on_tray`:
  wanted cards already on the retrieved tray, which the job brings out no second time (review of T-0174); they count towards the list. A card there that no list wanted, left by a job
  that ended before it could take a double back, goes back to storage first: `moves` and `seconds` count that, `cards` does not (T-0402). Of the copies that
  cannot come out, only as many are listed as the list is short of, the soonest mended first (the order above from `not_retrievable`,
  then `not_connected`, `checked_out`, `missing`); what no copy exists for is `not_owned`.
- **Which copies a retrieval takes** (T-0360): the easiest to reach, two wanted cards in one pocket sharing a dig. A `scryfall_id` is served
  before a name, and a copy whose printing is sure before one that is a best guess. A `wanted` name is compared as a search compares it
  (capitals, accents and curly quotes make no difference); a front face alone will do; a name nobody knows is `not_owned`, not an error.
- **`Copy.place`** says where a copy is, with `pocket_id` for each that is in the machine, trays included; `Copy.outcome` is
  its identification (ICD-06's `exact`, `name_only` or `none`, or `user` once a person has set it). `photo_url` is the machine's own
  photo of it, when one was kept (2f). A card that was never identified has no `scryfall_id`; a `MissingCard` then has no
  `name` either.
- **`printing_list`** (T-0351) names each printing the rest of the answer gives only as a `scryfall_id` (a copy's, a missing card's, a
  review item's `guess` and `candidates`), once each, in no order: the app writes "STA 10" beside an id without asking anyone else.
- **Pages** (T-0383). `GET /cards` and `GET /review` send at most `limit` rows, 1 to 100, 50 unless asked `[assumed]`. When there are more,
  `next` is there: the same request with `after=<next>` gives the page after it; without `next` this page is the last. A page starts after a row
  that is named, not at a number of rows, so nothing that is filed, answered or taken out in between shifts it: **a row that is there throughout
  comes exactly once**. One that joins in front of the pages already sent (a new name earlier in the alphabet, an old card fed in again) is seen when
  the list is asked for again; the total then differs from the one before. `SearchResult.count` and `ReviewQueue.matching` are the rows in
  all, on every page. `next` is text the app sends back as it came and never reads; what it names may have left the list since.
- **`ReviewItem.reason`** is one to three sentences for the screen, never parsed: what is known, then why no more is, from ICD-06's `reason` as `ident_log` keeps it
  (ICD-05 3.4; the words are `catalog_read.WORDS`). A card read before T-0383 has the first part only. `outcome` `exact` is a card whose printing is known (a person
  named it, its pocket was obstructed, or a check of its pocket could not read it and it goes by its place, ICD-05 3.4, T-0532) and that the catalog still has on the reject tray: no question to answer, only a card to feed in again (of the last kind `reason` asks to
  say so if it is another card). Once the reject tray was emptied none of its cards is
  listed (T-0382): the service looks at the tray when it is shut. A card whose printing or name is known is then `checked_out` with no `deck_id`, and
  is the same card, with the same `card_id`, when it is fed in again; one the camera never read leaves the catalog, and is a new card then.
- **The export files** (T-0441). Both come as a download: `Content-Disposition: attachment`, named `card-catalog`, or after the deck in plain
  letters. `deck_id` that is no deck with a card out is `not_found`, as for `GET /decks/{deck_id}`. The CSV's columns are `Count`, `Name`,
  `Edition` (the set's code), `Condition`, `Language`, `Foil`, `Collector Number` and `Scryfall ID`. A third party's copy of Moxfield's rules
  says that it finds columns by name, whatever their order, and wants a condition and a language on every row
  `[verified: https://gist.github.com/Jerakin/24be913c6106546136c45d1d028f9af9, 2026-12-25]`; neither is tracked (R5), so each row says
  `Near Mint` and `English`, and `Foil` is empty. That Moxfield reads the other columns this way is `[assumed]` until a real file goes through it.
- **`CalibrationRecord`** (`GET /calibration`): `r_eff` the cup's effective radius, `level_cal` each level's travel
  height offset `dz`, `pocket_cal` each pocket's centre offsets `dx`/`dy` (what the firmware holds as `p<id>_dx`,
  `p<id>_dy`), land `top_z` and kept `floor_z` (ICD-05 3.11; mm, ICD-03's Z), `calibrated_at` the last job that
  finished. `last_stop`: the last calibration job that stopped (`calibration_stopped`, 2d), until one of its own sort, the wall's or the
  camera's, finishes; it survives a restart (T-0351). `pocket_id` when it stopped at one pocket; Setup shows it in ICD-01's words. Null fields are ones no calibration has measured yet.
- **`PocketRow`**: `role` ICD-05's (`storage`, `input`, `output`, `reject`, `scratch`); `count` the cards in it;
  `state` ICD-05 `pocket_state` and 3.10; `cause` from `pocket_check_log` (ICD-05 3.6) when `suspect`.
- **`Settings.screen_dim_after_s`**: seconds without a touch before the machine screen's backlight dims, default
  300 `[assumed, ADR-0025]`. Also in `Status`.

### 2a. `GET /status`

```
Status = {
  state: "starting" | "idle" | "running" | "waiting_for_person" | "tray_open" | "fault",
  fault_cause?, fault_message?,
  job?: Job,
  last_job?: {job_id, kind, state, ended_at},
  counts: {stored, checked_out, missing, review, attention},
  trays: [Tray],
  covers: {closed, opened_at?},
  pockets: {storage, suspect},
  wall: Wall,
  camera: CameraCalibration,
  card_data: CardData,
  screen_dim_after_s,
  version: {service, app, index}
}
CardData = {loaded, why?: "none" | "unreadable" | "mismatched" | "format", date?, printings?}
Tray = {tray: "feed" | "retrieved" | "reject", pocket_id, seated, cards_estimate, full,
        state: "empty" | "holding" | "ready_to_empty" | "open"}
Wall = {columns, counted, travel_mm, column_states: [{column, state: "ready" | "uncalibrated" | "absent",
        storage_pockets, capacity, cards}], capacity: {storage_pockets, cards, planned, filed, free}, not_connected,
        ask_which, calibration_lost?: {since, cause: "track_stalled" | "track_not_found", waits_for_person}}
```

- **`state`** maps the service's states (`STATE_MACHINE.md` section 4): `BOOT`/`RECOVER` → `starting`; `IDLE` with
  no job → `idle`; a cycle under a job → `running`; `JAMMED`, `LOOSE`, a tray held over, an open `retrieved_tray`, `reject_tray`
  or `cover_open` prompt, `COVER`, the retriever parked for "Add a column" or "Empty a column" → `waiting_for_person`; `TRAY_OPEN` → `tray_open`; `FAULT` → `fault`. `fault_cause` is set
  only in `fault`, one of section 2c. **`fault_message`** goes with two of them (T-0349): for `shutdown` it is Klipper's own words
  (`state_message`, ICD-03 section 3 c), for `wall_count` the service's `wall_error`. Several lines, for a person, never parsed; the app
  shows the first line that is not empty under its own text for the cause. Absent when nothing is known beyond the cause. `WALL` (a count, a check, a calibration) → `running` under a job, else `starting`:
  start-up's, or after the covers closed; but `running` while the service looks at the retrieved or reject tray that was just closed
  (T-0342, T-0382), job or none. A job other than a retrieval goes on beside an open `retrieved_tray` prompt, and one other than an intake beside a
  `reject_tray` prompt, and shows `running`; the item is counted in `attention`. `job` is the running or paused job, null when none; `last_job` the last one
  that ended, null before the first.
- **`trays`**, one per tray, feed first. `state`: `holding` — cards were delivered by a job still running;
  **`ready_to_empty`** — the retrieval ended and its cards wait to be taken (the Retrieve screen's "Ready: 2 cards in
  the retrieved tray"); `open` — the tray is out. `cards_estimate` is the pile's last touched height ÷ 0.305 mm a
  card `[verified: https://mtg.wiki/page/Card, 2026-12-01, via params.py]`, rounded, and `null` once the tray has been
  opened, until it is touched again (the service forgets the height, `STATE_MACHINE.md` section 4). The screens print
  it as "about N". The feed tray's cards are not in the catalog, so its `state` is `empty` only when a touch found it so and
  `holding` otherwise, `cards_estimate` null saying "not known yet"; the other two go by the catalog while the estimate is
  null, and the reject tray's cards are `ready_to_empty` too when no job runs (T-0341). `full` is true at the tray's `capacity` (ICD-05 `pocket.capacity`, 100 `[assumed]`).
- **`covers.closed`** is the cover loop (ADR-0018, ICD-02 section 6, `^PA0`), read by the service from the firmware's
  `gcode_button cover_loop` (ICD-03 section 2: `RELEASED` closed, `PRESSED` open) through Moonraker's status
  subscription, and once at start-up (`STATE_MACHINE.md` section 12, T-0261): `true` when the loop is whole, `false`
  when it is open, **`null` while the firmware cannot be read** (starting, shut down, not answering). **Open does not
  only mean a cover is off**: the loop is one pair of wires through every lid and back cover, every column joint and
  the end cap, so it also opens for a column joint pulled apart, the end cap off, or a broken wire or contact (ICD-02
  section 6), and it cannot say which. While it is `null` the app treats covers as on and skips the "put the cover
  back" step; the service sends nothing that moves until it reads `true`. `opened_at` is when it last opened, while
  it is open.
- **"Put the cover back" says what else opens the loop.** Every prompt step that asks for a cover back (the jam, the
  loose card, `cover_open`, `add_column`, `take_column_off`) is followed, while `covers.closed` stays `false` after the person says it
  is on, by: "Still open. Check that every lid and back cover is down, the end cap is on, and every column is pushed
  up against the one before. If all are, a wire or a contact may be broken: the user manual, chapter 8, says how
  to find it." The answer buttons stay grey until the loop closes (`409 cover_open` otherwise).
- **`counts`**: `stored` is the cards in storage and scratch pockets, a column that is not connected included; `checked_out`,
  `missing` and `review` are the ICD-05 views; `attention` the items `GET /attention` would list, one for each suspect
  pocket but one whose jam is open (2b, T-0359). `pockets.storage` leaves out columns not on the wall (T-0341).
- **`counts.missing`** is the ICD-05 `missing` view's size. **`pockets.suspect` = 0 means "no doubt recorded", not
  "verified"**: a card moved by hand stays unmarked until the next touch there (finding T-0176). No screen says
  "verified" from it.
- **`wall`** (ADR-0027, T-0170; `software/service/wall.py` `capacity`, `Machine.wall_status`):
  - `columns`: columns on the wall now (2 to 4; 0 on a new machine until its first count has ended, T-0341); `counted` false while the count is unknown (the cover loop opened
    and has not closed, the firmware restarted and the service has not yet counted again (T-0233), or a `wall_count`
    fault). The service reads the firmware's own count for it (ICD-03 section 2 `_CC.wall_columns`), so `counted`
    turns false as soon as the firmware has restarted, even one nobody reported (T-0235); `travel_mm` the last
    `MEASURE_WALL` travel, for Setup.
  - `column_states`: one per column the catalog knows, from 0 at the tower: `state` is ICD-05's `column_state`:
    `ready`, `uncalibrated` (counted, not yet checked: nothing is filed there), `absent` (in the catalog, not on the
    wall: "not connected"); `gone` columns are left out. `capacity` there is that column's cards at
    `pocket.capacity` each, a number; `cards` the cards filed in it. The app words columns from 1 ("column 3"), as
    in 2b.
  - `capacity`: storage pockets of the `ready` columns only, and their cards at `pocket.capacity` each (17, 29, 41
    pockets; 1,700, 2,900, 4,100 cards at two, three, four columns `[derived from assumed: ADR-0027 section 7, 100 a
    pocket]`); `planned` is 85 % of `cards`, the fill the architecture plans for `[assumed]`; `filed` the cards in
    them; `free` = `cards` − `filed`. A suspect pocket stays in: doubt is temporary.
  - `not_connected`: cards in `absent` columns. `ask_which`: when a middle column could have been the one taken
    off, the columns the person may name (the `column_missing` item, 2b); empty otherwise. Read from the catalog
    (ICD-05 3.10), so a restart between the question and the answer asks it again; empty once a person answered
    `taken` (T-0226).
  - `calibration_lost` (T-0390): there while every pocket's calibration counts as lost, because the cart jammed and may have been
    pushed out of line; left out otherwise. `since` is when that was found, `cause` how. **No card is moved until the whole wall
    is calibrated again**, which takes about 10, 16 or 22 minutes at two, three or four columns `[computed from assumed:
    lanes/fw/calibration_sim.py; ICD-03 section 6 (b)]` and needs nobody. The service does it by itself: a running job goes on after it (its `state` stays
    `running`, its `done` stands still), and with no job running it is a `calibrate` job of its own. `waits_for_person` turns true
    when it will not: it began twice since a person last started a job, or a person cancelled it or asked for one themselves.
    A restart of the service gives it its two tries again. The app shows, by `cause` and `waits_for_person`:

    | `cause` | What happened | `waits_for_person` false | `waits_for_person` true |
    | --- | --- | --- | --- |
    | `track_stalled` | "The cart got stuck on its way, so the machine no longer knows exactly where its pockets are." | "It is measuring them again. This takes up to 30 minutes, and your cards stay where they are." | "Look along the track for what stopped it: a card, a cable, a loose part. Then press Calibrate the wall." |
    | `track_not_found` | "The cart could not find its home switch, so the machine no longer knows exactly where its pockets are." | the same | the same |
  - **A machine that was never calibrated** (T-0426) has no `calibration_lost`: there was nothing to lose. Its columns are `ready`, and every job
    that moves cards is refused `wall_uncalibrated` until each pocket of the `ready` columns has an offset on record (`dx` in `GET /calibration`'s
    `pocket_cal`; ICD-05 3.11). The service does not begin that calibration by itself: a person empties the trays first and then starts it. The
    app shows the refusal's `message`, which says so, with the button that starts `calibrate` `full`.
- **`version`**: `service` and `app` are the release's version strings (`app` is that of `software/app/web`, which the service serves at `/`, `/app.js` and `/app.css` beside this API; ADR-0030); `index` is the card-data release the
  recogniser uses, `index-YYYYMMDD` (ICD-06 section 5, finding T-0108): worked out from the installed manifest each time
  the index is loaded, and the empty string with no card data or a manifest that names no date. Shown under Setup.
- **`card_data`** (`card_data.CardData.status`, T-0324): `loaded` is whether the service has an index to read cards
  against. `date` (YYYY-MM-DD) and `printings` are the Default Cards file it was built from and how many printings it
  holds; Setup shows both. When false, `why`: `none` (nothing is installed), `unreadable` (a file is missing or
  damaged), `mismatched` (the two files are not of one release) or `format` (made for another version of this
  software). Every one has the same way out: run the install again, then restart the service.

### 2b. Attention items (`GET /attention`)

```
AttentionItem   = {id, kind, opened_at, closed_at?, job_id?, where?: Where, cover?: Cover, choices,
                   detail: AttentionDetail}
Where           = {pocket_id?, column, k?, level?, row?, near?}
Cover           = {kind: "lid" | "back", column}
AttentionDetail = {card?, cause?, cards?, reverify_seconds?, tray?: "feed" | "retrieved" | "reject", check_first?, holding_card?,
                   cards_estimate?, job_id?, opened_at?, steps?: ["cap" | "base" | "bins" | "frame" | "lid"], absent?, column?,
                   ask_which?, card_held?, sensor?: "vacuum" | "camera" | "tray_switch", message?}
```

A job that needs the item answered is paused (`state: "waiting_for_person"`) until it is. `closed_at` is set only on
the `attention` event that says the item closed, and in the answer to the `POST` that closed it. `AttentionDetail` holds the
fields of the table's last column; an item carries only its own kind's.

**What an item is** (T-0359, `software/service/attention.py`):

- **`id`** is opaque and names one occurrence. It stays the same while the item is open and is never used again: the next jam, or
  the same fault coming back after `fault_cleared`, is another item. A jam, a loose card, a suspect pocket and a missing column
  keep theirs across a restart of the service; `opened_at` of a jam or a loose card is then the restart's.
- **Order**: what the machine waits for first, then `column_missing`, then suspect pockets.
- **A jammed pocket is one item, `jam`,** though the pocket is suspect too. If the check after the answer disagrees, its
  `suspect_pocket` item is listed then.
- **An answer that moves the machine may take minutes** (a recovery, a count). The `POST` does not wait for that: it returns the
  item, still open, and the list and `/status` say how it goes on. A second answer meanwhile is accepted and changes nothing.
  An answer that led to something else (a fault cleared, then a loose card found) closes its item, and the new one is listed.
- **Stop now wins over an answer** that was sent before it and has not begun: `machine_fault`, the machine ends in `fault`
  (`stopped`) and nothing has moved. The item answered is asked again after that fault is cleared, if it still stands. An answer that
  only writes the catalog (`pocket_is_right`, `gone`, the tray's `put_back`) is kept.
- **`reverify` starts a job** (T-0366; 2d says how it goes): the `POST` answers with the item, still open, and `/status` `job` is the
  re-verify. The item keeps its `id` while the job empties the pocket and closes when the pocket is verified, before its cards are put back.
- **A doubted tray offers `pocket_is_right` only**, and no `reverify_seconds` (T-0366): a person sees the cards on a tray without the
  machine, the feed pile has no catalog, and a card the camera cannot read would go from the reject tray to the reject tray.
- **A card held over an open tray** (T-0377): `tray_open` takes no answer; the tray's switch closes it, and the card is then set down within
  seconds. The job waits meanwhile. If the job is cancelled or the service restarts, the item stays (after a restart with a new `id`) and
  the card still goes onto the tray. It is only for the tray the card is going to, so never for the feed tray.
  Stop now drops the card: `fault` takes the item's place, and `loose_card` or `jam` follows `fault_cleared`.

**Where to look.** `where` gives the pocket by ICD-01 section 2's integers (section 1): `column`, `k`, `level` (0
bottom, 1 top), `row` (0 rear, 1 front). `cover` is the cover to lift, one lid and one back cover per bin column
(ADR-0027, ICD-01 joint frame), **chosen by the service, so the app never computes covers from pocket ids**. Level 1
is reached through the lid, level 0 through the back cover (ADR-0018). For a `loose_card`, `where` has only a
`column` and `near: true` (where the card fell is not known): the column the card was going to, or came from if that was not
decided yet, and `cover` is its **back cover** (T-0497): from there a hand reaches the pocket walls of both levels and the
trough (ADR-0018, "Reaching a dropped card"). The app words `cover` with the column counted from 1: "the lid over column {}" or
"the back cover behind column {}". For an item without `cover` it names no cover.

| `kind` | Opened when | `choices` | What the service does with the answer | `detail` |
| --- | --- | --- | --- | --- |
| `jam` | `JAMMED`: a card lodged in a pocket mouth; the retriever parks in the tower and holds its motors (ADR-0018) | `pushed_in`, `taken_out` | Waits for the cover loop to close, then `HOME` (T-0489) and **one touch** to check (`STATE_MACHINE.md` section 5); if it disagrees the pocket stays suspect and the job carries on round it. On a tray that was put back since its last touch, the source is touched as well and the cup tries to pick from the tray; a tray still out is refused `409 tray_open` (T-0364) | `{card?}`: the `card_id` that jammed, if catalogued |
| `loose_card` | `LOOSE`: the vacuum was lost where no pocket could catch the card; motors released; the card is now missing | `looked` | Waits for the cover loop to close, then `HOME`. **No touch checks this answer**: found or not changes nothing for the service (a found card comes back through the feed tray, ICD-05 3.7) | `{card?, tray?, check_first?}`: the `card_id` that was carried, if catalogued; `tray`, `retrieved` or `reject`, if it was on its way to that tray, where it most likely lies (T-0364): on top of its cards, or, when that tray was out as the card fell (Stop now while the card was held over it), in the tray's bay, under or behind it (T-0397). The app names both places; `check_first`: see "When a card may be fed in again" |
| `suspect_pocket` | A pocket became suspect (ICD-05 3.6) | `pocket_is_right`, and for a storage or scratch pocket `reverify` | `pocket_is_right` appends `verified` (cause `user`); `reverify` starts a `reverify` job (refused `busy` while a job runs: the item stays open) | `{cause, cards, reverify_seconds?, tray?, check_first?}`; `tray` names a doubted tray and is absent for a pocket of the wall; `check_first`: see "When a card may be fed in again"; `cause` is `pocket_check_log.cause`: `height_mismatch`, `jam`, `obstructed`, `pick_failed`, `spread`, `fault`, `user`, `wall_changed`, `reverify_stopped`, each with a sentence for the screen |
| `tray_open` | A tray opened **while a card is held over it** (`STATE_MACHINE.md` section 4, `TRAY_HELD`), on its way there or above it. A tray out between cycles is `state: "tray_open"`, not an item | none: closing the tray answers it | Sets the card down once the tray is seated | `{tray, holding_card}`; `tray` is `retrieved` or `reject`; `holding_card` is always true. No `where` and no `cover` |
| `retrieved_tray_not_empty` | The retrieved tray was opened and closed (or the service started) with delivered cards on it, and it is neither empty nor as it was: cards were partly taken (`Machine.look_at_tray`, T-0342). *Empty* is a touch within 0.55 mm of the floor **and** three tries to pick that bring no card up, because a tray's floor moves by more than a card at each seating (ICD-05 3.8); *as it was* is `STATE_MACHINE.md` section 8. An empty tray opens no item: its cards become `checkout` rows. A look that failed opens one too, without `cards_estimate` | `took_all`, `put_back` | `took_all`: touches again (the person was asked to take the rest); an empty tray makes every delivered card a `checkout` row (deck from the job), anything else keeps the item open. `put_back`: nothing moves or changes; the cards stay delivered. Opening the tray again closes the item, and closing it looks again. Until it closes, no card is moved to or from this tray; other moves go on | `{cards_estimate?, job_id?}` |
| `reject_tray_not_empty` | The same for the reject tray (T-0382): it was opened and closed (or the service started) with cards the catalog has on it, and it is neither empty nor as it was. An empty tray opens no item: each card known by printing or name becomes a `checkout` row, each never read a `remove` row (ICD-05 3.5) | `took_all`, `put_back` | As above, for this tray. Until it closes no card is taken from the feed tray and an intake waits; every other move goes on, one that ends on the reject tray because its pocket is blocked included | `{cards_estimate?, job_id?}`; `job_id` the job that put the top card there |
| `cover_open` | The cover loop opened while a job runs, with no prompt asking for it (`STATE_MACHINE.md` section 12: not a jam, loose card or fault prompt, not "Add a column" or "Empty a column" once parked). Between jobs an opening opens no item (2a shows it) | `nothing_moved`, `cards_touched` | The job is paused where the firmware stopped it: a card on the cup stays held, pump on. The answer is taken only once the loop is closed (`409 cover_open` before). Then the service homes, counts, finishes the cycle in flight (section 7 of `STATE_MACHINE.md`) and **touches every storage pocket that holds cards** before the job's next cycle, because the loop cannot say which cover was lifted (2a) `[assumed: T-0219, T-0261]`; a pocket that disagrees twice becomes suspect (`height_mismatch`) and is offered for a re-verify. `cards_touched` also sends the app to the wall map (`GET /pockets`, Setup) so the person marks the pockets whose cards they moved (`POST /pockets/{pocket_id}/suspect`): a touch finds a card added or taken, not two cards swapped in place | `{opened_at}` |
| `add_column` | An `add_column` job has parked the retriever (ADR-0027 section 3, steps 2 to 5) | none: the cover loop closing answers it | Counts, calibrates and touches the new column; closes the item; the job ends with `results: [{column, state}]` | `{steps}`: `["cap", "base", "bins", "frame", "lid", "cap"]`, words for each step in the guide |
| `take_column_off` | An `empty_column` job has emptied its column and parked the retriever (T-0361) | none: the cover loop closing answers it; `POST /jobs/{job_id}/cancel` is "Leave it on" | Counts, touches what may have moved, closes the item; the job ends with `message`. Then `column_missing` asks its one question | `{column, steps}`: the emptied column; `["cap", "lid", "frame", "bins", "base", "cap"]`, `add_column`'s steps backward (ADR-0027 Amendment 3) |
| `column_missing` | A count found fewer columns than the catalog (ADR-0027 section 6) | `put_back`, `gone`, and when `wall.ask_which` is not empty `taken` with `{column}` from it | `put_back`: nothing until the count rises (the column comes back `uncalibrated` and is checked). `gone`: its cards become missing (`column_gone`, ICD-05 3.10); the item closes. `taken`: the catalog follows the columns that shifted (`column_shift`), then a `check_columns` job touches them | `{absent, cards, ask_which}`; `absent` is a list of columns |
| `fault` | `FAULT` (section 2c) | `fault_cleared` | Runs recovery from the journal (`STATE_MACHINE.md` section 7): it finishes the cycle, or ends in `fault` again with the same or a new cause | `{cause, card_held, sensor?, message?}`; `message` as `Status.fault_message` (2a); `card_held` true when a card is on the cup with the pump on |

**One answer when a column has come off** (T-0361). A count finds how many columns there are, not which one went, so from four
columns a `column_missing` item normally asks twice: which one (`taken`), then whether it is gone for good. After "Empty a
column" the job answers the first by itself, because the emptied column is bare and the others are not: it touches the pockets
that may have moved, first as if the last column had gone, and, if that is not what stands there, as if the emptied one had
(`column_shift`). `column_missing` is not listed while the job does this. What is left is `put_back` or `gone`, with no card in
question. It asks twice still when a column comes off without "Empty a column", when the job is cancelled or the service
restarts before the touches end, and when the emptied column was the last one but another was taken off.

**The words of the two items.** Column numbers are from 1 for a person. `{n}`, `{cards}` and the columns come from `detail`.

| Item | Title | Text | Buttons |
| --- | --- | --- | --- |
| `take_column_off`, while open | Column {n} can come off | "Column {n} is empty, and the retriever is parked out of the way. Leave the power on. Take off the end cap, then column {n}, and push the end cap back on. The machine starts to move by itself once the end cap is on." | **Leave it on** (cancels the job); none for "done" |
| `column_missing`, `ask_which` empty, no cards | A column is off | "The wall has one column fewer. No cards were in it. Is it coming back?" | `gone`: **It is not coming back** · `put_back`: **I will put it back** |
| `column_missing`, `ask_which` empty, with cards | A column is off | "The wall has one column fewer, and {cards} cards are in the column that is off. Put it back at the right-hand end to use them." | `put_back`: **I will put it back** · `gone`: **It is not coming back**, then once more: "{cards} cards will be listed as missing." |
| `column_missing`, `ask_which` not empty | Which column did you take off? | "The machine counts one column fewer but cannot tell which one went. Columns count from the lift tower." | `taken`: one button for each of `ask_which`, **Column 3**, **Column 4**; `put_back`: **I will put it back**. `gone` is not shown until this is answered |

With more than one in `absent`, "one column fewer" is "{number} columns fewer" and "it" is "them". `put_back` changes nothing
(the table above), so the app may fold the item away after it; the count that finds the column again closes it.

**When a card may be fed in again** (T-0431). After an interruption with two cards on the cup the service knew of one. Until the pocket
they came from is checked, the catalog still lists the second one there. Fed in before the check, that card is filed as a new card,
and the check then lists the old one as missing: reported, but no card is lost. Intake does not match a card against what a doubted pocket
lists, because a second copy of the same printing, common for basic lands, would then empty that pocket's list. So the screen asks the person to wait.
`check_first` is the number of doubted storage and scratch pockets that list at least one card. It is on a `loose_card` item and on a
`suspect_pocket` item with a `tray`, and absent when it would be 0. It is advice: no answer and no job is refused by it.

| Item | Words added |
| --- | --- |
| `suspect_pocket` with `tray` | Title "Check the {tray} tray". "The machine lists {cards} cards on this tray. If that is not what lies there, take every card off and push the tray in. Then say it is right." Button: **The tray is right** |
| the same with `check_first` | "Keep the cards you take off until the pocket that is not trusted is checked. Fed in before that, one could be counted twice." |
| `suspect_pocket` without `tray`, `cards` over 0 | "If you hold cards that came out of the machine, keep them until this pocket is checked. Fed in before that, one could be counted twice." |
| `loose_card` with `check_first` | "Another card may lie with it. Keep what you find until the pocket that is not trusted is checked, then put it on the feed tray." in place of "If you find it, put it on the feed tray with your next stack." |

With `check_first` over 1 the words are "until the {check_first} pockets that are not trusted are checked".

### 2c. Fault causes

`fault` carries one cause, the service's (`STATE_MACHINE.md` sections 4 and 8). The prompt names it in words and
says what to look at.

| `cause` | The service saw | The prompt asks a person to |
| --- | --- | --- |
| `switch_failed` | A touch that never tripped, or tripped before moving: the cup's contact switch cannot be trusted | Look at the cup switch and its wire, through the lift tower's lid; a card on the cup stays held |
| `home_failed` | `HOME` failed: the retriever did not reach a home switch | "Lift the lift tower's lid and take out anything in the way. Only if the retriever stands half out of the tower with its arm about 10 cm below the rim, slide it in by hand: turn the threaded rod beside its post until the arm stops against the bin above, turn it back a quarter turn, and slide the post gently into the tower until it stops. Never slide it before that: the cup may be down in a pocket. If it does not move, leave it: the user manual, chapter 8, says what to do when the retriever stands half out of the lift tower. Anywhere else, or with the arm at the very top, do not slide it. Put the lid back." The app shows these words. Why (T-0467): on the bottom level nothing is over the lift's home switch while the cart is half out of the tower (ADR-0020 Amendment 1), so the lift has pushed up against the first bin and only a person can end it. On the top level the switch does find the lids, and a cart slid in with the tower's lid off would press its lever against the side of the lift's stop (ICD-01 section 5) |
| `recovery_failed` | Recovery was refused 3 times in a row, counting the error that started it `[assumed: pickplace.py RECOVER_TRIES, STATE_MACHINE.md section 4]` | Look through the tower lid for a card, a loose part or a cable in the way. **If it comes back:** Stop now (`POST /stop`), then `fault_cleared` on the `stopped` that follows. Answering `recovery_failed` alone restarts nothing, because the firmware reads `ready`; this restarts the controller, homes and counts the wall again, and a held card drops and is looked for (T-0302). If it still comes back: turn the machine off and on, both plugs |
| `link_lost` | No answer from the controller (a timeout, a dropped connection) | "Check that the 24 V plug is in, at the left end of the lift tower, and press the button. If this comes back, pull that plug, wait ten seconds, put it back and press the button again. A card on the cup drops when you pull it. If it still comes back, the USB cable between the Pi and the controller board may be loose. Its end at the board is under column 2, which has to be opened with a hex key: the user manual, chapters 19 to 21, says how." The app shows these words. The 24 V plug comes first because a hand reaches it; neither end of the USB cable is in reach in the closed machine (ICD-02 section 7; T-0300, T-0463). Whether the last command ran is unknown; a held card stays held until that plug is pulled |
| `sensor_failed` | A read of the Pi's own sensors failed (`detail.sensor`: `vacuum`, `camera`, `tray_switch`) | Answer once, then check that sensor's cable, both plugs of the machine out: the user manual, chapter 8, says which plugs a hand can reach. When it is the camera and `camera.why` (2a) reads `picture_size`, the cable is fine: after `fault_cleared` the held card is set down on the reject tray unread, and the camera must be calibrated again |
| `cancelled` | The service's own call was cancelled; nothing physical went wrong | Nothing: the app may answer `fault_cleared` by itself (`STATE_MACHINE.md` section 8). Today's app does not: it says that nothing is wrong and offers the button (T-0463) |
| `stopped` | A person pressed Stop now (`POST /stop`), during a job or during the recovery after an earlier fault or a service start: nothing restarts the controller or homes until a person answers (T-0235) | Say when it is safe to go on; `fault_cleared` restarts the controller and homes, and a card that dropped becomes a `loose_card` item then |
| `shutdown` | The controller shut down by itself (ICD-03 section 3 c: lost contact with its board, a driver fault, an emergency stop from elsewhere), or did not come back after a restart, or shut down again during the recovery `fault_cleared` started (that one is not restarted for the person: T-0235); told by the firmware state (T-0184), with Klipper's words in `fault_message`: `Unable to connect` is a cable or power, `Unable to parse existing variable file` a file only a person can move (ICD-03 section 3 c) | "Check that the 24 V plug is in, at the left end of the lift tower, and press the button. That restarts the controller, which can take a minute and a half. If this comes back, pull that plug, wait ten seconds, put it back and press the button again. A card that was being carried drops, and the machine looks for it. If it still comes back, the USB cable between the Pi and the controller board may be loose. Its end at the board is under column 2, which has to be opened with a hex key: the user manual, chapters 19 to 21, says how. Only if the words above name a variable file, no plug or cable helps: that file has to be moved on the Pi first." The app shows these words, under the first line of `fault_message`. A card that was carried has dropped, or, if only the USB cable came out, drops when the controller is back. `fault_cleared` restarts the controller the way its state asks for (T-0349), homes and looks for the card. With the cable still out that takes 90 s, then the fault is back; `state` is not `fault` meanwhile |
| `wall_count` | `MEASURE_WALL` found no usable column count (`fault_message`, the service's `wall_error`): the end cap missing or its switch failed, a joint not pushed home (a travel off a whole number of columns), more than four columns, or a change of width on a catalog still numbered by row. Also after a firmware restart (a power cut, or one seen only as a lost connection: T-0235) when the count before recovery's touches fails, or a card was on its way to a pocket in a column no longer on the wall (T-0233) | Check the cap is on and every column is pushed up against the one before (put back a column taken off while the power was off); `fault_cleared` counts again and finishes the recovery |

Every cause has its "what to look at" in the app (`LOOK` in `software/app/web/app.js`) and the same words in the wireframes: `test_icd04_openapi.py` fails
when a cause is added here without them (T-0463).

All nine are the service's (`wall_count` since T-0170; `stopped` and `shutdown` since T-0184, `Machine.stop` and
`STATE_MACHINE.md` section 7). `test_pickplace.py` holds this table to every cause the service can end in. A dropped
card is found by the recovery `fault_cleared` runs, so its `loose_card` item comes after the fault is answered, not
beside it (T-0184).

### 2d. A job (`GET /jobs/{job_id}`, `job_progress` events)

```
Job       = {job_id, kind: "intake" | "retrieve" | "calibrate" | "add_column" | "check_columns" | "empty_column" |
             "reverify" | "tidy", what?: "full" | "bin" | "camera", column?, level?, state: "running" | "waiting_for_person" | "finished" | "cancelled" | "failed",
             started_at, ended_at?, done, total?, seconds_left?, feed_estimate?, results: [JobResult],
             stopped_because?, fault_cause?, message?}
JobResult = {card_id?, scryfall_id?, outcome?: "exact" | "name_only" | "none" | "delivered" | "already_on_tray" |
             "unavailable", placed?: "pocket" | "reject_tray", pocket_id?, column?, state?}
```

- There is no queue (section 1). `kind` is one of 2.1's, or `reverify` or `tidy`.
- **`what`, `column` and `level`** say what the job is about, as `JobRequest` (2.1) said it or the service did for a job of its own (T-0491): `what` for
  every `calibrate`, `column` and `level` for `what` `bin`, `column` for `empty_column`. Left out for every other job.
- **`waiting_for_person`** is also a job whose tray is out (`/status` `state` then says `tray_open`) or that met a fault: it goes
  on by itself once the tray is shut or the prompt answered (T-0352). A calibration or a check that was cut begins again.
- **A job does not go on after a restart of the service**, a retrieval included (T-0352, T-0360). The start finishes the card in flight and the
  job is `failed` with `restarted`; its `results` have that card too. What is left is asked for again. For a retrieval that is **the same
  request**: cards still on the retrieved tray count towards it, and no card dug out of the way into storage has to be moved again. Cards that a dig
  left in a scratch pocket are there, catalogued and retrievable, until the next retrieval or a `tidy` puts them into storage.
- **A retrieval** (`retrieve`, T-0360) plans one move at a time from the catalog. A card in the way goes to another storage pocket and stays there
  (`lanes/app/RECORD.md` decision 3); only while every pocket holds a wanted card does it wait in scratch. A pocket that comes into doubt, a lost
  card or a column that is gone does not end it: another copy is taken, and what has none is `unavailable` at the end. When the person takes only a
  part of the retrieved tray during the job, it waits (`waiting_for_person`, `/status` `state` the same) until that item closes. Cards
  taken during the job were delivered. **A cancel** first empties scratch, so no dig is left half done; if the job waits for a person it ends at
  once, and the next retrieval or a `tidy` does that.
- **A check of a new column that the service starts by itself is a job like any other** (T-0359): in `/status` `job` with its id,
  listed, and cancelled the same way. It starts when the count that found the column has ended, if a job could (not with a tray
  out: then once it is in). Under a job, a count's check is part of that job. A cancelled one is made again after the next count.
- **A re-verify** (`reverify`, T-0366) is started by the answer to a `suspect_pocket` item, never by `POST /jobs`. It empties the pocket
  through the photo station onto an empty pocket nobody doubts (the *hold*; a second one is the *spare*), verifies it at its floor, and
  puts the cards back. The scratch pockets are used first, then storage. The cards of a doubted **scratch** pocket go to the storage
  pocket each came from instead, or where a new card would go if that one is doubted, full or gone.

  | What stops it | In the emptying | In the putting back |
  | --- | --- | --- |
  | `jam`, `loose_card`, `cover_open`, `fault`: answered as in any job | The cards set down so far are doubted once the answer has come: the hold and the spare, each that holds a card, become suspect (`reverify_stopped`) and are items of their own. The job then touches them and, if they read their cards, **goes on where it stopped on the same hold**, and the items close (T-0306). If one does not, or the answer to a `cover_open` was `cards_touched`, they stay doubted and the job begins again with what is left in the pocket, onto two other empty pockets; it begins at most three times `[assumed: jobs.py CHECK_STARTS]` | The pocket is verified and the hold trusted. The job goes on putting the cards back |
  | A tray out | Waits, then goes on with the same hold; nothing is doubted | The same |
  | A cancel, or Stop now | The job ends. The pocket stays suspect with what is left in it, its item open; the hold is doubted as above (after Stop now, once the card in flight is dealt with) | The job ends. Nothing is doubted; the cards not yet put back are in the hold, where the catalog has them. If that is a scratch pocket, a `tidy` brings them home (below) |
  | A restart of the service | As a cancel | As a cancel |

  **A check that ended half way goes on when it is asked for again** (T-0306), whichever of its items is answered with `reverify`, the pocket's
  or the hold's: it is the rest of the same check, and closes both. It begins afresh if a card was moved in or out of one of its pockets since.

  **While it can still go on, a `tidy` leaves its hold and spare alone**, also when a person has said that the hold is right, as long as the pocket itself is in doubt.

  A `loose_card` in the emptying has no `card`: which card fell is known only at the pocket's floor, where it becomes missing.
- **A tidy-up** (`tidy`, T-0384) is started only by the service, never by `POST /jobs`: no card stays in a scratch pocket for good. It brings the
  cards that a cancelled or cut job left in a scratch pocket nobody doubts to the storage pocket each came from, or where a new card would go if
  that one is doubted, full or gone. It starts once it could have started at any moment of the last 60 s `[assumed: jobs.py QUIET_S]`: no job
  running, every tray in and cover on, nothing waiting for an answer (a `suspect_pocket` or `column_missing` item, which may stand for weeks,
  does not hold it up), the wall calibrated. So it comes a minute after a cancel, or after a start of the service. It is a job like any
  other: in `/status` `job`, `busy` for a request meanwhile, cancelled after the card in hand. A cancelled or failed one is not begun again until
  another job has ended, the service has restarted, or another scratch pocket needs it. A doubted scratch pocket is left to its own check.
- `done` is the number of `results` for `intake` and `empty_column`, the cards `delivered` for `retrieve` (`total`: those and the ones it
  is still to bring, so it falls when a copy is lost and there is no other), pockets measured for a calibration or a check, and
  pictures for `camera`; `total` is null until known. For `reverify`, `done` is card moves made and `total` those with the ones still to
  make, twice the pocket's cards at the start (out and back); it changes when the pocket holds more or fewer than the catalog said (T-0366). For `tidy` both count cards moved home.
- `started_at` for "started 10:42". `total` is null for intake (the feed pile is not counted); `seconds_left` only for a retrieval that runs
  (T-0360): the rest of its plan, priced as `Estimate.seconds`, as it stood when the present card was picked up. `feed_estimate` is
  the feed pile's last touched height as cards, "about 50 left", an estimate as in 2a, only while the intake runs.
- **`results`**, one per card the job handled. For intake, **`outcome` is ICD-06's own value, `exact`, `name_only` or
  `none`**, and `placed` is where the card went: `pocket` (with `pocket_id`) or `reject_tray`. They are two fields
  because they differ: a `none` card always goes to the reject tray, but so does a card that was read when its
  pocket's mouth was blocked twice and it was diverted (`STATE_MACHINE.md` section 4, `divert_to_reject`). So the
  summary counts `placed` for "2 in the reject tray" and `outcome` for "39 exact, 40 to review". (T-0150 wrote
  `rejected` as an outcome, which ICD-06 does not have; T-0219 replaced it.) For a retrieval `outcome` is
  `delivered`, `already_on_tray` or `unavailable` and `placed` is left out; the last is listed when the job has ended by itself, one for each
  copy that exists and did not come, those the estimate named included. For `add_column` and `check_columns`, `results` is
  `[{column, state}]` (2b), with no `outcome`: the columns it added or made ready. For `empty_column`, each card moved, with
  `placed` and no `outcome`. For `tidy`, each card it moved, the same way. For `reverify`, each card found in the pocket, with `placed` and no `outcome`, and each the catalog had
  there and was not found, without `placed` (T-0366). `outcome` stays what the camera said, also after a person corrected the card. A card taken out by hand
  or lost during the job has no `placed` (T-0352).
- **`fault_cause`**, set when the job ended `failed` with `stopped_because` `fault`: the cause the machine was in
  (section 2c).
- **`message`**, the service's plain words for why a job ended `failed` when the code alone does not say enough for
  the screen: the pocket and the reason of `calibration_stopped` (`calibration_error`), the count's complaint of a
  `column` end (`wall_error`). Also with a `finished` one that has something to say ("The column is off.
  The wall has 3 columns now."). An intake that ended `finished` with `input_empty` has one too: a card the cup cannot lift reads like the tray's own
  floor, so the screen says what to look for (T-0346). A re-verify that did not find every card says how many; a retrieval that did not bring every card says how many, and why if it is not in the estimate. Shown as given; never parsed (T-0261).
- **`stopped_because`**, set when `state` is `finished`, `cancelled` or `failed`; left out for a `finished` job of the
  wall, a calibration, a re-verify or a tidy-up, which has nothing to add:

  | Value | Job state | Meaning |
  | --- | --- | --- |
  | `input_empty` | `finished` | Intake: the feed tray is empty, as far as a grip can tell (how intake ends); `message` says to look for a card left on it |
  | `delivered` | `finished` | Retrieval: every wanted card that exists is on the retrieved tray, or was taken from it during the job; the tray becomes `ready_to_empty`. Cards `not_owned` are only in `message` |
  | `cancelled` | `cancelled` | Stop after this card |
  | `stopped` | `failed` | Stop now |
  | `wall_full` | `failed` | No storage pocket could take the next card; the card went back or to the reject tray. A re-verify: it was stopped, and there are no two empty pockets left to go on with |
  | `column` | `failed` | A cycle was refused: its pocket's column is `absent` or `uncalibrated` (the wall changed during the job) |
  | `reject_tray_full` | `failed` | The next unreadable card had nowhere to go |
  | `retrieved_tray_full` | `failed` | The retrieved tray filled before the job ended (a retrieval that does not fit is refused at the start) |
  | `fault` | `failed` | The machine went to `fault` and a person restarted the service instead of answering; `fault_cause` names the cause. Without a `fault_cause`: the service met an error of its own, `message` says so |
  | `restarted` | `failed` | The service stopped while the job ran: a power cut or a restart. The card in flight was finished or looked for at the start (T-0352) |
  | `calibration_stopped` | `failed` | `calibrate`, `check_columns`, `add_column`, or `empty_column` after its column came off: the calibration stopped at a pocket still wrong after its re-measure (ICD-03 section 6 (b) step 5); `message` names it, and for one still too far from its bin's others also says where it is and what to look for (T-0483). Nothing is in flight; the columns it was making usable stay `uncalibrated` |
  | `camera_uncalibrated` | `failed` | An intake or a re-verify: the camera's calibration stopped being usable during the job (`camera.why`, 2a). Nothing is in flight; cards already filed stay filed |
  | `wall_uncalibrated` | `failed` | A job that moves cards: the cart jammed and the wall could not be calibrated again (2a, `calibration_lost`), twice, or a person cancelled that; `message` names the pocket it stopped at, or says to look for what is in the cart's way. Nothing is in flight; a card that was on the cup lies in a scratch pocket or where it was going, and the catalog has it there |
  | `no_card_data` | `failed` | An intake or a re-verify: the service has no card data. A job a person asks for is refused before it starts; this is for one the service starts itself. Nothing is in flight |
  | `unavailable` | `finished`, or `failed` for `intake`, `add_column`, `empty_column`, `reverify` and `tidy` | A tidy-up: a card could not be moved three times in a row. A re-verify: the cards could not be taken out of the pocket, it was stopped three times, or a pocket came into doubt while the cards were put back; `message` says which. The first three: the next card could not be taken, or the machine could not move, three times in a row `[assumed: jobs.py STALLS]`, or a pocket of the column is suspect; `message` says which. Retrieval, `finished`: some cards that exist did not come (one the estimate named, a pocket became suspect, the retrieved tray is in doubt, the machine could not move three times in a row, or a pick found no vacuum on its third attempt `[assumed: pickplace.py PICK_ATTEMPTS, STATE_MACHINE.md section 4 no_vacuum_final]`); listed in `results` |

### 2e. Decklists (`JobRequest.decklist`)

Decided by T-0261 (judgment calls in `lanes/app/findings/T-0261.md`). **The service parses**, the app sends the
pasted text unchanged, so the estimate and the job read it the same way and one parser is tested.

- **What it reads**: plain text, one card a line, in the shape the common deck sites and this API's own
  `GET /export/decklist.txt` write: `4 Lightning Bolt`, `4x Lightning Bolt`, or a bare name for one copy; after the
  name, anything of the form `(SET) 123`, `(SET)`, `[SET]` or a site's `[Category]`, `*F*`, `*E*` or a trailing `#tag` is read and dropped,
  unless it is part of a card's name (`Hazmat Suit (Used)`)
  `[assumed: Moxfield, Archidekt and MTG Arena text exports have these shapes; not checked against each site]`.
  `.dek`, `.csv` and other files are not read: paste the text.
- **Lines that are not cards**: blank lines, lines starting `//` or `#`, and a heading alone on its line (`Deck`,
  `Main`, `Sideboard`, `Commander`, `Companion`, `Maybeboard`, `Considering`, `Tokens`, `About`, any of them with a
  `:` after it, any case) are skipped. A `Name <text>` line under `About` gives the deck's name when the request has
  no `deck_name`. **Cards under `Maybeboard`, `Considering` or `Tokens` are not wanted**; every other section is
  (sideboard, commander and companion come out with the deck).
- **A line names a card, not a printing.** The name is matched without regard to case, accents, curly quotes or the space round `//` against the card data's
  names, as a whole double-faced name (`A // B`) or its front face (`A`). Any printing the person owns will do: the
  planner takes the copies cheapest to reach, `name_only` copies included (their name is certain, ICD-05 3.4). A
  printing written on the line is not honoured, because a site's export names the printing chosen on the site, not
  the one in the machine; a person who wants one printing retrieves it by `scryfall_id` (Search → copies).
- **With no card data** (`card_data.loaded` false) names are matched against the catalog's own printings (ICD-05
  `printing.name`) instead, so a deck can still be brought out; a name not there goes in `not_owned`, since the service
  cannot tell a misspelt card from one the person does not own (T-0324).
- **The same name on several lines** adds up. Fewer copies in the machine than wanted: the shortfall is in the
  estimate's `not_owned` (`{name, count}`), and copies that exist but cannot come out are in `unavailable`, as for
  `wanted`.
- **A line it cannot read**, or a name not in the card data, refuses the whole request `400 invalid`, with
  `detail: {lines: [{line, text, why}]}` (line numbers from 1; at most 100 lines, `[assumed]`). So does a number of copies outside 1 to 9,999.
  A list with no card on it is `invalid` too. Lines under a board that is not wanted are not looked at. Nothing is estimated or moved; the app shows the
  lines under the text box so the person can fix them.

### 2f. Photos (`photo_url`)

Decided by T-0261 (judgment calls in the finding); closes ICD-05's open item on `image_ref`.

- **What is kept**: one photo per card, from its newest capture at the photo station (intake, or a re-verify that
  photographed it), cut to the card, straight and the right way up (a card it could not name: as it hung; the whole picture if no
  card is in it), JPEG, long side at most 1,000 px, quality 85: about 100 to 200 KB `[assumed]`. Kept in `~/card-catalog/photos/` on the Pi's own card,
  beside the index and guide (ICD-06 section 5); `service_photo` (ICD-05 3.14) names its file (T-0454).
- **How long**: while the card is in the catalog: stored, checked out or missing. A newer capture of the same card
  replaces it once that cycle's transaction is committed; a re-verify's captures replace the photos of the cards the catalog had
  when it reaches its floor, because only there it is known which card each was. A card written off or removed loses its photo. At four columns, 4,100 cards at 200 KB is about 0.8 GB of the 32 GB
  card (register S-028) `[derived from assumed]`.
- **Space guard**: with less than 2 GB free on the card `[assumed]`, new photos are kept only of cards whose
  printing is not sure; the others keep the photo they had. A photo of a card in the review queue is not deleted but for a newer one. A card has none that was filed
  before the service kept photos (T-0454), or never photographed, or whose photo could not be written: that is logged and stops nothing.
- **`photo_url`** is the path of `GET /photos/{card_id}` with a version the service adds (`?v=`); it changes when the photo
  is replaced, so a browser may cache it. An address with an old version, or none, answers the newest photo and may not be cached. A card with no photo kept has no `photo_url` (`Copy.photo_url?`).

### 2g. The event stream (`GET /events`)

Built by T-0376 (`software/service/events.py`). One stream tells an open page everything `GET /status`, `GET /attention` and the running
job's `GET /jobs/{job_id}` would answer, so the page asks for none of them again and again. It is the browser's `EventSource`: each event
is `event: <name>` and one line `data: <JSON>`. There are no event ids.

| Event | Data | Sent when |
| --- | --- | --- |
| `attention` | `AttentionItem` | An item opened; an open one changed (the same `id`, no `closed_at`: put it in the old one's place); an item closed (with `closed_at`: take it away; a page that does not know the `id` ignores it) |
| `job_progress` | `Job` | The running job changed in anything `Job` holds; once more when it ended, with `ended_at`. Every job that ends while the page is connected is told, a short one perhaps only by its end |
| `review` | `ReviewCount` | The number of cards in the review queue changed. An answer that leaves the number as it was is not told |
| `status` | `Status` | Anything in it changed, and again after 15 s `[assumed: events.py BEAT_S]` in which nothing did |

- **Every event holds its object whole**, never a difference, so the newest one of an object is all a page needs.
- **The opening picture.** On every connection, the first one and each later one, the service first sends all that is so now: one
  `attention` per open item, `job_progress` if a job runs, `review`, and `status` **last**. A page that connects forgets the items and the job
  it had when the first `status` has come, and shows what came with it. What opened and closed while it was away is in no event. A job
  that ended meanwhile is `status` `last_job`.
- **How late**: the service looks at the machine every 0.5 s while a page is connected (`LOOK_S` `[assumed]`), and a change of the open
  items is sent when a second look 0.1 s later finds it too. What began and ended between two looks is not told, except a job.
- **A silent connection.** No event for 30 s means the connection is dead, though the browser may not know (the machine lost its power): the
  app shows "The machine's software is not answering", closes the stream and opens another.
- **The end.** When the service stops it ends the stream as a whole answer. The browser connects again by itself, 2 s later (`retry`)
  `[assumed]`, and keeps trying. After an answer that is not `200` (`wrong_address`) it does not.
- **A page that stops reading** (a phone asleep) holds up neither the machine nor another page. When it reads again it gets the newest of
  each object, not what lay between. Past 200 objects `[assumed]` its stream ends, and the next one begins with the opening picture.

### 3. What the app must not assume

- A card in a suspect pocket is still in search results, marked `not_retrievable` (ICD-05 section 3.6).
- A "confident" identification can still be the wrong printing (ICD-06 section 3), so **any card can be corrected**,
  not only the queued ones (R4): Search → a printing → its copies → "Wrong printing?" (`POST /cards/{card_id}/identity`).
- A first deck pull runs for hours (finding T-0019): the Retrieve screen shows the estimate before the user confirms,
  and a job survives the browser closing. It does not survive the service restarting, it is recorded (2d).
- No suspect pockets is not "verified" (2a).
- `covers.closed` may be `null` (the firmware cannot be read); the answer buttons do not wait for a loop that is
  not read. `false` may be a column
  joint, the end cap or a wire, not a cover (2a).
- A `photo_url` is opaque and changes when a newer photo replaces the old one (2f); a card may have none.
- A decklist line's printing is not honoured (2e): to bring out one printing, retrieve it by `scryfall_id` from Search.
- A `409 busy` names the running job; a machine that is merely not idle answers with the code for its state
  (section 1).

## Verification

- **In CI now (T-0219):** `software/app/openapi.yaml` (OpenAPI 3.1) states every endpoint of section 2, every
  object of sections 1 to 2d, and every error code. `python3 -m pytest software/app` (workflow `service`) fails when
  a method and path, a query parameter, a field of a request or answer, an error code or its HTTP status, an
  endpoint's list of errors, a fault cause, an attention kind, a choice or a `stopped_because` value is in one and
  not the other, and when one field name has two JSON types anywhere in the file (one exception, `capacity`: a
  number per column, an object for the wall, as `wall.py` returns them). Since T-0261 also when a quoted
  vocabulary differs from the field's `enum`, or a `?` from `required`, in any object at any depth. It does not check
  the meaning of anything.
- **The service's routes** (T-0341): `software/service/test_serve.py` starts the program on the twin and the simulated camera
  and asks over a socket. Every `Status` and `Error` it gets must fit `openapi.yaml`, a field the file does not list
  failing too. A path of the file without a route fails, and a route the file lacks (T-0454).
- **Jobs and Stop now** (T-0352): `software/service/test_jobs.py`, the same way; and that another page's requests are refused.
- **Attention** (T-0359): `software/service/test_attention.py`, the same way: each kind the service can open, answered in an intake
  that then goes on, with the catalog held to the twin; and Stop now against an answer.
- **The event stream** (T-0376): `software/service/test_events.py`, the same way: an intake with a jam told from start to end, several pages, one that comes
  late, one that does not read, a card held in mid-move, the service stopping.
- **The catalog** (T-0351): `software/service/test_catalog_read.py`, the same way: empty, and with cards stored, checked out, missing
  and in review; wrong parameters; and how long a search takes on 4,100 cards, printed in the workflow's log.
- **Corrections, Review's answers and the exports** (T-0441): `software/service/test_corrections.py`, the same way; and
  `software/app/test_app_in_browser.py`, the app itself against `serve.py` on the twin: a review confirmed, a card corrected, a file saved.
- **Photos, write-offs and the setting** (T-0454): `software/service/test_photos.py` and `test_write_off.py`, the same way: each photo held to the card that
  really lies there, a power cut, a full card; a write-off against a card's move.
- The end-to-end suite (`sim`) drives intake, search, retrieve, review, a correction and a jam through this API against the twin.
- Cold-read: `docs` writes the user manual from this table and the eight screens only.

## Open in this draft

Nothing (T-0491; the row-by-row table is in `lanes/app/findings/T-0491.md`). Every path has a route (T-0454) and the words of 2c are the app's (T-0463).

- Authentication: none, because the API is not reachable from outside the home (ADR-0011). Remote access, if it
  returns, comes with an ADR that amends this document.

## Change log

- 2026-12-04, T-0023: first draft.
- 2026-12-09, T-0150: what the wireframes need. Error table; a second job is refused (`busy`), not queued; `POST
  /stop` is "Stop now" and nothing else, and leaves cause `stopped`; `/status` spelled out (trays with
  estimate and `ready_to_empty`, cover loop, `missing`, dim time, version); attention kinds `tray_open`,
  `retrieved_tray_not_empty`, `cover_open` with `where` and `cover`; the loose-card answer is not checked by a touch;
  six fault causes and `stopped`; job `started_at`, `feed_estimate`, `stopped_because` vocabulary,
  `already_on_tray`; search `missing` and "one of N printings"; copies of a printing; correcting any card (R4);
  write-off; bulk review; a person marking a pocket disturbed; settings. `image_url` renamed `photo_url`.
- 2026-12-10, T-0184: fault cause `shutdown`; `stopped` is the service's (`Machine.stop`), and its dropped card's
  `loose_card` item follows `fault_cleared` rather than standing beside the fault.
- 2026-12-09, T-0170: the wall's columns (ADR-0027): `/status` `wall` with capacity and column states; `GET /pockets`
  states `uncalibrated` and `absent`; jobs `add_column`, `check_columns`, `empty_column`; items `add_column`,
  `column_missing`; fault cause `wall_count`; error `wall_changing`; `not_connected` in search and estimates; job end
  `column`.
- 2026-12-10, T-0233: `wall.counted` is also false after a firmware restart until the service counts again; the
  `wall_count` cause also covers a count that fails during recovery from a restart. No field, state or cause added.
- 2026-12-10, T-0235: `wall.counted` follows the firmware's own count, so a restart nobody reported shows at once;
  Stop now during a recovery ends in `stopped` with nothing restarted, and a shutdown during the recovery
  `fault_cleared` started ends in `shutdown`. No field, state or cause added.
- 2026-12-11, T-0219: the review of T-0150's ten places where the contract disagreed with itself. Error `cover_open`
  added to the table, with what else opens the loop (a joint, the end cap, a wire: ICD-02 section 6) in
  `covers.closed` and in every "put the cover back" step; `busy` stated at job level and squared with the model's
  per-cycle `Stop("busy")`; every endpoint with its request, answer body and own errors (`POST /stop` `202`,
  write-off `WriteOff`, suspect `PocketRow`, `PUT /settings` with bounds); `GET /printings/.../copies` answers
  `place`, not `where`; `where.level` and `where.row` are ICD-01's integers, as in `GET /pockets`; the tray rule
  cites `STATE_MACHINE.md` section 4; intake `outcome` is ICD-06's `none`, not `rejected`, and a new `placed` says
  where the card went; the job's `fault_cause` replaces a `detail.cause` the job never had; `cover_open`'s detail
  is `{opened_at}` (the loop cannot say which cover); "three times" and the 1 s hold carry tags. Renamed so each
  field has one type: a retrieval's `cards` → `wanted`, `GET /decks` `missing` → `missing_cards`, `GET /pockets`
  `pockets` → `items`, search rows in `rows`. Objects named and written once (`Status`, `Job`, ...); the same
  contract as `software/app/openapi.yaml`, held to it by `software/app/test_icd04_openapi.py`.
- 2026-12-11, T-0226: the calibration job is the service's (`calibration.py`), no longer a stand-in: `calibrate`'s
  row says what the model runs (`full`, `bin`); `check_columns` starts after any count that finds an `uncalibrated`
  column and after a `taken` answer, and reads what to calibrate from the catalog; `wall.ask_which` is read from the
  catalog and survives a restart. No field, state, cause or error added; `what`'s vocabulary and `GET /calibration`
  stay open.
- 2026-12-13, T-0242: `check_columns` counts first when the firmware has lost its count, instead of sending a pocket
  beyond the starter the firmware refuses; the service reads the firmware's count before every move to a pocket
  beyond the starter, so a silent restart inside a job costs a count, not a refused move. No field, state, cause or
  error added.
- 2026-12-13, T-0261: the last open decisions. Decklists are parsed by the service (2e): plain text a line a card,
  sections skipped or wanted, a line names a card, never a printing; unreadable lines refuse with their numbers.
  Photos (2f): one per card, its newest, kept while the card is in the catalog, `GET /photos/{card_id}`.
  Calibration: `what` is `full`, `bin` (with `column` and new `level`) or `camera`; `GET /calibration` answers
  `CalibrationRecord`; a stopped calibration ends `calibration_stopped` with the new `Job.message`. The cover loop:
  `covers.closed` is read from `gcode_button cover_loop` and is null only while the firmware cannot be read; the
  `cover_open` item is for an unasked opening during a job, and `cards_touched` sends the person to mark pockets
  rather than doubting every pocket (`STATE_MACHINE.md` section 12). Vocabularies written into the blocks (`Job.kind`,
  `JobResult.outcome` and `placed`, `PocketRow.role`, `ReviewItem.outcome`, `AttentionDetail.tray`, `steps`,
  `sensor`, the column states) and `required` in the file for every field without `?`, both held by the test.
- 2026-12-13, T-0281: T-0242's line held for `GOTO_POCKET` only: `calibrate` now also reads the firmware's count as it
  starts and counts first on a 0, so its `CAL_TOUCH`es beyond the starter are not refused after a silent restart (as
  `check_columns` already did). A card on the cup when the cover loop opens and closes in mid-carry is never released:
  it is set down on a scratch pocket in the starter, the wall counted, and the card carried on to where it was going;
  with no scratch pocket usable it goes to the reject tray and the job's result names that pocket (`placed`). The
  service waits 150 s for `MEASURE_WALL`'s answer, not 30 s (`STATE_MACHINE.md` section 4). No field, state, cause or
  error added.
- 2026-12-22, T-0295: "Calibrate the camera" (`calibrate`, `what: "camera"`) spelled out, five or more cards where this
  document said three; `CameraCalibration` in `Status` and `CalibrationRecord`; error and job end `camera_uncalibrated`;
  `retrieved_tray_full` also answers a camera calibration over delivered cards; what `sensor_failed` means when the
  picture's size changed. No path added.
- 2026-12-22, T-0324: the service without card data: error and job end `no_card_data`, `Status.card_data` (`CardData`),
  `version.index` always present and empty with none, decklists matched against the catalog then; the guide pages at
  `GET /guide/{path}` with `guide_not_installed`.
- 2026-12-23, T-0341: the first two routes exist. Said what the service found unsaid: `state` for `WALL`, the feed and
  reject trays' `state`, what `counts` and `pockets.storage` count, `version.app`, and `wall.columns`
  0 before the first count (the file said 2 or more). No field, state, code or path added.
- 2026-12-23, T-0346: `message` is also set when an intake ends `finished` with `input_empty`. No field, state, cause or
  error added.
- 2026-12-23, T-0352: jobs and Stop now exist. Error `wrong_address` and "Whose requests" (section 1); job end `restarted`; which
  open items refuse a job; when a job waits, what a cancel does to each kind, that no job goes on after a restart, and what `done`,
  `results`, `message` and `stopped_because` hold for each kind. No path or field added.
- 2026-12-23, T-0359: attention items can be listed and answered, and a pocket marked. What an item's `id` is, that a jammed pocket is one
  item, that an answer does not wait for the machine, and that Stop now wins over it (2b); `closed_at` also in the answer that
  closed the item. `POST /attention/{id}` also answers `machine_fault`, `needs_attention`, `wall_changing` and `tray_open`. The check the
  service starts by itself is a job, so a start meanwhile is `busy`, no longer `wall_changing`. No path, field or cause added.
- 2026-12-23, T-0349: `Status.fault_message` (`shutdown`: Klipper's words; `wall_count`: the message 2c promised and no field held), and
  the same as `message` in the `fault` item's detail. What `fault_cleared` sends, and how long it takes with the cable out. No path,
  cause or error added.
- 2026-12-23, T-0351: the routes that only read the catalog exist. New: `Printing` and `printing_list` (`DeckList`, `Deck`,
  `ReviewQueue`), because those answers gave ids with no names; `Copy.scryfall_id?`; `Copy.place` `reject_tray`; `Copy.outcome`'s
  vocabulary, with `none`; `ReviewItem.outcome` `exact`. Now optional: `ReviewItem.photo_url`, `MissingCard.scryfall_id` and
  `name`. Said more exactly: what a search matches, both `not_…` counts, `count` of a filtered queue, `last_stop`.
- 2026-12-23, T-0366: `reverify` is offered and starts its job: how it goes, what each stop leaves, and its `done`, `total` and `results` (2d); a
  doubted tray offers `pocket_is_right` only and `reverify_seconds` is optional (2b). `POST /attention/{id}` also answers `wall_full`
  and `reject_tray_full`. No path, field or code added.
- 2026-12-23, T-0360: `retrieve` and `POST /jobs/estimate` exist, and decklists are read. Said: what the time is made of, which copies are taken,
  how a retrieval meets doubt, a restart (it ends; the same request brings the rest), a cancel and a partly emptied tray, and what its `done`, `total`,
  `seconds_left`, `results` and ends hold. `needs_attention` also for a retrieval while `retrieved_tray_not_empty` is open. No path, field or code added.
- 2026-12-23, T-0361: `empty_column` parks and holds before it says the column can come off, waits for the wall to change, and finds out by
  touch which column went. New: item `take_column_off`, `AttentionDetail.column`. The words of `take_column_off` and `column_missing`
  and their buttons (2b). `empty_column` can end `calibration_stopped`, and its `message` is about the wall. No path, error or cause added.
- 2026-12-24, T-0376: `GET /events` exists. New section 2g: when each event is sent, the opening picture with `status` last, an open item that
  changes is sent again, `status` as a heartbeat after 15 s, how the stream ends, and what is not sent yet. No path, field or code added.
- 2026-12-24, T-0377: the service opens `tray_open` items: when, that no answer is taken, what a cancel, a restart and Stop now do to one (2b); an
  open one refuses a job with `needs_attention`. No path, field or code added.
- 2026-12-24, T-0382: the service looks at the reject tray too when it is shut. New item `reject_tray_not_empty`; an intake is `needs_attention` while it
  is open. 2.1 no longer says that a card on that tray stays listed; the `reason` of an `exact` review item says to feed the card in again. No path,
  field or code added.
- 2026-12-24, T-0390: a stalled track motor. New: `Wall.calibration_lost`, code and job end `wall_uncalibrated`; the service starts a full
  `calibrate` by itself. No path, item or fault cause added.
- 2026-12-24, T-0426: `wall_uncalibrated` is also the refusal of a machine whose wall was never calibrated (1, 2a). Text only: no path, field or
  code added.
- 2026-12-25, T-0441: new `GET /printings` with `PrintingList`, without which the app could not offer a printing that is neither a candidate
  nor owned. The exports' columns and file names are stated; two answers for one card, or none, are `invalid`. No other name changed.
- 2026-12-25, T-0302: what a person does when `recovery_failed` comes back (2c: Stop now, then `fault_cleared`); `link_lost` names the 24 V
  plug; the hold of Stop now is set in section 2's `POST /stop` row only. "Open in this draft" brought up to date. No path, field or code added.
- 2026-12-26, T-0325 (`vision`): `CameraCalibration.changed` may also name `station_dx_mm` and `station_dy_mm`, the station's own
  offset moved by more than 1.0 mm since the camera was calibrated. Two enum values added, nothing else.
- 2026-12-27, T-0364: a `loose_card` item names in `detail.tray` the tray the card was going to; a `jam` on a tray that is out is refused `tray_open`
  until it is in (2, 2b). No name added: `detail.tray` and the code were there.
- 2026-12-27, T-0388: "Whose requests" (section 1) also answers the host name with the number the network added to it. No path, field or
  code added.
- 2026-12-27, T-0383: `GET /cards` and `GET /review` come in pages: `limit`, `after`, `next`, `SearchResult.count`, `ReviewQueue.matching` (2, 2.1). **A
  request without `limit` now gets 50 rows, not all.** `GET /decks/none`, and `Deck.deck_id` may be null. `ReviewItem.reason` says why a card was not read.
- 2026-12-27, T-0384: job kind `tidy` (2d): the service brings home by itself what a cancelled or cut job left in a scratch pocket. One value
  added to `Job.kind`; no path, field or code.
- 2026-12-27, T-0454: the last four paths have a route: `GET /photos/{card_id}`, `POST /cards/{card_id}/write_off`, `GET` and `PUT /settings`, so answers
  carry `photo_url` now. Said in 2f: how the photo is cut, what names its file, when a re-verify's photos count, which card has none. No path, field or
  code added.
- 2026-12-27, T-0463: `link_lost` and `shutdown` ask for the 24 V plug first and name the USB cable last, in the app's words (2c); a card dropped on its way to
  a tray may lie in that tray's bay (2b). No path, field or code added.
- 2026-12-27, T-0483: the `message` of a `calibration_stopped` whose pocket is still too far from the rest of its bin says where the pocket is, in
  the app's words, and what to look for (2d). No path, field or code added.
- 2026-12-28, T-0489: `Estimate.seconds` and `Job.seconds_left` count the `HOME` the service now sends before a job's first card and after every 50 (2.1), and a
  `jam`'s answer is followed by `HOME` before the touch that checks it (2b). No path, field, value or code added.
- 2026-12-28, T-0431: `loose_card`, and `suspect_pocket` of a tray, may carry `detail.check_first`, and `suspect_pocket` of a tray carries `tray` (2b, with the
  words that ask a person to keep cards in hand until the doubted pockets are checked). One optional field added; no path, value or code.
- 2026-12-28, T-0491: marked ready to freeze. `Job` gains `what`, `column` and `level`: what a calibration measures, and the column `empty_column` empties (2d).
  Taken out, because nothing ever sent it: the job kind `resolve` (sorting out a double pick is a part of the job it happens in).
- 2026-12-28, T-0497: `cover` of a `loose_card` is the back cover of its column, no longer the lid (2b), and how the app words `cover`. No path, field or code added.
- 2026-12-30, T-0523: how long a calibration of the whole wall takes since T-0516's search (2a, `calibration_lost`): about 10, 16 or 22 minutes, and the app's
  sentence says up to 30 where it said 20. Words only: no path, field, value or code added or changed.
- 2026-12-30, T-0532: a `ReviewItem` with `outcome` `exact` or `name_only` may be a card a check could not read, which goes by its place; `reason` says so. Words only:
  no path, field, value or code added or changed.
- 2026-12-31, T-0547: "Calibrate the camera" also finds the lens's focus, takes about two minutes, and may stop on a card it could not focus on (2, `message`).
  Words only: no path, field, value or code added or changed.
- 2027-01-01, T-0569: `Estimate.seconds` and `Job.seconds_left` count the firmware's looks at the track, and the service's own `HOME` comes after every 100 cards, not 50
  (2.1). Words only: no path, field, value or code added or changed.
- 2027-01-01, T-0583: the prompts of 2a and 2c name the user manual and its chapter where they said "the user guide"; the line on a loop that stays open points to no
  book, because none says how to find a broken wire. Words only: no path, field, value or code added or changed.
- 2027-01-02, T-0617: the line on a loop that stays open names the user manual, chapter 8, which says now how to find the broken place (2a).
  Words only: no path, field, value or code added or changed.
