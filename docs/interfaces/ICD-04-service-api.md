# ICD-04: Service API — between the web app and the service on the Pi

Status: Draft (T-0023, 2026-12-04; brought up to the sketched screens by T-0150, 2026-12-09; the wall's columns and
capacity by T-0170, 2026-12-09; made consistent and machine-readable by T-0219, 2026-12-11; frozen at G2) · Owner
lane: `app` · Consumer lanes: `app` (the web UI, on a phone and on the machine's screen), `sim`, `docs`, `qa`

Drafted by `sys` from the eight screens of `lanes/app/RECORD.md`, ICD-05 and the service state machine (finding
T-0059); T-0150 added what the wireframes (`software/app/wireframes.html`, T-0076) draw and the service state machine
(`software/service/STATE_MACHINE.md`) now reports. **No route exists yet**: every path and field name below is
`[assumed]` until the app shell is built against it, but each one now has a screen that reads it and a service state
or ICD-05 row that feeds it. T-0219 removed the places where the document disagreed with itself and wrote it out as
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
this document and not in the file, or the other way round, and when one field name has two types. Edit both
together; this document is the one people read, the file the one code is built and tested against.

**How objects are written.** Every object is named and written once, in a block `Name = {field, field?, ...}`
(`?` marks a field that may be left out or null). A field followed by `: Other` or `: [Other]` holds that object or a
list of them; `: {...}` is an object written in place. Quoted values are the field's whole vocabulary. Tables refer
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
  | `wall_full` | 409 | Intake asked for with no storage pocket able to take a card: `wall.capacity.free` is 0 in the `ready` columns (2a); or "Empty a column" whose cards do not fit in the other columns | "The machine is full", with Retrieve, Export and "Add a column" |
  | `wall_changing` | 409 | A job was asked for while the wall is being changed: parked for "Add a column", or a column `uncalibrated` and its check running | "Finish adding the column first", with its progress |
  | `reject_tray_full` | 409 | Intake asked for with the reject tray at its capacity | "Empty the reject tray" |
  | `retrieved_tray_full` | 409 | A retrieval asked for whose cards would not fit on the retrieved tray with what is already there | "Empty the retrieved tray first", or the estimate splits it |

- **One job moves cards at a time, and a second request is refused with `409 busy`, not queued** (decided by T-0150,
  judgment call in its finding). The screens grey the start buttons while a job runs. Jobs the service starts itself
  (`reverify`, `resolve`, `check_columns`) count as the running job.
- **`busy` is a job-level answer** (T-0219). The service answers `409 busy` when a job is in state `running` or
  `waiting_for_person` (2d), before it asks the state machine for anything. It is not the state machine's
  `Stop("busy")` (`pickplace.py`): that is the model refusing one card cycle, or a count, because the machine is not
  `IDLE`, and it never reaches the app as `busy`. With no job and the machine not `IDLE`, a job request gets the code
  for the state it is in, checked in this order: `machine_fault` (`FAULT`), `needs_attention` (`JAMMED`, `LOOSE`, an
  open item), `cover_open` (the loop open), `tray_open` (`TRAY_OPEN`), `wall_changing` (`WALL`, or parked for "Add a
  column"); a request that arrives in `BOOT` or `RECOVER` gets `busy` with `detail.job` null, and the app shows
  "Starting up". Inside a job, a cycle the model refuses with `Stop("busy")` is the job's own business (it waits and
  asks again, `STATE_MACHINE.md` section 8), not an error.
- Nothing in this API deletes history: corrections and write-offs are new rows (ICD-05).

### 2. Endpoints

Every endpoint, with its request, the body of its success answer and its own errors. "—" is none.

| Method and path | Screen | Request | Response | Errors | What it does |
| --- | --- | --- | --- | --- | --- |
| `GET /status` | Home | — | `200` `Status` (2a) | — | The machine's state. The machine screen reads `screen_dim_after_s` from it at boot |
| `GET /events` | Home | — | `200` `text/event-stream`, one event per change: `status` (`Status`), `job_progress` (`Job`), `attention` (`AttentionItem`, with `closed_at` set when it closed), `review` (`ReviewCount`) | — | Server-sent events, so the page does not poll |
| `POST /stop` | Home | — | `202`, no body | — | **Stop now**: the firmware's stop (ICD-03 section 3), everything off at once, pump included; a carried card drops and becomes a `loose_card` prompt after the fault is answered. Always accepted, in every state. It is a software stop, not a hardware one, and screens and guides call it "Stop now" and nothing else (ADR-0025 decision 4). Afterwards `state` is `fault` with cause `stopped`, until a person answers. The app sends it only after a press held for 1 s `[assumed: T-0150, so a brush of the panel does not drop a card]` |
| `POST /jobs` | Add, Retrieve, Setup | `JobRequest` | `201` `JobCreated` | `invalid`, `busy`, `tray_open`, `cover_open`, `needs_attention`, `machine_fault`, `wall_changing`, `wall_full`, `reject_tray_full`, `retrieved_tray_full` | Starts a job of one of the kinds in 2.1; which codes each kind can get is there |
| `POST /jobs/estimate` | Retrieve | `JobRequest` (kind `retrieve`) | `200` `Estimate` | `invalid` | Moves nothing. What a retrieval would bring out, how many moves and how long (2.1) |
| `GET /jobs/{job_id}` | any | — | `200` `Job` (2d) | `not_found` | One job, running or ended |
| `GET /jobs` | Home, Add | `?limit=` (1 to 100, default 20 `[assumed]`) | `200` `JobList`, newest first | `invalid` | For the "last job" lines on Home and Add |
| `POST /jobs/{job_id}/cancel` | any | — | `202` `Job` | `not_found` | **Stop after this card**: the current card move finishes first; a dig in progress is finished or undone (`STATE_MACHINE.md` section 8). The job ends `cancelled`. `not_found` for a job that has already ended |
| `GET /cards` | Search | `?q=<text>` | `200` `SearchResult` | `invalid` (no `q`) | One row per printing owned (ICD-05 section 4, "Search by name"). `not_connected` counts copies in a column that is not on the wall (ICD-05 3.10); they are in `in_machine` too. `printing_sure` false means the copies are filed under a best guess (ICD-05 3.4, `name_only`); `printings_possible` is then the number of candidate printings, which the screen words as "one of N printings (not reviewed)" |
| `GET /printings/{scryfall_id}/copies` | Search | — | `200` `CopyList` | `not_found` (no copy owned) | Every copy of one printing, with where it is (`place`). The way to a single card, for a correction or a write-off |
| `POST /cards/{card_id}/identity` | Search, Decks, Review | `IdentityRequest` | `200` `Identity` | `not_found` (no such card), `invalid` (a `scryfall_id` not in the card data) | **Correct a card (R4)**: appends a `source = 'user'` row to `ident_log` with `printing_sure = 1` (ICD-05 3.4), whatever the card's outcome was, `exact` included. Any printing is allowed (the person holds the card); a different name is allowed too. Moves nothing |
| `POST /cards/{card_id}/write_off` | Decks | — | `200` `WriteOff` | `not_found`, `invalid` (the card is in a pocket or on a tray: take it out with a retrieval first) | Writes off a card that is **missing or checked out**: a `remove` row with both pockets NULL (ICD-05 3.3, 3.7). Moves nothing |
| `GET /decks` | Decks | — | `200` `DeckList` | — | Decks with the cards checked out to each, and the missing cards (ICD-05 `missing` view) |
| `GET /decks/{deck_id}` | Decks | — | `200` `Deck` | `not_found` | One deck and its copies |
| `GET /review` | Review | `?outcome=&candidates=` (both optional: `outcome` `name_only` or `none`; `candidates=2` for the two-choice lane) | `200` `ReviewQueue` | `invalid` (another value) | The `review_queue` view (ICD-05). `candidates` is `ident_candidate`, best guess first; empty for `none` |
| `POST /review` | Review | `ReviewAnswers` | `200` `ReviewCount` | `invalid` (an answer whose `scryfall_id` is not in the card data), `not_found` (a card no longer in the queue) | Bulk confirm: one identity row per answer, as `POST /cards/{card_id}/identity`, all in one transaction (one bad answer refuses them all); returns the queue's new count. A page of best guesses is confirmed only by the person's tap; the service never confirms a guess by itself |
| `GET /attention` | Needs attention | — | `200` `AttentionList` | — | Open prompts, section 2b |
| `POST /attention/{id}` | Needs attention, prompts | `Answer` | `202` `AttentionItem` | `not_found`, `invalid` (a choice not in its `choices`; `taken` without a `column` from `ask_which`), `cover_open` (the loop open and the answer is followed by a touch or `HOME`: every kind but `retrieved_tray_not_empty`'s `put_back`, `suspect_pocket` and `fault` with cause `cancelled`), `busy` (`reverify` while a job runs: the item stays open) | The service acts as 2b says and closes the item, or keeps it open while its check runs |
| `POST /pockets/{pocket_id}/suspect` | Search, Setup | — | `200` `PocketRow` | `not_found` (no such pocket, or one in a `gone` column), `invalid` (not a storage pocket: trays and scratch have no catalog to doubt) | A person says a pocket was disturbed ("I moved cards in here by hand"): a `suspect` row, cause `user` (ICD-05 3.6). The planner works round it and a re-verify is offered |
| `GET /pockets` | Setup | — | `200` `PocketList` | — | Every pocket, for the wall map; pockets of a `gone` column are left out |
| `GET /export/moxfield.csv` | Export | `?deck_id=` (optional) | `200` `text/csv` | `not_found` (no such deck) | A file; moves nothing (ADR-0011, call C-06). Missing cards are left out; `name_only` cards are exported by name only (ICD-05 3.4, 3.7) |
| `GET /export/decklist.txt` | Export | `?deck_id=` (optional) | `200` `text/plain` | `not_found` (no such deck) | The same as a plain decklist |
| `GET /settings` | Setup | — | `200` `Settings` | — | The machine screen's one setting (ADR-0025) |
| `PUT /settings` | Setup | `Settings` | `200` `Settings` | `invalid` (outside 30 to 3,600 s `[assumed]`) | Sets it; the machine screen picks it up from the next `status` event |

Job kinds the service also starts by itself, visible through `GET /jobs/{id}` and the `job_progress` events:
`reverify`, `resolve` (finding T-0059), `check_columns` (after a count that added or brought back a column).

### 2.1 Requests and answers of section 2

```
JobRequest      = {kind: "intake" | "retrieve" | "calibrate" | "add_column" | "check_columns" | "empty_column",
                   wanted?: [{scryfall_id?, name?, count}], decklist?, deck_name?, what?, column?}
JobCreated      = {job_id}
JobList         = {jobs: [Job]}
Estimate        = {cards, moves, seconds, unavailable: [Unavailable], not_owned: [{name, count}],
                   already_on_tray: [{card_id, scryfall_id}]}
Unavailable     = {scryfall_id, name, count, reason: "checked_out" | "missing" | "not_retrievable" | "not_connected",
                   check_seconds?}
SearchResult    = {rows: [SearchRow]}
SearchRow       = {scryfall_id, name, set, collector_number, in_machine, checked_out, missing, not_retrievable,
                   not_connected, printing_sure, printings_possible}
CopyList        = {copies: [Copy]}
Copy            = {card_id, place: "pocket" | "checked_out" | "missing" | "retrieved_tray", pocket_id?, deck_id?,
                   outcome, photo_url?}
IdentityRequest = {scryfall_id}
Identity        = {card_id, scryfall_id, name, printing_sure, source}
WriteOff        = {card_id, written_off_at}
DeckList        = {decks: [DeckSummary], missing_cards: [MissingCard]}
DeckSummary     = {deck_id, name, cards, out_since}
Deck            = {deck_id, name, out_since, copies: [Copy]}
MissingCard     = {card_id, scryfall_id, name, last_pocket, lost_at}
ReviewQueue     = {count, items: [ReviewItem]}
ReviewItem      = {card_id, photo_url, outcome, reason, guess?, candidates}
ReviewAnswers   = {answers: [{card_id, scryfall_id}]}
ReviewCount     = {count}
AttentionList   = {items: [AttentionItem]}
Answer          = {choice, column?}
PocketList      = {items: [PocketRow]}
PocketRow       = {pocket_id, role, column, k, level, row, count, state: "ok" | "suspect" | "uncalibrated" | "absent",
                   cause?}
Settings        = {screen_dim_after_s}
```

- **Job kinds** (`JobRequest.kind`) and what each can be refused with, besides `invalid`:

  | `kind` | Fields | Refused with | What it does |
  | --- | --- | --- | --- |
  | `intake` | — | `busy`, `tray_open`, `cover_open`, `needs_attention`, `machine_fault`, `wall_changing`, `wall_full`, `reject_tray_full` | Reads and files every card on the feed tray; ends `input_empty` |
  | `retrieve` | `wanted` (each a `scryfall_id` or a `name`, and a `count` of 1 or more) or `decklist` (text, parsed by the service: open, below), `deck_name` optional | as intake, without `wall_full` and `reject_tray_full`, with `retrieved_tray_full` | Brings the cards out to the retrieved tray; the estimate first, always (`POST /jobs/estimate`, the same body) |
  | `calibrate` | `what`: `columns`, `levels` or `camera_focus` in this draft. The service model (T-0226, `Machine.calibrate_wall`) runs T-0098's `full` (every pocket with a floor, the station from its bin's fit, both levels) and `bin` (one bin's pockets; the cup's radius and the levels' heights are kept from the record, a level only ever raised); `verify`, `restore` and `camera_focus` are not in it yet | as intake, without `wall_full` and `reject_tray_full` | ICD-03 section 6 through the service's motion port (`software/service/calibration.py`). It needs the wall counted, and counts first if it is not, or if the firmware has lost its count since (a restart nobody reported; T-0281). It ends with the record of ICD-05 3.11, or stopped, naming the pocket (section 6 step 5) |
  | `add_column` | — | as calibrate | "Add a column" (ADR-0027 section 3): the retriever parks in the tower and holds; an `add_column` item (2b) says what to do; the job waits for the cover loop to close, then counts, calibrates and touches the new column (`STATE_MACHINE.md` section 11) and ends with the new `wall` |
  | `check_columns` | — | as calibrate | Calibrates and touches every `uncalibrated` column and every pocket doubted for `wall_changed`. Like `calibrate` it needs the wall counted, and counts first if it is not, or if the firmware has lost its count since (a restart nobody reported; T-0242), so what it touches is read after the count. What it calibrates (the uncalibrated columns and the third pocket column before each, ADR-0027 Amendment 1) is read from the catalog each time it runs. The service starts it by itself after any count that finds a column `uncalibrated` (the start-up count, a job's first cycle, the cover loop closing, after a fault; T-0226), and after a `column_missing` answer `taken` |
  | `empty_column` | `column`: 2 or more (the starter does not come off) and `ready` | as calibrate, and `wall_full` before anything moves when its cards do not fit | "Empty a column" (ADR-0027 section 6): moves the column's cards to free pockets in the other ready columns (`Machine.empty_column`, the reference choice of pockets); the job ends saying the column can come off |

- **`Estimate`**: `unavailable` lists each card that cannot be brought out, with why: `checked_out`, `missing`,
  `not_retrievable` (in a suspect pocket; `check_seconds` is what a check would add) or `not_connected` (in an
  `absent` or `uncalibrated` column, ICD-05 3.10: put the column back, or let its check finish). `already_on_tray`:
  wanted cards already on the retrieved tray, which the job will not move (review of T-0174).
- **`Copy.place`** says where a copy is; `Copy.outcome` is its identification (ICD-06's `exact`, `name_only`, or
  `user` once a person has set it). `photo_url` is the machine's own photo of it, when one was kept (open, below).
- **`PocketRow`**: `role` ICD-05's (`storage`, `input`, `output`, `reject`, `scratch`); `count` the cards in it;
  `state` ICD-05 `pocket_state` and 3.10; `cause` from `pocket_check_log` (ICD-05 3.6) when `suspect`.
- **`Settings.screen_dim_after_s`**: seconds without a touch before the machine screen's backlight dims, default
  300 `[assumed, ADR-0025]`. Also in `Status`.

### 2a. `GET /status`

```
Status = {
  state: "starting" | "idle" | "running" | "waiting_for_person" | "tray_open" | "fault",
  fault_cause?,
  job?: Job,
  last_job?: {job_id, kind, state, ended_at},
  counts: {stored, checked_out, missing, review, attention},
  trays: [Tray],
  covers: {closed, opened_at?},
  pockets: {storage, suspect},
  wall: Wall,
  screen_dim_after_s,
  version: {service, app, index?}
}
Tray = {tray: "feed" | "retrieved" | "reject", pocket_id, seated, cards_estimate, full,
        state: "empty" | "holding" | "ready_to_empty" | "open"}
Wall = {columns, counted, travel_mm, column_states: [{column, state, storage_pockets, capacity, cards}],
        capacity: {storage_pockets, cards, planned, filed, free}, not_connected, ask_which}
```

- **`state`** maps the service's states (`STATE_MACHINE.md` section 4): `BOOT`/`RECOVER` → `starting`; `IDLE` with
  no job → `idle`; a cycle under a job → `running`; `JAMMED`, `LOOSE`, a tray held over, an open `retrieved_tray`
  or `cover_open` prompt → `waiting_for_person`; `TRAY_OPEN` → `tray_open`; `FAULT` → `fault`. `fault_cause` is set
  only in `fault`, one of section 2c. `job` is the running or paused job, null when none; `last_job` the last one
  that ended, null before the first.
- **`trays`**, one per tray, feed first. `state`: `holding` — cards were delivered by a job still running;
  **`ready_to_empty`** — the retrieval ended and its cards wait to be taken (the Retrieve screen's "Ready: 2 cards in
  the retrieved tray"); `open` — the tray is out. `cards_estimate` is the pile's last touched height ÷ 0.305 mm a
  card `[verified: https://mtg.wiki/page/Card, 2026-12-01, via params.py]`, rounded, and `null` once the tray has been
  opened, until it is touched again (the service forgets the height, `STATE_MACHINE.md` section 4). The screens print
  it as "about N". `full` is true at the tray's `capacity` (ICD-05 `pocket.capacity`, 100 `[assumed]`).
- **`covers.closed`** is the cover loop (ADR-0018, ICD-02 section 6, `^PA0`): `true` when the loop is whole, `false`
  when it is open, **`null` until the loop is read by the service** (no task yet; `STATE_MACHINE.md` has no cover
  row). **Open does not only mean a cover is off**: the loop is one pair of wires through every lid and back cover,
  every column joint and the end cap, so it also opens for a column joint pulled apart, the end cap off, or a broken
  wire or contact (ICD-02 section 6), and it cannot say which. While it is `null` the app treats covers as on and
  skips the "put the cover back" step. `opened_at` is when it last opened, while it is open.
- **"Put the cover back" says what else opens the loop.** Every prompt step that asks for a cover back (the jam, the
  loose card, `cover_open`, `add_column`) is followed, while `covers.closed` stays `false` after the person says it
  is on, by: "Still open. Check that every lid and back cover is down, the end cap is on, and every column is pushed
  up against the one before. If all are, a wire or a contact may be broken: see the guide." The answer buttons stay
  grey until the loop closes (`409 cover_open` otherwise).
- **`counts.missing`** is the ICD-05 `missing` view's size. **`pockets.suspect` = 0 means "no doubt recorded", not
  "verified"**: a card moved by hand stays unmarked until the next touch there (finding T-0176). No screen says
  "verified" from it.
- **`wall`** (ADR-0027, T-0170; `software/service/wall.py` `capacity`, `Machine.wall_status`):
  - `columns`: columns on the wall now (2 to 4); `counted` false while the count is unknown (the cover loop opened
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
- **`version`**: `service` and `app` are the release's version strings; `index` is the card-data release the
  recogniser uses (ICD-06 section 5, finding T-0108). Shown under Setup.

### 2b. Attention items (`GET /attention`)

```
AttentionItem   = {id, kind, opened_at, closed_at?, job_id?, where?: Where, cover?: Cover, choices,
                   detail: AttentionDetail}
Where           = {pocket_id?, column, k?, level?, row?, near?}
Cover           = {kind: "lid" | "back", column}
AttentionDetail = {card?, cause?, cards?, reverify_seconds?, tray?, holding_card?, cards_estimate?, job_id?,
                   opened_at?, steps?, absent?, ask_which?, card_held?, sensor?}
```

A job that needs the item answered is paused (`state: "waiting_for_person"`) until it is. `closed_at` is set only on
the `attention` event that says the item closed. `AttentionDetail` holds the fields of the table's last column; an
item carries only its own kind's.

**Where to look.** `where` gives the pocket by ICD-01 section 2's integers (section 1): `column`, `k`, `level` (0
bottom, 1 top), `row` (0 rear, 1 front). `cover` is the cover to lift, one lid and one back cover per bin column
(ADR-0027, ICD-01 joint frame), **chosen by the service, so the app never computes covers from pocket ids**. Level 1
is reached through the lid, level 0 through the back cover (ADR-0018). For a `loose_card`, `where` has only the
`column` the head was over and `near: true` (where the card fell is not known). The app words column numbers from 1
for a person ("the lid over column 2, the middle one").

| `kind` | Opened when | `choices` | What the service does with the answer | `detail` |
| --- | --- | --- | --- | --- |
| `jam` | `JAMMED`: a card lodged in a pocket mouth; the retriever parks in the tower and holds its motors (ADR-0018) | `pushed_in`, `taken_out` | Waits for the cover loop to close, then **one touch** to check (`STATE_MACHINE.md` section 5); if it disagrees the pocket stays suspect and the job carries on round it | `{card?}`: the `card_id` that jammed, if catalogued |
| `loose_card` | `LOOSE`: the vacuum was lost where no pocket could catch the card; motors released; the card is now missing | `looked` | Waits for the cover loop to close, then `HOME`. **No touch checks this answer**: found or not changes nothing for the service (a found card comes back through the feed tray, ICD-05 3.7) | `{card?}`: the `card_id` that was carried, if catalogued |
| `suspect_pocket` | A pocket became suspect (ICD-05 3.6) | `pocket_is_right`, `reverify` | `pocket_is_right` appends `verified` (cause `user`); `reverify` starts a `reverify` job (refused `busy` while a job runs: the item stays open) | `{cause, cards, reverify_seconds}`; `cause` is `pocket_check_log.cause`: `height_mismatch`, `jam`, `obstructed`, `pick_failed`, `spread`, `fault`, `user`, `wall_changed`, each with a sentence for the screen |
| `tray_open` | A tray opened **while a card is held over it** (`STATE_MACHINE.md` section 4, "Specified here but not in the model"). A tray out between cycles is `state: "tray_open"`, not an item | none: closing the tray answers it | Sets the card down once the tray is seated | `{tray, holding_card}`; `holding_card` is always true |
| `retrieved_tray_not_empty` | The retrieved tray was opened and closed and its touch reads neither `floor` nor the height it had: cards were partly taken | `took_all`, `put_back` | `took_all`: touches again (the person was asked to take the rest); `floor` makes every delivered card a `checkout` row (deck from the job). `put_back`: nothing changes; the cards stay delivered | `{cards_estimate, job_id}` |
| `cover_open` | The cover loop opened with no prompt asking for it, during a job (ADR-0018; needs the loop, see 2a) | `nothing_moved`, `cards_touched` | After the loop closes, touches every storage pocket that holds cards before trusting them: the loop cannot say which cover was lifted (2a) `[assumed: T-0219, judgment call]`; `cards_touched` also marks them suspect (cause `user`) | `{opened_at}` |
| `add_column` | An `add_column` job has parked the retriever (ADR-0027 section 3, steps 2 to 5) | none: the cover loop closing answers it | Counts, calibrates and touches the new column; closes the item; the job ends with `results: [{column, state}]` | `{steps}`: `["cap", "base", "bins", "frame", "lid", "cap"]`, words for each step in the guide |
| `column_missing` | A count found fewer columns than the catalog (ADR-0027 section 6) | `put_back`, `gone`, and when `wall.ask_which` is not empty `taken` with `{column}` from it | `put_back`: nothing until the count rises (the column comes back `uncalibrated` and is checked). `gone`: its cards become missing (`column_gone`, ICD-05 3.10); the item closes. `taken`: the catalog follows the columns that shifted (`column_shift`), then a `check_columns` job touches them | `{absent, cards, ask_which}`; `absent` is a list of columns |
| `fault` | `FAULT` (section 2c) | `fault_cleared` | Runs recovery from the journal (`STATE_MACHINE.md` section 7): it finishes the cycle, or ends in `fault` again with the same or a new cause | `{cause, card_held, sensor?}`; `card_held` true when a card is on the cup with the pump on |

### 2c. Fault causes

`fault` carries one cause, the service's (`STATE_MACHINE.md` sections 4 and 8). The prompt names it in words and
says what to look at.

| `cause` | The service saw | The prompt asks a person to |
| --- | --- | --- |
| `switch_failed` | A touch that never tripped, or tripped before moving: the cup's contact switch cannot be trusted | Look at the cup switch and its wire; a card on the cup stays held |
| `home_failed` | `HOME` failed: the retriever did not reach a home switch | Look for anything in the retriever's way through the tower lid |
| `recovery_failed` | Recovery was refused 3 times in a row, counting the error that started it `[assumed: pickplace.py RECOVER_TRIES, STATE_MACHINE.md section 4]` | Look at the machine; restart it if it stays |
| `link_lost` | No answer from the controller (a timeout, a dropped connection) | Check the controller's USB cable and power; whether the last command ran is unknown, a held card stays held |
| `sensor_failed` | A read of the Pi's own sensors failed (`detail.sensor`: `vacuum`, `camera`, `tray_switch`) | Check that sensor's cable |
| `cancelled` | The service's own call was cancelled; nothing physical went wrong | Nothing: the app may answer `fault_cleared` by itself (`STATE_MACHINE.md` section 8) |
| `stopped` | A person pressed Stop now (`POST /stop`), during a job or during the recovery after an earlier fault or a service start: nothing restarts the controller or homes until a person answers (T-0235) | Say when it is safe to go on; `fault_cleared` restarts the controller and homes, and a card that dropped becomes a `loose_card` item then |
| `shutdown` | The controller shut down by itself (ICD-03 section 3 c: lost contact with its board, a driver fault, an emergency stop from elsewhere), or did not come back after a restart, or shut down again during the recovery `fault_cleared` started (that one is not restarted for the person: T-0235); told by the firmware state (T-0184) | Check the controller's USB cable and power; a card that was carried has dropped. `fault_cleared` restarts the controller, waits for it, homes and looks for the card |
| `wall_count` | `MEASURE_WALL` found no usable column count (`detail.message`, the service's `wall_error`): the end cap missing or its switch failed, a joint not pushed home (a travel off a whole number of columns), more than four columns, or a change of width on a catalog still numbered by row. Also after a firmware restart (a power cut, or one seen only as a lost connection: T-0235) when the count before recovery's touches fails, or a card was on its way to a pocket in a column no longer on the wall (T-0233) | Check the cap is on and every column is pushed up against the one before (put back a column taken off while the power was off); `fault_cleared` counts again and finishes the recovery |

All nine are the service's (`wall_count` since T-0170; `stopped` and `shutdown` since T-0184, `Machine.stop` and
`STATE_MACHINE.md` section 7). `test_pickplace.py` holds this table to every cause the service can end in. A dropped
card is found by the recovery `fault_cleared` runs, so its `loose_card` item comes after the fault is answered, not
beside it (T-0184).

### 2d. A job (`GET /jobs/{job_id}`, `job_progress` events)

```
Job       = {job_id, kind, state: "running" | "waiting_for_person" | "finished" | "cancelled" | "failed",
             started_at, ended_at?, done, total?, seconds_left?, feed_estimate?, results: [JobResult],
             stopped_because?, fault_cause?}
JobResult = {card_id?, scryfall_id?, outcome?, placed?, pocket_id?, column?, state?}
```

- There is no queue (section 1). `kind` is one of 2.1's, or `reverify` or `resolve`.
- `started_at` for "started 10:42". `total` is null for intake (the feed pile is not counted); `feed_estimate` is
  the feed pile's last touched height as cards, "about 50 left", an estimate as in 2a.
- **`results`**, one per card the job handled. For intake, **`outcome` is ICD-06's own value, `exact`, `name_only` or
  `none`**, and `placed` is where the card went: `pocket` (with `pocket_id`) or `reject_tray`. They are two fields
  because they differ: a `none` card always goes to the reject tray, but so does a card that was read when its
  pocket's mouth was blocked twice and it was diverted (`STATE_MACHINE.md` section 4, `divert_to_reject`). So the
  summary counts `placed` for "2 in the reject tray" and `outcome` for "39 exact, 40 to review". (T-0150 wrote
  `rejected` as an outcome, which ICD-06 does not have; T-0219 replaced it.) For a retrieval `outcome` is
  `delivered`, `already_on_tray` or `unavailable` and `placed` is left out. For `add_column`, `results` is
  `[{column, state}]` (2b), with no `outcome`.
- **`fault_cause`**, set when the job ended `failed` with `stopped_because` `fault`: the cause the machine was in
  (section 2c).
- **`stopped_because`**, set when `state` is `finished`, `cancelled` or `failed`:

  | Value | Job state | Meaning |
  | --- | --- | --- |
  | `input_empty` | `finished` | Intake: the feed tray is empty (how intake ends) |
  | `delivered` | `finished` | Retrieval: every wanted card is on the retrieved tray; the tray becomes `ready_to_empty` |
  | `cancelled` | `cancelled` | Stop after this card |
  | `stopped` | `failed` | Stop now |
  | `wall_full` | `failed` | No storage pocket could take the next card; the card went back or to the reject tray |
  | `column` | `failed` | A cycle was refused: its pocket's column is `absent` or `uncalibrated` (the wall changed during the job) |
  | `reject_tray_full` | `failed` | The next unreadable card had nowhere to go |
  | `retrieved_tray_full` | `failed` | The retrieved tray filled before the job ended |
  | `fault` | `failed` | The machine went to `fault` and a person restarted the service instead of answering; `fault_cause` names the cause |
  | `unavailable` | `finished` | Retrieval: some cards could not be reached (a pocket became suspect, or a pick found no vacuum on its third attempt `[assumed: pickplace.py PICK_ATTEMPTS, STATE_MACHINE.md section 4 no_vacuum_final]`); listed in `results` |

### 3. What the app must not assume

- A card in a suspect pocket is still in search results, marked `not_retrievable` (ICD-05 section 3.6).
- A "confident" identification can still be the wrong printing (ICD-06 section 3), so **any card can be corrected**,
  not only the queued ones (R4): Search → a printing → its copies → "Wrong printing?" (`POST /cards/{card_id}/identity`).
- A first deck pull runs for hours (finding T-0019): the Retrieve screen shows the estimate before the user confirms,
  and a job survives the browser closing and the service restarting.
- No suspect pockets is not "verified" (2a).
- `covers.closed` may be `null`; the answer buttons do not wait for a loop that is not read. `false` may be a column
  joint, the end cap or a wire, not a cover (2a).
- A `409 busy` names the running job; a machine that is merely not idle answers with the code for its state
  (section 1).

## Verification

- **In CI now (T-0219):** `software/app/openapi.yaml` (OpenAPI 3.1) states every endpoint of section 2, every
  object of sections 1 to 2d, and every error code. `python3 -m pytest software/app` (workflow `service`) fails when
  a method and path, a query parameter, a field of a request or answer, an error code or its HTTP status, an
  endpoint's list of errors, a fault cause, an attention kind, a choice or a `stopped_because` value is in one and
  not the other, and when one field name has two JSON types anywhere in the file (one exception, `capacity`: a
  number per column, an object for the wall, as `wall.py` returns them). It does not check the meaning of anything.
- To add with the app shell: the service's routes checked against `openapi.yaml` (a route the file lacks, or the
  reverse, fails); a fake ICD-04 server built from the file for the app shell's browser tests; the end-to-end suite
  (`sim`) drives intake, search, retrieve, review, a correction and a jam through this API against the twin.
- Cold-read: `docs` writes the user manual from this table and the eight screens only.

## Open in this draft

- Calibration: the `what` values `full` and `bin` in place of `columns` and `levels` (`openapi.yaml` too); `verify`
  and `restore` (ICD-03 section 6), not in the service model yet; `GET /calibration` answering the record of ICD-05 3.11
  (`Machine.calibration_record`: `r_eff`, `tops`, `offsets`, `floors`, `level_dz`); and how the app hears that a
  calibration stopped, with the pocket (the model keeps `calibration_error`; a job end `calibration_stopped` is the
  likely shape). The service model has run the real job inside `add_column` and `check_columns` since T-0226.
- Whether the app or the service parses a pasted decklist; image storage and `photo_url` lifetime (ICD-05 section 5);
  any authentication if remote access returns (ADR-0011).
- Reading the cover loop in the service (`covers.closed`, `cover_open`) and a `STATE_MACHINE.md` row for it; which
  pockets the service touches after an unasked `cover_open` (2b says every storage pocket holding cards).
- The service's half of the contract test: no route exists, so nothing yet checks the service against
  `openapi.yaml` (T-0219 proposes it with the app shell).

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
- 2026-12-13, T-0281: T-0242's line held for `GOTO_POCKET` only: `calibrate` now also reads the firmware's count as it
  starts and counts first on a 0, so its `CAL_TOUCH`es beyond the starter are not refused after a silent restart (as
  `check_columns` already did). A card on the cup when the cover loop opens and closes in mid-carry is never released:
  it is set down on a scratch pocket in the starter, the wall counted, and the card carried on to where it was going;
  with no scratch pocket usable it goes to the reject tray and the job's result names that pocket (`placed`). The
  service waits 150 s for `MEASURE_WALL`'s answer, not 30 s (`STATE_MACHINE.md` section 4). No field, state, cause or
  error added.
