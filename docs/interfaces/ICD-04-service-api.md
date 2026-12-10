# ICD-04: Service API — between the web app and the service on the Pi

Status: Draft (T-0023, 2026-12-04; brought up to the sketched screens by T-0150, 2026-12-09; the wall's columns and
capacity by T-0170, 2026-12-09; frozen at G2) · Owner
lane: `app` · Consumer lanes: `app` (the web UI, on a phone and on the machine's screen), `sim`, `docs`, `qa`

Drafted by `sys` from the eight screens of `lanes/app/RECORD.md`, ICD-05 and the service state machine (finding
T-0059); T-0150 added what the wireframes (`software/app/wireframes.html`, T-0076) draw and the service state machine
(`software/service/STATE_MACHINE.md`) now reports. **No route exists yet**: every path and field name below is
`[assumed]` until the app shell is built against it, but each one now has a screen that reads it and a service state
or ICD-05 row that feeds it.

## What crosses this boundary

The browser asks the service to search the catalog, start and watch jobs, settle review items, correct the
catalog, answer the machine when it needs a person, and export. JSON over HTTP on the home network, served by the
Pi with the app itself. Two clients use it at once: a phone or laptop, and the machine's own touch screen
(ADR-0025), which is the same app in a full-screen browser on the Pi. No accounts (`lanes/app/RECORD.md`,
decision 1); not reachable from outside the home in the MVP (ADR-0011, Q-007).

## Definition

### 1. Conventions

- Base path `/api/v1`. Bodies are JSON, UTF-8. Times are ISO 8601 UTC. Ids are those of ICD-05 (`card_id`,
  `pocket_id`, `scryfall_id`, `deck_id`, `job_id`); a `pocket_id` is ICD-01 section 2's number by column.
- Errors: an HTTP status of 4xx or 5xx with `{"error": "<code>", "message": "<for a person>", "detail"?: {...}}`.

  | Code | HTTP | When | What the app shows |
  | --- | --- | --- | --- |
  | `invalid` | 400 | A body or query the service cannot use (an unknown `kind`, a count below 1, a write-off of a card that is in a pocket) | The `message`, next to the field; nothing moved |
  | `not_found` | 404 | An id that does not exist, or a job or attention item already closed | "That … is no longer there", then the list it came from, reloaded |
  | `busy` | 409 | A job is running and another was asked for (below) | "One job at a time: <the running job>", with its progress |
  | `tray_open` | 409 | A job was asked for while a tray is out; `detail.tray` names it | "Shut the <feed / retrieved / reject> tray" |
  | `needs_attention` | 409 | A job was asked for while a prompt is open | The banner and the prompt |
  | `machine_fault` | 409 | A job was asked for in `fault`; `detail.cause` is the cause (section 2c) | The fault prompt |
  | `wall_full` | 409 | Intake asked for with no storage pocket able to take a card: `wall.capacity.free` is 0 in the `ready` columns (2a) | "The machine is full", with Retrieve, Export and "Add a column" |
  | `wall_changing` | 409 | A job was asked for while the wall is being changed: parked for "Add a column", or a column `uncalibrated` and its check running | "Finish adding the column first", with its progress |
  | `reject_tray_full` | 409 | Intake asked for with the reject tray at its capacity | "Empty the reject tray" |
  | `retrieved_tray_full` | 409 | A retrieval asked for whose cards would not fit on the retrieved tray with what is already there | "Empty the retrieved tray first", or the estimate splits it |

- **One job moves cards at a time, and a second request is refused with `409 busy`, not queued** (decided by T-0150,
  judgment call in its finding). The service's model already answers `busy` (`pickplace.py`); the screens grey the
  start buttons while a job runs. Jobs the service starts itself (`reverify`, `resolve`) count as the running job.
- Nothing in this API deletes history: corrections and write-offs are new rows (ICD-05).

### 2. Endpoints

| Screen | Method and path | Request | Response |
| --- | --- | --- | --- |
| Home | `GET /status` | — | The machine's state, section 2a |
| Home | `GET /events` | — | Server-sent events: `status` (the whole of 2a), `job_progress` (a job, 2d), `attention` (an item opened or closed, 2b), `review` (the queue's count) — so the page does not poll |
| Home | `POST /stop` | — | **Stop now**: the firmware's stop (ICD-03 section 3), everything off at once, pump included; a carried card drops and becomes a `loose_card` prompt. Always accepted. It is a software stop, not a hardware one, and screens and guides call it "Stop now" and nothing else (ADR-0025 decision 4). Afterwards `state` is `fault` with cause `stopped`, until a person answers |
| Add cards | `POST /jobs` | `{kind: "intake"}` | `201 {job_id}`; refused with `busy`, `tray_open`, `needs_attention`, `machine_fault`, `wall_changing`, `wall_full` or `reject_tray_full` |
| Retrieve | `POST /jobs/estimate` | `{kind: "retrieve", cards: [{scryfall_id \| name, count}] \| decklist: "<text>", deck_name?}` | `{cards, moves, seconds, unavailable: [...], not_owned: [...], already_on_tray: [...]}`; moves nothing. `unavailable` lists each card with why: `checked_out`, `missing`, `not_retrievable` (in a suspect pocket, with the seconds a check would add) or `not_connected` (in an `absent` or `uncalibrated` column, ICD-05 3.10: put the column back, or let its check finish). `already_on_tray`: wanted cards already on the retrieved tray, which the job will not move (review of T-0174) |
| Retrieve | `POST /jobs` | the same body | `201 {job_id}`; refused as intake, and with `retrieved_tray_full` |
| any | `GET /jobs/{job_id}` | — | The job, section 2d |
| any | `GET /jobs?limit=` | — | The most recent jobs, newest first, for "last job" lines on Home and Add |
| any | `POST /jobs/{job_id}/cancel` | — | **Stop after this card**: the current card move finishes first; a dig in progress is finished or undone (`STATE_MACHINE.md` section 8). The job ends `cancelled` |
| Search | `GET /cards?q=<text>` | — | One row per printing owned (ICD-05 section 4, "Search by name"): `{scryfall_id, name, set, collector_number, in_machine, checked_out, missing, not_retrievable, not_connected, printing_sure, printings_possible}`. `not_connected` counts copies in a column that is not on the wall (ICD-05 3.10); they are in `in_machine` too. `printing_sure` false means the copies are filed under a best guess (ICD-05 3.4, `name_only`); `printings_possible` is then the number of candidate printings, which the screen words as "one of N printings (not reviewed)" |
| Search | `GET /printings/{scryfall_id}/copies` | — | Every copy of one printing: `{card_id, where: "pocket" \| "checked_out" \| "missing" \| "retrieved_tray", pocket_id?, deck_id?, outcome, photo_url?}`. The way to a single card, for a correction or a write-off |
| Search, Decks | `POST /cards/{card_id}/identity` | `{scryfall_id}` | **Correct a card (R4)**: appends a `source = 'user'` row to `ident_log` with `printing_sure = 1` (ICD-05 3.4), whatever the card's outcome was, `exact` included. Any printing is allowed (the person holds the card); a different name is allowed too. Returns the card's new identity. Moves nothing |
| Decks | `POST /cards/{card_id}/write_off` | — | Writes off a card that is **missing or checked out**: a `remove` row with both pockets NULL (ICD-05 3.3, 3.7). Refused with `invalid` for a card in a pocket or on a tray (take it out with a retrieval first). Moves nothing |
| Decks | `GET /decks`, `GET /decks/{deck_id}` | — | Decks with the cards checked out to each; `GET /decks` also returns `missing: [{card_id, scryfall_id, name, last_pocket, lost_at}]` (ICD-05 `missing` view) |
| Review | `GET /review?outcome=&candidates=` | filters optional: `outcome` `name_only` \| `none`; `candidates=2` for the two-choice lane | `{count, items: [{card_id, photo_url, outcome, reason, guess?, candidates: [scryfall_id, ...]}]}`: the `review_queue` view (ICD-05). `candidates` is `ident_candidate`, best guess first; empty for `none` |
| Review | `POST /review` | `{answers: [{card_id, scryfall_id}]}` | Bulk confirm: one `POST /cards/{card_id}/identity` per answer, in one transaction; returns the new count. A page of best guesses is confirmed only by the person's tap; the service never confirms a guess by itself |
| Needs attention | `GET /attention` | — | Open prompts, section 2b |
| Needs attention | `POST /attention/{id}` | `{choice}`, one of the item's `choices` | `202`; the service acts as section 2b says (some answers are checked with a touch, some are not) and closes the item, or answers `409 cover_open` while any cover is off and the choice needs them on |
| Search, Setup | `POST /pockets/{pocket_id}/suspect` | — | A person says a pocket was disturbed ("I moved cards in here by hand"): a `suspect` row, cause `user` (ICD-05 3.6). The planner works round it and a re-verify is offered |
| Export | `GET /export/moxfield.csv`, `GET /export/decklist.txt` | optional `?deck_id=` | A file; moves nothing (ADR-0011, call C-06). Missing cards are left out; `name_only` cards are exported by name only (ICD-05 3.4, 3.7) |
| Setup | `POST /jobs` | `{kind: "calibrate", what}` | `201 {job_id}`. `what` is `columns`, `levels` or `camera_focus` in this draft; the calibration job's task replaces them with T-0098's `full`, `bin`, `verify`, `restore`, `camera_focus` and adds `GET /calibration` (open, below) |
| Setup | `GET /pockets` | — | Every pocket: `{pocket_id, role, column, k, level, row, count, state, cause?}` for the wall map; `state` `ok`, `suspect`, `uncalibrated` or `absent` (ICD-05 `pocket_state`, 3.10), `cause` from `pocket_check_log` (ICD-05 3.6). Pockets of a `gone` column are left out |
| Setup | `POST /jobs` | `{kind: "add_column"}` | `201 {job_id}`. "Add a column" (ADR-0027 section 3): the retriever parks in the tower and holds; an `add_column` item (2b) says what to do; the job waits for the cover loop to close, then counts, calibrates and touches the new column (`STATE_MACHINE.md` section 11) and ends with the new `wall`. Refused as intake |
| Setup | `POST /jobs` | `{kind: "check_columns"}` | `201 {job_id}`. Calibrates and touches every `uncalibrated` column and every pocket doubted for `wall_changed`. The service starts it by itself after a count that added or brought back a column |
| Setup | `POST /jobs` | `{kind: "empty_column", column}` | "Empty a column" (ADR-0027 section 6): moves the column's cards to free pockets in the other ready columns (`Machine.empty_column`, the reference choice of pockets), then the job ends saying the column can come off. Refused with `wall_full` before anything moves when they do not fit; `column` must be 2 or more (the starter does not come off) and `ready` |
| Setup | `GET /settings`, `PUT /settings` | `{screen_dim_after_s}` | The machine screen's one setting (ADR-0025): seconds without a touch before the backlight dims, default 300 `[assumed, ADR-0025]`. Also in `/status` so the screen reads it at boot |

Job kinds the service also starts by itself, visible through `GET /jobs/{id}`: `reverify`, `resolve` (finding T-0059).

### 2a. `GET /status`

```
{
  state:            "starting" | "idle" | "running" | "waiting_for_person" | "tray_open" | "fault",
  fault_cause?:     section 2c, when state is "fault",
  job?:             the running or paused job (2d), or null,
  last_job?:        {job_id, kind, state, ended_at} of the last job that ended, or null,
  counts:           {stored, checked_out, missing, review, attention},
  trays: [          one per tray, feed first:
    {tray: "feed" | "retrieved" | "reject", pocket_id, seated, cards_estimate, full,
     state: "empty" | "holding" | "ready_to_empty" | "open"} ],
  covers:           {closed: true | false | null, opened_at?},
  pockets:          {storage, suspect},
  wall:             {columns, counted, travel_mm, column_states: [{column, state, storage_pockets, capacity, cards}],
                     capacity: {storage_pockets, cards, planned, filed, free}, not_connected, ask_which: [...]},
  screen_dim_after_s,
  version:          {service, app, index?}
}
```

- **`state`** maps the service's states (`STATE_MACHINE.md` section 4): `BOOT`/`RECOVER` → `starting`; `IDLE` with
  no job → `idle`; a cycle under a job → `running`; `JAMMED`, `LOOSE`, a tray held over, an open `retrieved_tray`
  or `cover_open` prompt → `waiting_for_person`; `TRAY_OPEN` → `tray_open`; `FAULT` → `fault`.
- **`trays[].state`**: `holding` — cards were delivered by a job still running; **`ready_to_empty`** — the
  retrieval ended and its cards wait to be taken (the Retrieve screen's "Ready: 2 cards in the retrieved tray");
  `open` — the tray is out. `cards_estimate` is the pile's last touched height ÷ 0.305 mm a card `[verified:
  https://mtg.wiki/page/Card, 2026-12-01, via params.py]`, rounded, and `null` once the tray has been opened, until it
  is touched again (the service forgets the height, `STATE_MACHINE.md` section 4). The screens print it as "about N".
  `full` is true at the tray's `capacity` (ICD-05 `pocket.capacity`, 100 `[assumed]`).
- **`covers.closed`** is the cover loop (ADR-0018, ICD-02 `^PA0`): `true` with every lid and back cover on, `false`
  with any off, **`null` until the loop is read by the service** (no task yet; `STATE_MACHINE.md` has no cover row).
  While it is `null` the app treats covers as on and skips the "put the cover back" step.
- **`counts.missing`** is the ICD-05 `missing` view's size. **`pockets.suspect` = 0 means "no doubt recorded", not
  "verified"**: a card moved by hand stays unmarked until the next touch there (finding T-0176). No screen says
  "verified" from it.
- **`wall`** (ADR-0027, T-0170; `wall.capacity` in `software/service/wall.py`, `Machine.wall_status`):
  - `columns`: columns on the wall now (2 to 4); `counted` false while the count is unknown (the cover loop opened
    and has not closed, the firmware restarted and the service has not yet counted again (T-0233), or a `wall_count`
    fault). The service reads the firmware's own count for it (ICD-03 section 2 `_CC.wall_columns`), so `counted`
    turns false as soon as the firmware has restarted, even one nobody reported (T-0235); `travel_mm` the last `MEASURE_WALL` travel, for Setup.
  - `column_states`: one per column the catalog knows, from 0 at the tower: `state` is ICD-05's `column_state`:
    `ready`, `uncalibrated` (counted, not yet checked: nothing is filed there), `absent` (in the catalog, not on the
    wall: "not connected"); `gone` columns are left out. The app words columns from 1 ("column 3"), as in 2b.
  - `capacity`: storage pockets of the `ready` columns only, and their cards at `pocket.capacity` each (17, 29, 41
    pockets; 1,700, 2,900, 4,100 cards at two, three, four columns `[derived from assumed: ADR-0027 section 7, 100 a
    pocket]`); `planned` is 85 % of `cards`, the fill the architecture plans for `[assumed]`; `filed` the cards in
    them; `free` = `cards` − `filed`. A suspect pocket stays in: doubt is temporary.
  - `not_connected`: cards in `absent` columns. `ask_which`: when a middle column could have been the one taken
    off, the columns the person may name (the `column_missing` item, 2b); empty otherwise.
- **`version`**: `service` and `app` are the release's version strings; `index` is the card-data release the
  recogniser uses (ICD-06 section 5, finding T-0108). Shown under Setup.

### 2b. Attention items (`GET /attention`)

Every item: `{id, kind, opened_at, job_id?, where?, cover?, choices: [...], detail: {...}}`. A job that needs the
item answered is paused (`state: "waiting_for_person"`) until it is.

**Where to look.** `where` = `{pocket_id, column, k, level: "top" | "bottom", row: "rear" | "front"}`, from ICD-01
section 2 (bin `column` from 0 at the tower, pocket `k` 0 to 2 from the left; row 0 is the rear row). `cover` =
`{kind: "lid" | "back", column}`: the cover to lift, one per bin column (ADR-0027, ICD-01 joint frame), **chosen by
the service, so the app never computes covers from pocket ids**. The top level is reached through the lid, the
bottom level through the back cover (ADR-0018). For a `loose_card`, `where` is the column the head was over and
says `near: true` (where the card fell is not known). The app words column numbers from 1 for a person ("the lid
over column 2, the middle one").

| `kind` | Opened when | `choices` | What the service does with the answer | `detail` |
| --- | --- | --- | --- | --- |
| `jam` | `JAMMED`: a card lodged in a pocket mouth; the retriever parks in the tower and holds its motors (ADR-0018) | `pushed_in`, `taken_out` | Waits for the cover loop to close, then **one touch** to check (`STATE_MACHINE.md` section 5); if it disagrees the pocket stays suspect and the job carries on round it | `{card?}` the card that jammed, if catalogued |
| `loose_card` | `LOOSE`: the vacuum was lost where no pocket could catch the card; motors released; the card is now missing | `looked` | Waits for the cover loop to close, then `HOME`. **No touch checks this answer**: found or not changes nothing for the service (a found card comes back through the feed tray, ICD-05 3.7) | `{card?}` |
| `suspect_pocket` | A pocket became suspect (ICD-05 3.6) | `pocket_is_right`, `reverify` | `pocket_is_right` appends `verified` (cause `user`); `reverify` starts a `reverify` job (refused `busy` while a job runs: the item stays open) | `{cause, cards, reverify_seconds}`; `cause` is `pocket_check_log.cause`: `height_mismatch`, `jam`, `obstructed`, `pick_failed`, `spread`, `fault`, `user`, each with a sentence for the screen |
| `tray_open` | A tray opened **while a card is held over it** (`STATE_MACHINE.md` section 5). A tray out between cycles is `state: "tray_open"`, not an item | none: closing the tray answers it | Sets the card down once the tray is seated | `{tray, holding_card: true}` |
| `retrieved_tray_not_empty` | The retrieved tray was opened and closed and its touch reads neither `floor` nor the height it had: cards were partly taken | `took_all`, `put_back` | `took_all`: touches again (the person was asked to take the rest); `floor` makes every delivered card a `checkout` row (deck from the job). `put_back`: nothing changes; the cards stay delivered | `{cards_estimate, job_id}` |
| `cover_open` | The cover loop opened with no prompt asking for it, during a job (ADR-0018; needs the loop, see 2a) | `nothing_moved`, `cards_touched` | After the loop closes, touches every pocket under the lifted cover before trusting them; `cards_touched` also marks them suspect (cause `user`) | `{covers_open}` |
| `add_column` | An `add_column` job has parked the retriever (ADR-0027 section 3, steps 2 to 5) | none: the cover loop closing answers it | Counts, calibrates and touches the new column; closes the item; the job ends with `results: [{column, state}]` | `{steps: ["cap", "base", "bins", "frame", "lid", "cap"]}`, words for each step in the guide |
| `column_missing` | A count found fewer columns than the catalog (ADR-0027 section 6) | `put_back`, `gone`, and when `wall.ask_which` is not empty `taken` with `{column}` from it | `put_back`: nothing until the count rises (the column comes back `uncalibrated` and is checked). `gone`: its cards become missing (`column_gone`, ICD-05 3.10); the item closes. `taken`: the catalog follows the columns that shifted (`column_shift`), then a `check_columns` job touches them | `{absent: [column], cards, ask_which}` |
| `fault` | `FAULT` (section 2c) | `fault_cleared` | Runs recovery from the journal (`STATE_MACHINE.md` section 7): it finishes the cycle, or ends in `fault` again with the same or a new cause | `{cause, card_held, sensor?}`; `card_held` true when a card is on the cup with the pump on |

### 2c. Fault causes

`fault` carries one cause, the service's (`STATE_MACHINE.md` sections 4 and 8). The prompt names it in words and
says what to look at.

| `cause` | The service saw | The prompt asks a person to |
| --- | --- | --- |
| `switch_failed` | A touch that never tripped, or tripped before moving: the cup's contact switch cannot be trusted | Look at the cup switch and its wire; a card on the cup stays held |
| `home_failed` | `HOME` failed: the retriever did not reach a home switch | Look for anything in the retriever's way through the tower lid |
| `recovery_failed` | Recovery was refused three times | Look at the machine; restart it if it stays |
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
{job_id, kind, state, started_at, ended_at?, done, total?, seconds_left?, feed_estimate?,
 results: [...], stopped_because?}
```

- `state`: `running`, `waiting_for_person`, `finished`, `cancelled`, `failed`. There is no queue (section 1).
- `started_at` for "started 10:42". `total` is null for intake (the feed pile is not counted); `feed_estimate` is
  the feed pile's last touched height as cards, "about 50 left", an estimate as in 2a.
- `results`: per card, `{card_id?, scryfall_id?, outcome, pocket_id?}`; for intake `outcome` is `exact`, `name_only`
  or `rejected`, so the summary reads "39 exact, 40 to review, 2 in the reject tray"; for a retrieval `delivered`,
  `already_on_tray`, `unavailable`.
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
  | `fault` | `failed` | The machine went to `fault` and a person restarted the service instead of answering; `detail.cause` |
  | `unavailable` | `finished` | Retrieval: some cards could not be reached (a pocket became suspect, a pick missed three times); listed in `results` |

### 3. What the app must not assume

- A card in a suspect pocket is still in search results, marked `not_retrievable` (ICD-05 section 3.6).
- A "confident" identification can still be the wrong printing (ICD-06 section 3), so **any card can be corrected**,
  not only the queued ones (R4): Search → a printing → its copies → "Wrong printing?" (`POST /cards/{card_id}/identity`).
- A first deck pull runs for hours (finding T-0019): the Retrieve screen shows the estimate before the user confirms,
  and a job survives the browser closing and the service restarting.
- No suspect pockets is not "verified" (2a).
- `covers.closed` may be `null`; the answer buttons do not wait for a loop that is not read.

## Verification

- To add with the app shell: an OpenAPI file generated from the service and checked in CI against section 2; a fake
  ICD-04 server for the app shell's browser tests; the end-to-end suite (`sim`) drives intake, search, retrieve,
  review, a correction and a jam through this API against the twin.
- Cold-read: `docs` writes the user manual from this table and the eight screens only.

## Open in this draft

- Calibration: T-0098's `what` values and `GET /calibration` (`lanes/fw/findings/T-0098.md`), with the calibration job.
- The calibration inside `add_column` and `check_columns` is a stand-in in the service model until the calibration job
  exists (T-0131 proposed it).
- Whether the app or the service parses a pasted decklist; image storage and `photo_url` lifetime (ICD-05 section 5);
  any authentication if remote access returns (ADR-0011).
- Reading the cover loop in the service (`covers.closed`, `cover_open`) and a `STATE_MACHINE.md` row for it.
- No machine-readable form or test yet (T-0154 row 7).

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
