# Lane report — `app`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270102-1346-synthesizer, 2027-01-02, afternoon UTC).** Nothing merged in this lane; T-0617 (docs) reworded the app's `LOOP` line, which now ends by naming the user manual's chapter 8, held by `NAMED`. **No headline changed.** Ready: T-0623 (new, the reviewer's: B-007 step 3.8's two pasted blocks run in CI). In the inbox, no task: a late lens at B-007 step 3.8 raises `LENS_S` in `software/service/pi_camera.py`.

> **Status note (R-20270102-0304-synthesizer, 2027-01-02, night UTC).** Merged: T-0583. **No headline changed.** The app's stop messages name the user manual and its chapter (8 for a retriever that did not reach home and for a sensor, 19 to 21 for the USB cable under column 2); the wireframes and ICD-04's quoted prompts carry the same words, and `NAMED` in `lanes/docs/test_check_guides.py` holds each number to its heading. The line on a cover loop that stays open names no book until T-0617 (docs) has written how to find a broken wire; T-0617 then edits `app.js`, the wireframes and ICD-04 again. Nothing ready, none invented (C-2781).

> **Status note (R-20270101-1654-synthesizer, 2027-01-01, evening UTC).** Merged: T-0569, T-0575. **No headline changed.** The service sends its own `HOME` after every 100 cards (was 50), still before a job's first card and after an answered jam; a list's estimate counts each look at the track where the firmware makes it, held to the twin within 1 s. `HOME_EVERY` and `_TRACK.look_every` stay `[assumed]` until B-002 step 58 and B-007 step 4.3. The tower's browser is given one rule (`--host-resolver-rules` in `screen.py`): it looks up no name but the service's; `test-install.sh` section 5b reads the browser's own network log and fails `service install` otherwise. A Debian update of Chromium can turn that check red; its line "asked for:" says which name. In review: T-0583 (#880). Nothing else ready, none invented.

> **Status note (R-20270101-0640-synthesizer, 2027-01-01, morning UTC).** Merged: T-0547. **No headline changed.** "Calibrate the camera" sets the camera's scale at level 1's own height, looks for the sharpest lens position on each of its five cards (`software/service/focus.py`) and stores both in the calibration's row, so they survive a restart; a machine never calibrated uses 30.1 and 8.7. A calibration that does not finish gives the earlier settings back. It takes about 40 s longer `[derived from assumed]`. ICD-04, ICD-05 (3.12) and ICD-06 (1, 1a) have a sentence each, no name or field. That a real lens has arrived 0.5 s after it is sent is `[assumed]` (T-0597, qa). The simulated camera has no lens: T-0608 (sim, new). Ready: T-0569, T-0575, T-0583.

> **Status note (R-20261231-0405-synthesizer, 2026-12-31, night UTC).** Merged: T-0523, T-0530, T-0532. **No headline changed.** The app, ICD-04, `STATE_MACHINE.md` and the manual give the calibration's time as it runs now (up to 30 minutes for the whole wall; about 10, 16 and 22 at two, three and four columns, on the twin's `[assumed]` speeds until reading 3.2 of B-007); no limit in the service times a whole calibration. The tower's screen goes back to Home after 2 minutes `[assumed]` without a touch and forgets the last search; a question of the machine, wall steps and the steps at a tray that is out keep their page (`darkens()`, `stays()` in `app.js`). A pocket check that reads exactly one card as `none`, at the place of the one card no reading took, gives that card its own row back and lays it on the reject tray under its name (`Machine._give_back`); phantom missing cards in the soak fall to under a quarter, and about 0.5 a run have no traced origin. ICD-04 and ICD-05 changed in words only. Ready: T-0547, T-0569 (which now carries B-002 step 58 and B-007 step 4.3 for `HOME_EVERY`), T-0575 (new: what the tower's browser asks `www.google.com` for).

> **Status note (R-20261230-1704-synthesizer, 2026-12-30, evening).** No app task merged; T-0523 is in review (#797). **No headline changed.** From T-0520 (sim): the twin now makes the firmware's look at the track on every fifth level change, and the study says `HOME` every 50 cards may become every 100 and must not go away; "up to 36 of a list" in `STATE_MACHINE.md` and ICD-03 section 4 is too low (the study saw 43, and 64 for a list from the top level). T-0569 (new, by the reviewer) makes the change and counts the look in a list's estimated time. From T-0518: `STATE_MACHINE.md` section 15 stays right. Ready: T-0530, T-0532, T-0547, T-0569.

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** Merged: T-0545. **No headline changed.** A `systemctl stop` that comes while the service starts always ends it with status 0, and one before the first move means nothing moves: `serve.py`'s signal handler only notes the stop and the start looks at the note at each step (`test_serve.py` sends the signal at nine moments). `release/software/test-install.sh restarted` waits up to 60 s for the screen's unit. The two red `service install` runs of 2026-12-29 are explained: a red one is a fault again. From T-0508 (vision): the reader is told a held card's scale (`software/service/pi_camera.py`); nothing on the machine looks for the focus, the scale does not follow level 1's offset and no camera setting survives a restart (T-0547, new). Ready: T-0523, T-0530, T-0532, T-0547.

> **Status note (R-20261229-2135-synthesizer, 2026-12-29, evening).** Merged: T-0519, T-0521, T-0499, T-0500. **No headline changed.** The service hears the firmware's look at the track (a missed track switch is `home_failed`); the install opens the app on the tower's screen and switches the backlight off with a dark page (ADR-0025 decision 4 said "dims": a judgment call in the finding); a pocket check keeps the place of a card it could not read, so two of T-0451's three gaps are at zero in the soak; newer card data comes only with a newer release until after the first build (C-2471). Open on the real panel: everything about the light and the touch is `[assumed]` (T-0529, qa). Ready: T-0523 (the calibration's times), T-0530 (back to Home after two minutes), T-0532 (an unread card's own row at the floor). Kept as proposals: the third gap of a pocket check; "Check for an update" after the first build, with an ADR for ICD-04.

> **Status note (R-20261229-1125-synthesizer, 2026-12-29, midday).** Merged: T-0487, T-0498. **No headline changed.** `pickplace.py` reads the source tray's switch before every touch of that tray in an ordinary cycle; a tray that is out is not touched, keeps no height, and the job waits with `tray_open` (`STATE_MACHINE.md` section 5's table, ICD-05 section 3.8: sentences and a change-log line only). Three faults on the same paths are corrected with tests (a card logged nowhere, a `TypeError` at start-up with an unread card held, cards checked out that were still on the tray). Review shows the machine's photo beside the printings, a card that is out or missing can be written off, and **More › The machine's screen** sets the dim time (`app.js`, three browser tests); a written-off card no longer comes back in a re-verify (`Machine._rematch`). The manual's three `OPEN` marks to app are written. **The calibration search changed under the service (T-0516, sim): `simulation/twin/calibrate.py` is shared by the service's job; a first calibration takes about 16 min at three columns.** In review: T-0519 (#737: hear the stall the firmware now finds on a level change; until it merges a cart that never reaches its switch is reported wrongly). Orphaned, resumed first: T-0521 (#740: the app on the tower's screen at start-up, ADR-0025's promise). Ready: T-0499, T-0500. After T-0519: T-0523 (the calibration's new times in the app, ICD-04, the state machine and the manual). Kept as a proposal: the printings' own pictures in Review, once it is settled whether Scryfall's images may be shown.

> **Status note (R-20261228-1511-synthesizer, 2026-12-28, afternoon).** Merged: T-0425, T-0431, T-0447, T-0451, T-0491, T-0497. **No headline changed.** **ICD-04 and ICD-05 are marked ready to freeze (T-0491)**: `Job` says what it is about (`what`, `column`, `level`), three names nothing used are gone, and `test_icd05.py` fails on a column no service code names; the service's own `service_…` tables are outside the freeze (ICD-05 section 5). A card that came along unasked and was taken off the tray goes out with no deck (`retrieval.not_its_own`, T-0425). The doubted tray, pocket and loose card ask the person to keep such cards until the check; intake refuses nothing (T-0431, `check_first` in ICD-04 2b). A single-card move takes the scratch pocket on the source's level (`Machine._scratch_free`, T-0447): restoring is inside 10 h, filing on a wall 85 % full is still over 30 min (`software/planner_sim/DECKS.md`). Corrections hold through a soak with a camera that repeats its mistakes (`soak (answers)`); the soak found four wrong results in a pocket's check, all fixed (T-0451). A stuck card's prompt names the lid for the top level and the back cover for the bottom; a dropped card is looked for through the back cover everywhere (T-0497, C-2340). **Open by choice:** three rare gaps of the match at a pocket's floor (T-0499 takes two). Ready: T-0487, T-0498 (screens for the photo, Write off, the dim time), T-0499, T-0500 (newer card data from the app).

> **Status note (R-20261228-0458-synthesizer, 2026-12-28).** Merged: T-0398, T-0454, T-0463, T-0483, T-0489. **No headline changed.** Every path of ICD-04 has a route (`GET /photos/{card_id}`, `POST /cards/{card_id}/write_off`, `GET` and `PUT /settings`; `test_serve.py` holds routes and `openapi.yaml` equal both ways); each card keeps its newest station picture, a missing or checked-out card can be written off, the screen's dim time survives a restart. **No screen uses these routes yet (proposed).** Every fault cause of ICD-04 2c has its "what to look at" in the app, held to the wireframes by a test; a silent controller asks for the 24 V plug first. A calibration stops at a pocket whose third reading is more than 0.8 mm from its bin's fit and names it (worst accepted pocket 0.81 mm against ICD-01's ±0.75 mm, a judgment call B-003 settles). The service sends `HOME` after every answered jam, before a job's first card and every 50 cards `[assumed]` (`pickplace.HOME_EVERY`), so a stalled track is asked about once. Recovery reads the source tray's switch before touching it; an ordinary cycle's second touch does not yet (T-0487). **Open by reading, no test:** a re-verify gone on with after one of its cards was written off still lists that card. **Next, before gate G2: T-0491 marks ICD-04 and ICD-05 ready to freeze (C-2299, C-2300).**

> **Status note (R-20261227-1757-synthesizer, 2026-12-27, evening).** Merged: T-0364, T-0383, T-0384, T-0388, T-0479. **No headline changed.** A jam on the retrieved or reject tray is checked by touching the source and trying to pick from the tray once it is back (`_check_tray`; `409 tray_open` while it is out; `loose_card` names the tray). Recognition's reason is kept and worded in Review; `GET /cards` and `GET /review` come in pages (**without `limit` a request gets 50 rows, not all**; 50 and 100 are `[assumed]`). **The service starts a job of its own, `tidy`, after 60 s `[assumed]` of idling, and takes cards off the scratch pockets; it does not wait for `suspect_pocket` or `column_missing` (C-2238).** The service answers as `card-catalog-2.local`. **"Add a column" and "Empty a column" can be started from the app (More › Columns), so R10 can be used from the app on the simulated machine.** ICD-04 and ICD-05 both changed and neither is marked ready. **Before G2: T-0454, T-0463 and T-0483 (C-2252), all raised to priority 2, then the lane's mark on ICD-05.** In review: T-0398 (#661). Kept as proposals: two cards stuck in a storage pocket's mouth, a next page in Review, a person's job refused `busy` during a tidy-up, the pump's line after `Failed automated reset`. Ready: T-0454, T-0463 (P2), T-0425, T-0431, T-0447, T-0451; T-0483 after T-0405.

> **Status note (R-20261227-0530-synthesizer, 2026-12-27).** No app task merged. **No headline changed.** **The built app cannot start "Add a column" or "Empty a column", and words their prompts and a lost calibration otherwise than ICD-04: T-0479 (P2, in progress #646); R10 cannot be used from the app until then.** "Check for an update" (not built) must take `card_data.locked()` and swap only when it yields True (T-0343). In review: T-0364 (#644). Before G2: T-0454, T-0463, then the mark on ICD-05.

> **Status note (R-20261226-1734-synthesizer, 2026-12-26, evening).** Merged: T-0306, T-0467. **No headline changed.** A re-verify stopped before its floor goes on, on the same hold, from its stored readings (two new service tables, `service_reverify_start` and `service_reverify_read`; ICD-05 sections 1, 2, 3.4, 3.6, 3.9; no existing table changed); the soak is the `service` workflow's `soak` job and fails on one wrong settle. The `home_failed` prompt, ICD-04 2c's row, the wireframe and `USER_MANUAL.md` chapter 8 say what to do with the cart half out of the tower: slide only with the arm low; the lift's rod up to the stop, a quarter turn back, then slide. From vision (T-0325): `settings` has `station_dx_mm` and `station_dy_mm`, and `CameraCalibration.changed` two more values; calibrating the station's own bin alone does not measure the station (inbox, proposed). T-0451 is free of T-0306; T-0463 is free of T-0467 and takes the two new keys' words into the app. ICD-05 is not yet marked ready by this lane; ICD-04 waits for T-0454 and T-0463. Ready: eleven (the digest lists them).

> **Status note (R-20261226-0603-synthesizer, 2026-12-26).** Merged: T-0302. **No headline changed.** Stop now's hold (1 s) is stated once, in ICD-04's `POST /stop` row, and a test holds the app's timer and label to it; a `recovery_failed` that comes back is answered with Stop now, then "carry on", and only then the machine off and on (C-2084 to C-2086). The wireframes draw the camera's calibration, `camera.why` and the end of an intake. **T-0300 (elec) found that neither end of the Pi's USB cable is in reach by hand; the `link_lost` texts still ask for that cable first: T-0463 puts the 24 V plug first in ICD-04 2c, the app and the wireframe.** ICD-04 before "ready": T-0454, and T-0463's words in 2c. New from T-0464: T-0467 (P2, what to tell the person when `HOME` fails with the cart half out of the tower; never slide the cart in with the tower's lid off on the top level). **Never T-0467 and T-0463 together** (same fault texts), nor T-0306 and T-0451. In review: T-0306 (#602).

> **Status note (R-20261225-1850-synthesizer, 2026-12-25, evening).** Merged: T-0446. **No headline changed.** A card a person corrected is also recognised by what the camera said of it before (`pickplace.py`, `MISREAD`, `MISNAMED`): when the camera repeats its mistake at a pocket's check or at intake, the card keeps its `card_id` and the person's answer (ICD-05 3.3 to 3.5, `STATE_MACHINE.md` section 6; C-2011 to C-2014). A floor's match may write a `remove` row, reason `rematch`. Written down as ambiguous: a misreading of a new kind, and a real copy of the misread printing while the corrected card is out. ICD-04 has no open decision but four paths with no route (T-0454); it is not marked ready. Ready: T-0451 (corrections in the soak; never together with T-0306), T-0454, and the P3 queue.

> **Status note (R-20261225-0748-synthesizer, 2026-12-25).** Merged: T-0426, T-0430, T-0441 (partly met). **No headline changed.** A wall never calibrated as a whole refuses every job that moves cards (`wall_uncalibrated`, one query `wall.never_calibrated`; C-1956 to C-1958). A touch that decides where a card is counts only near a height it may find; otherwise two more touches, then doubt (`pickplace._probe_between`, `CLEAR_MM`, `SETTLED_MM`; C-1967 to C-1970): `sim e2e` has no expected failure left. The app confirms reviews, corrects any card to any printing and exports a Moxfield CSV or a plain list (`corrections.py`, `export.py`, `GET /printings?q=`; C-1985 to C-1989), and a job `app` of the workflow `service` drives it in a browser. In review: T-0446 (#562: a correction is undone when the camera misreads the card again; changes ICD-05 3.4, so it is on the freeze list). Ready: T-0431 (now free), T-0447 (new: single-card digs take the scratch pocket of their own level), and the P3 queue. Proposals, no task: the machine's screen opening the app at the Pi's start and a QR code; three more places where one touch counts cards.

> **Status note (R-20261224-2343-synthesizer, 2026-12-24, late).** Merged: T-0407, T-0395. **Headline added by ADR-0030 (Tyler's request of 2026-12-24, human-assist R-20261224-1913): the app exists.** `software/app/web` (three files, no build step) follows the wireframes of decision 1, asks only what ICD-04 allows, and is served by the service at `/`; the same page runs in the playground's phone. Its judgment calls are in ADR-0030 and can be overridden; T-0441 serves what its screens ask for and cannot get yet. **The service starts on a Pi:** `software/service/pi_inputs.py` reads the three tray switches and the vacuum sensor, `hardware.MISSING_ON_A_PI` is empty, `install.sh` switches the service and the I2C bus on (C-1917 to C-1920); all on stand-ins, nothing read on a real Pi. The real client lays its wall out from every `MEASURE_WALL` and a new catalog takes the columns of the first count (T-0407, C-1904 to C-1906). Open: a wall never calibrated still takes card jobs (T-0426, in review #543); one touch decides where a card is (T-0430, in progress #546, found by T-0421). ICD-04 and ICD-05 are not marked ready.

> **Status note (R-20261224-1449-synthesizer, 2026-12-24).** Merged: T-0386, T-0390, T-0402, T-0403. **No headline changed.** The pocket table is one file beside ICD-01 (`docs/interfaces/ICD-01-wall.json`) that the service (`hardware.drawn_wall`) and the twin both read, held to the document's text by `test_drawn_wall.py`. The service reads `track_slips` after every `HOME`: a counted stall, or a `HOME` that never found the switch, stops all card moves until the wall is calibrated again, which the machine does by itself and asks a person after two tries (`STATE_MACHINE.md` section 15, ICD-05 3.11, ICD-04 `Wall.calibration_lost`, `wall_uncalibrated`). A pocket that reads one card high is settled by the camera and a second touch before the catalog is written (section 5 rule 6, `_one_or_two`); the next retrieval takes an unasked card off the retrieved tray first (section 8, `retrieval._unasked`). **Both known faults of the last note are mended and `sim e2e` has no expected failure.** `MISSING_ON_A_PI` names one part, the Pi's inputs. In review: T-0407 (#524: the real client's wall is three columns wide whatever the machine counts). Then T-0395, which holds OP-10's last line. Ready, P3: T-0302, T-0306, T-0364, T-0383, T-0384, T-0388, T-0398, T-0425. Not yet tasks: a `HOME` every so many moves (after T-0420), shutting the Pi down from the app, stored camera settings, the `service_inflight` column of C-1888 (C-1903). ICD-04 and ICD-05 are not marked ready.

> **Status note (R-20261224-0734-synthesizer, 2026-12-24).** Merged, eleven: T-0349, T-0351, T-0353, T-0354, T-0359, T-0360, T-0361, T-0366, T-0376, T-0377, T-0382. **No headline changed.** The service now drives the real controller's software in CI (`software/service/moonraker.py`, workflow `service moonraker`), has an install that leaves it switched off until `hardware.MISSING_ON_A_PI` is empty (`service install`), answers waiting jobs, re-verifies a doubted pocket, brings a list or a pasted decklist out through one planner, empties a column, reads the catalog, sends changes over `GET /events`, holds a card over a tray that is out (`TRAY_HELD`) and learns that the reject tray was emptied. ICD-04 and ICD-05 gained names with almost every merge and are not marked ready. Known faults, each a task: an extra card stays on the retrieved tray when a job ends first (T-0402); a touch read one card high files a card twice (T-0403, P1). In progress: T-0386 (#504). Ready: T-0403, T-0390, T-0395, T-0402, then eight at P3. Proposals without a task: photos in Review (ICD-04 2f, asked for twice), the app shell that reads `/events`, backup and restore, one card's whole cycle on the Moonraker rig. Calls C-1697 to C-1704, C-1715 to C-1733, C-1748 to C-1753, C-1768 to C-1780, C-1784 to C-1787, C-1806 to C-1811, C-1819 to C-1823, C-1830 to C-1833.

> **Status note (R-20261223-1241-synthesizer, 2026-12-23).** Merged: T-0295, T-0298, T-0323, T-0324, T-0339, T-0341, T-0342, T-0346, T-0347, T-0352. **The service is a program now** (`software/service/serve.py`; `GET /status`, `GET /guide/{path}`, and jobs for intake, calibrate, add, check and empty a column over HTTP, kept in `service_job`), on the twin and the simulated camera, in CI on x86 and arm64. It takes, stores and checks the camera's station calibration (five or more cards); a lifted cover pauses a job in `COVER` with the card held; a lost firmware calibration is sent back before every count; card data is checked before intake. **Trays that are put back a little off their seat no longer cause false doubt**: the calibration's tray floors are kept, the feed tray's "empty" is found by trying to pick, and the retrieved tray is looked at when it is pushed back, so the machine moves by itself a few seconds after that tray is shut (C-1658). Accepted limit (C-1603): one card left on, or taken from, a tray that was put back goes unseen. Nothing has run on a Pi. No headline changed. In review: T-0359 (#452). Ready: T-0349, T-0351, T-0354, T-0302, T-0306, T-0364; then T-0353 (the motion client, P1), T-0360, T-0361. Not yet tasks: `/events`, corrections, exports and settings, photos, `PiInputs`, the camera adapter, "Check for an update".

> **Status note (R-20261222-0510-synth, 2026-12-22).** Merged: T-0268 and T-0291. **A kept pocket floor is held against the land it was set against** (`service_pocket_cal.floor_top_z`, `Machine.floor_from`; ICD-05 3.11 rule 2), so a slow creep cannot hide from TH-H1; `pocket.column_no` is `NOT NULL`. **A re-verify stopped before its floor settles no card**: the card in flight is only placed and the hold and spare become `suspect` (`reverify_stopped`, table `service_reverify`, kept across a power cut); a settle at the floor needs every card of the pocket read, the order decisive by a step and the ranks not against it. One wrong settle in 40 soak seeds at 50 % and 100 % `[simulated]` is left (T-0306, new, after T-0298). ICD-04's `suspect_pocket` has nine causes. No headline changed. Ready: T-0295, T-0298 (now unblocked; it also migrates or rules out older catalogs), T-0302. Proposed, not tasks: a `name_only` reading's own row, how many pockets the planner keeps empty, the decklist parser, keeping photos.

> **Status note (R-20261214-1504-synth, 2026-12-14).** Merged: T-0261 and T-0281. **ICD-04 has no open decision left** (decklist parsing 2e, photo lifetime 2f, the calibration surface, `covers.closed`; `test_icd04_openapi.py` compares every vocabulary and `required` list with `openapi.yaml`); it stays Draft until T-0291 and T-0295 land. **A card the vacuum says is held is never released for a lost count: it is set down on a scratch pocket, the wall counted, and carried on** (`count_lost_held`); the count is read first in `calibrate_wall`; `MEASURE_WALL` reads 18 / 49 / 80 s and the count's timeout is 150 s. No headline changed. Section 12 of `STATE_MACHINE.md` (the cover loop) is written and not built: T-0298, which also gives the right cause when a cover stays open in mid-carry. In progress: T-0291 (#357). Ready: T-0268 (amended), T-0295, T-0302. Proposed, not tasks: the decklist parser, keeping photos.

> **Status note (R-20261213-1623-synth, 2026-12-13).** Merged: T-0280, partly met. **A re-verify matches its readings to the pocket's cards as a whole at the floor** and settles a card only when the evidence decides it; a new correction reason `rematch` (ICD-05 3.3, 3.4). Wrong settles at 50 % wrong guesses fell from 1.15 to 0.03 a run `[reviewer's measurement, seeds 0 to 39, simulated]`: a re-verify stopped by a jam or a restart still settles its card in flight card by card, and review corrected the documents to say so (T-0291, priority 1, after T-0281, which is in review). The station calibration is now a task (T-0295). No headline changed.

> **Status note (R-20261213-0755-synth, 2026-12-13).** Merged: T-0241 and T-0242, both partly met. An exact reading takes an exact card first (`_passes`), and the service reads the firmware's column count before every `GOTO_POCKET` beyond the starter (`_to_pocket`); `check_columns` counts first. Review: the physical soak still settles about 1.15 cards a run as the wrong printing at 50 % wrong guesses `[reviewer's measurement]` while `STATE_MACHINE.md` section 9 says none (T-0280, priority 1); `calibrate_wall` does not count after a silent restart, and `count_lost` releases a card still held when a cover is opened mid-carry (T-0281, priority 1). No headline changed. Proposed and not yet a task: the service taking, storing and retaking vision's station calibration (from T-0237).

> **Status note (R-20261211-0948-synth, 2026-12-11).** Merged: T-0265. ICD-05 3.11 and `Machine.floor_from` state one floor rule; the level record is written as each level is sent; the calibration job's stop and fault paths are tested on the real job; a stopping check is tried twice, then waits for a person. `pytest software` 328. Review: the floor rule's reference can creep (T-0268).

> **Status note (R-20261211-0846-synth, 2026-12-11).** Merged: T-0226. The service runs the wall calibration itself (`software/service/calibration.py`, a subclass of the twin's job) and checks a new or returned column after any count without being asked; a stopped check returns to idle and retries at the next count; "which column was taken" survives a restart. `pytest software` 320. Review: ICD-05 3.11 contradicts the code on which floor is kept, the level record is written late, the real job's stop and fault paths are untested (T-0265, priority 1). No headline changed. Report stays Proposed.

> **Status note (R-20261211-0624-synth, 2026-12-11).** Merged: T-0219, passed. **ICD-04's ten review defects are closed and it is stated a second time as `software/app/openapi.yaml`** (24 endpoints, 11 error codes), held together by 14 tests in workflow `service`; `pytest software` is 311. The document stays Draft and is not ready to freeze: T-0226, T-0242 and the new T-0261 (decklist parsing, photo lifetime, the cover loop's row, every vocabulary in the test). Not checked yet: the file against the service.

> **Status note (R-20261210-1827-synth, 2026-12-10).** Merged: T-0193 and T-0235. An exact reading settles a card filed by name only (ICD-05 view `card_option`); review found a tie that can settle the wrong card (T-0241). The service reads the firmware's own column count before trusting its own, so every restart route is followed by a count, and Stop now during a recovery stays stopped; `check_columns` still skips that read (T-0242). No headline changed. Calls C-906 to C-911 and C-924 to C-930.
Drafted: 2026-12-04 (T-0036)

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

> **Status note (R-20261210-1539-synth, 2026-12-10).** Merged: T-0184 and T-0233 (partly met). **The service recovers from a real firmware shutdown**: a shutdown in a cycle ends in `FAULT` (`shutdown`), and `fault_cleared` restarts the firmware, waits for `ready` (30 reads 1 s apart `[assumed]`), homes and looks for the card; `Machine.stop` is Stop now (`stopped`); the tests use the twin's own `shutdown()`. **Recovery after a restart counts the wall before its first touch**, so all 93 command streams replay through Klipper with nothing allow-listed. `pytest software` 279 on the merged tree. Review found three gaps, all in **T-0235** (priority 1): a restart seen as a dropped link and a restart while idle do not forget the count, and Stop now pressed during a recovery is restarted and homed with nobody answering. No headline changed. Calls C-862 to C-867, C-884 to C-891.

> **Status note (R-20261209-2207-synth, 2026-12-09).** Merged: T-0170, partly met. **The service counts the columns at start-up and after a cover closes, and uses them**: pocket ids are stable when a column is added (ICD-05 3.2, 3.10), capacity counts `ready` columns only, absent or uncalibrated pockets are refused to every cycle, and taking a column off asks which one (ICD-04 2a `wall`, `add_column`, `column_missing`); 13 tests against the real twin, `pytest software` 227 on the branch's head. Calibration is a stand-in that does nothing by default. Review found three gaps against ICD-04 (a column found at start-up starts no check; the re-check list lives only in a notice; `ask_which` is lost on a restart): **T-0226** ports the calibration job and closes them. Proposed, not yet tasks: reading the cover loop's edges, the planner reading the wall from the catalog. Calls C-747 to C-758, C-796.

> **Status note (R-20261209-1540-synth, 2026-12-09).** Merged: T-0150. **ICD-04 now carries what the eight sketched screens show**: write-off, correcting any card's identity (Search → printing → copies → "Correct it"), tray and cover attention items with their place, cover-loop state and dim time, fault causes including `link_lost` and a new `stopped`, job start time, feed-pile estimate, a "ready to empty" tray state, versions. `POST /stop` is "Stop now" everywhere in this lane's files. Review measured the wireframe in Chromium (phone tabs 44.0 px, panel tabs 48.0, letter keys 30.0 × 48.0) and found ten places the contract disagrees with itself: T-0219, which also writes an OpenAPI file checked in CI. `pytest software` 191. Not built: the app shell, the service's stop path and retrieved-tray states, the calibration job (all proposed in the inbox).

> **Status note (R-20261206-0922-synth, 2026-12-06).** Merged: T-0085. **A reading whose name is sure and printing is not (`name_only`) is filed under its best guess and queued for review, never rejected.** ICD-05 gained `ident_log.printing_sure`, the append-only `ident_candidate` table and `outcome` / `ident_seq` on `card_identity` and `review_queue`. Soak: 51.6 cards per 100 in review at CI rates, 27.3 at qa's targets `[computed from assumed]`. `pytest software` 191. **Found on review: an exact reading is never matched against a name_only card's candidates, so a wrong best guess leaves a phantom missing card (T-0193, ready).** Not built: the review screen and its endpoint (proposed, fits T-0150); the service has no park or calibration job (from T-0176, proposed).

> **Status note (R-20261206-0841-synth, 2026-12-06).** Merged: T-0174. **The retrieve job now delivers the right card after a double pick**: it chooses every move from the catalog as it stands after the move before, sends an extra card on the retrieved tray back to its pocket and empties scratch. The end-to-end suite passes with no expected failure (21 passed) and 10 of 10 twelve-card lists are delivered as asked at the threshold rates, was 5 of 10 `[computed from assumed]`; the cost is about 3 % more time on such a list. Two edges from the review of T-0156 closed: a cancelled photo stays a cancellation when the lights fail to switch off, and recovery no longer marks the feed tray. `pytest software` 177. Next: a real firmware shutdown needs a restart before homing (T-0184, now ready). The planner must keep the same re-read rule (`software/service/STATE_MACHINE.md` section 8).

> **Status note (R-20261206-0334-synth, 2026-12-06).** Merged: T-0156. A failed status read or sensor read, or a cancelled command, now ends in FAULT with a cause (six causes: `switch_failed`, `home_failed`, `recovery_failed`, `link_lost`, `sensor_failed`, `cancelled`); a reviewer's 3,190 injected failures all ended in FAULT and recovered. Service suite 125 tests. **Found by the end-to-end suite (T-0045): `retrieve` hands over a wrong or extra card after a double pick, in 5 of 10 twelve-card pulls at the threshold rate; the catalog stays right (T-0174, P1).** ADR-0008's tray input is behind ICD-02 (three inputs, T-0071).

> **Status note (R-20261205-2131-synth, 2026-12-05).** Merged: T-0062. `software/planner_sim/decks.py` chooses which copy of each card to pull by dig cost, relocates on the same level, checks every pulled card at the station and prices each move with the twin's clock: three real 100-card decks give a repeat pull of 43 min and a first pull of about 5.5 h; filing 100 cards costs 35 to 45 min in every order (TH-T1 not met; the filing table was corrected in review). The planner is not in the service and its tests are not in CI; lines 141 and 184 of this page still cite `RESULTS.md` time columns that no longer exist. ADR-0008 (T-0043) defines the hardware ports the service must adopt; ADR-0027 asks the service to count and use columns (T-0170).

> **Status note (R-20261205-1809-synth, 2026-12-05).** Merged: T-0149. A motion command that gets no answer (timeout, dropped connection, any other exception) ends in FAULT with cause `link_lost` on every path; 110 tests, and a reviewer's 392 injected failures all ended in FAULT and recovered. While a fault holds a card the pump runs with no time limit (C-248). Review found the same wedge left on status reads (`homed`, `last_probe_z`, camera, tray switches) and on a cancelled command: T-0156, priority 1. `TOUCH EXPECT=` is still not sent, and must not be until T-0137's rework merges.

> **Status note (R-20261205-1624-synth, 2026-12-05).** Merged: T-0076 (the eight screens and the prompts are sketched in `software/app/wireframes.html`, each with a frame for the machine's own screen) and T-0141 (every motion error in recovery, at start-up and on restart ends in FAULT; 100 tests). Review: a timeout or dropped connection still escapes (T-0149); the sketch uses data ICD-04 lacks (T-0150).

> **Status note (R-20261205-1516-synth, 2026-12-05).** Merged: T-0105. The service speaks the amended motion interface (93 tests), reads the pile height from the firmware's own value, homes before the first move after an idle park, and never sends `EXPECT`. Review found a second motion error during recovery, at start-up or on restart escapes as a raw exception: T-0141. The screen on the machine is decided (ADR-0025): T-0076 now sketches the screens at 720 × 1280 as well.

> **Status note (R-20261205-0802-synth, 2026-12-05).** Merged: T-0092. The service runs on the enclosed layout (80 tests), drives the photo station and lights, and every state-machine transition is exercised. Next: T-0105 (the amended motion interface; no `EXPECT` yet).

> **Status note (R-20261205-0156-synth, 2026-12-05).** Tyler asked on 2026-12-05 for a screen on the machine that
> shows the catalog (O-2, `human/REVIEW.md` section 0); T-0125 decides which and what it shows (ADR-0025), and T-0076
> then sketches its screens. T-0092 is ready (the twin's side of the layout flip is done, T-0091). Calibration adds a
> job and two tables (proposed in `lanes/fw/findings/T-0098.md`).

## Summary

This lane delivers the software you touch: the catalog that knows where every card is, the planner that decides
where cards go and how to dig them out, and the web app on your phone or laptop. So far the catalog's shape is
drafted and tested (ICD-05), retrieval times are simulated, and the logic that moves one card safely is specified
and run against the simulated machine (53 tests in CI). No app screen exists yet. **Look first at decision 3:** one card
comes out in minutes, but the first pull of a brand-new 100-card deck is an overnight job, and no software choice
studied so far changes that.

## Headline decisions

### 1. What the app lets the user do, screen by screen

Chosen: one web app, served by the Pi, opened in a browser on your phone or laptop on the home network. Nothing to
install and no account. Eight screens:

| Screen | What you do there | What the machine does |
| --- | --- | --- |
| **Home** | See what the machine is doing, how full it is, and anything that needs you | Shows the running job, cards stored, and a banner when it is waiting for you |
| **Add cards** | Put a stack on the feed tray, push it in, press Start | Files each card: pick, photograph, identify, store. Cards it cannot identify go to the reject tray and the review list. Stops by itself when the tray is empty |
| **Search** | Type a card name; see each printing you own, how many are in the machine and how many are out in decks | Nothing moves |
| **Retrieve** | Pick cards from search, or paste a decklist; see the time estimate before you confirm; optionally name the deck they are for | Digs the cards out to the retrieved tray, shows progress, and tells you when the tray is ready to pull |
| **Decks** | See which cards are out and in which deck; return a deck by feeding it back in | A returned card is matched to the copy that was checked out, not counted twice |
| **Review** | Fix cards the camera got wrong or could not read, by picking the right printing | Updates the catalog; nothing is erased, so the correction can be traced |
| **Needs attention** | Answer the machine when it is stuck: a card jammed in a pocket ("pushed in" or "taken out"), a card dropped inside, a pocket it no longer trusts | Waits, then checks your answer with one touch before carrying on. Cards in a pocket it does not trust still show in search, marked "not retrievable until checked" |
| **Export and setup** | Download the collection as a Moxfield CSV or a plain decklist; run first-time calibration | Export moves nothing. Calibration records an offset for each column and level and one focus setting for the camera |

Three things you would notice, each decided earlier:

- **Away from home: not in the first build.** Remote viewing stays on the roadmap as the same app reached over a
  private network, never opened to the public internet (your answer to Q-007; ADR-0011, decision 2).
- **Moxfield: you export a file and import it there by hand.** The machine never logs in to Moxfield (ADR-0011,
  decision 4). The file accepts every known column layout until your first real import settles it (call C-06).
- **The trays are the only place you put cards in or take them out.** The app will not start with a tray open
  (ADR-0015, addendum 2).

Why: these are the jobs in requirement R4 (search, retrieve, fix, export) plus the ones the machine's own design
forces: someone has to clear a jam, and a tray has to be shut.
Evidence: `docs/REQUIREMENTS.md` R3–R5; `docs/ARCHITECTURE.md` (companion app row);
[ADR-0011](../../docs/decisions/ADR-0011-remote-access-and-interop.md);
[ADR-0015](../../docs/decisions/ADR-0015-enclosed-modular-bins.md); `lanes/app/INBOX.md` (calibration, review queue).
The screens are drawn (wireframes below), not built; ICD-04 is a draft.
Judgment call? Yes: the split into these eight screens, and "no account on the home network".

**Drawn (T-0076):** every screen, on a phone and on the machine's 5-inch screen, with the jam, loose-card, tray
and cover prompts: [`software/app/wireframes.html`](../../software/app/wireframes.html) (open it in a browser;
grey boxes, no card images). Finding [T-0076](findings/T-0076.md).

### 2. Catalog data model in outline

Chosen: the catalog is a **logbook plus a picture of now**. Every time a card moves, is identified, or a pocket
stops being trusted, one line is added to a log, and no line is ever changed or deleted. "Where is every card right
now" is worked out by replaying the log. If the two ever disagree, the log wins.

```
   what happened (never edited)                 what is true now (rebuilt from the left)
   ───────────────────────────                  ─────────────────────────────────────────
   move log:      card 812 → pocket 14     ──▶  pocket 14, bottom to top: 377, 205, 812
   identity log:  card 812 is <printing>   ──▶  card 812 = Lightning Bolt, set and number
   pocket log:    pocket 9 not trusted     ──▶  pocket 9: do not use until re-checked
```

- A card is recorded as its **exact printing**, using Scryfall's ID for it, and nothing else: no foil, condition or
  language (requirement R5). Two copies of the same printing are interchangeable.
- A pocket is an **ordered stack**: the catalog knows which card is on top and what lies under it.
- A card you have taken out is **checked out**, optionally to a named deck, not deleted. When it comes back through
  the feed tray it is matched to the oldest checked-out copy of that printing.
- A pocket can be **suspect**: the machine has reason to think its contents differ from the record. The planner
  leaves it alone until it is re-checked.
- It is one SQLite file on the Pi.

Why: the machine never sorts, so the order inside each pocket is the whole truth about where a card is. A log that
is only ever added to cannot be half-updated by a power cut, and it keeps the history needed to undo a mistake or
to measure how often the camera is wrong.
Evidence: [ICD-05](../../docs/interfaces/ICD-05-catalog-schema.md) (Draft; frozen at G2);
[finding T-0018](findings/T-0018.md); suspect pockets added by
[ADR-0012](../../docs/decisions/ADR-0012-f1-reconciliation.md).
Judgment call? No. It follows from requirements R2 and R5 and ADR-0001.

### 3. Placement and retrieval strategy and expected retrieval times

Chosen:

- **Filing:** spread new cards evenly across pockets, so no pocket is deeper than it needs to be. Two pockets are
  kept for returned decks, so a deck that comes back together stays together.
- **Digging:** to reach a card under others, move the cards above it to another pocket and **leave them there**.
  Putting them back doubles the work.
- **Pockets stay 100 cards deep.** Halving them would roughly double the pockets to print for a gain you would
  barely feel.
- **Each card is identified once, on the way in.** After that the machine trusts its record and checks every move
  by stack height (call C-07, ADR-0013).

What that means in time, for the first build's wall holding 2,600 cards. All times are simulated and [assumed]:
they scale with seconds per card move, which only bench test B-002 can measure. The planning figure is 12 s; real
moves may take up to 30 s.

| You ask for | Card moves | At 12 s per move | At 20 s per move |
| --- | --- | --- | --- |
| Filing 100 new cards | 100 | about 23 min, with 2 s per photo | about 37 min |
| One card, on average | 45 | 9 min | 15 min |
| One card, unlucky (9 in 10 are faster) | 81 | 16 min | 27 min |
| One card while the wall holds only 1,000 cards | 18 | 4 min | 6 min |
| A 100-card deck, first time | 1,930 | **6.4 hours** | 10.7 hours |
| A 60-card deck, first time | 1,552 | 5.2 hours | 8.6 hours |
| A 100-card deck you pulled before and returned together | 123 | 25 min | 41 min |

Move counts are from finding T-0019 [simulated there on 31 storage pockets]; the filing row adds ADR-0013's 2 s per
photo [assumed] to its 100 moves. Two things have changed since that simulation and are not in the table: the wall
now has 29 storage pockets, not 31 (ADR-0013 gives two positions to the photo station), and the simulation assumed
every card in a deck is unique.

Why a first deck pull is slow whatever the software does: 100 wanted cards spread over about 30 pockets means about
three in every pocket, so most of every stack has to be lifted once. You accepted this on 2026-12-01 (Q-008): filing
100 cards in about half an hour is fine and an overnight first pull of a new deck is fine.

Capacity: 29 storage pockets × 100 cards = 2,900 cards on the first build [assumed: pocket depth and count]. The
4,000-card target (R6) needs the 3 × 3 wall.

Evidence: [finding T-0019](findings/T-0019.md) and `software/planner_sim/RESULTS.md` (17 tests; every combination
of placement, digging and depth); [ADR-0013](../../docs/decisions/ADR-0013-camera-and-pi-placement.md);
`docs/risks.md` RK-13.
Judgment call? Yes: leaving dug cards where they land and keeping two pockets for returns are software defaults
chosen here from T-0019's recommendation.

## Free to change without re-approval

- The names, layout and look of screens, and how many taps a job takes, as long as the eight jobs above remain.
- Web framework (the baseline names React; not verified as a choice yet). The service's HTTP library is chosen: Starlette on
  uvicorn, from Debian's packages, in place of the baseline's FastAPI (T-0341, `software/service/requirements.txt`).
- Table and column names in the catalog, indexes, and how search is implemented.
- Planner tuning: how many pockets are kept for returns or kept empty, which copy of a card is taken, the order of a deck pull.
- The exact wording of prompts and the thresholds behind them (those belong to `qa`).
- CSV column handling for Moxfield, once a real export file is seen.
- How the service sequences one card move and recovers from faults (specified in `software/service/STATE_MACHINE.md`).

## Would need re-approval

- Exposing the app to the public internet, or storing a Moxfield login on the Pi (ADR-0011).
- Needing an app-store app or a cloud account to use the machine.
- Tracking more or less than printing and count (R5), or no longer keeping the full history.
- Any change that makes a first deck pull no longer finish overnight, or a single card no longer come out in
  minutes, at the measured seconds per move.
- Identifying cards at any time other than intake (that is also ADR-0013's decision).
- Asking the user to put cards in or take them out anywhere but the trays.

## Supporting ADRs and findings

- [ICD-05 — Catalog schema](../../docs/interfaces/ICD-05-catalog-schema.md) (Draft)
- [Finding T-0018 — Draft the catalog schema](findings/T-0018.md)
- [Finding T-0019 — Simulate retrieval times](findings/T-0019.md), `software/planner_sim/`
- [ADR-0011 — Remote access and collection interop](../../docs/decisions/ADR-0011-remote-access-and-interop.md)
- [ADR-0012 — F1 reconciliation](../../docs/decisions/ADR-0012-f1-reconciliation.md) (suspect pockets)
- [ADR-0013 — Where the camera and the Pi sit](../../docs/decisions/ADR-0013-camera-and-pi-placement.md) (identify at intake)
- [ADR-0015 — Enclosed bins and front trays](../../docs/decisions/ADR-0015-enclosed-modular-bins.md)
- Finding T-0059 and `software/service/STATE_MACHINE.md` — the pick-and-place state machine (merged, pull request #42)

## What is proven, and how

| Claim | How it was shown |
| --- | --- |
| The catalog schema, its replay and its four example queries (search, find copies, list a pocket, Moxfield export) run as written | Executed in SQLite in T-0018 and again in T-0050; the machine twin's 42 tests build their catalog from the ICD's own text on every change (CI job `sim twin`) |
| A log line cannot be edited or deleted | Database triggers; tested in T-0018 |
| Move counts for single cards and decks | `software/planner_sim`, 17 tests including two closed-form checks; fixed seeds, reproducible (T-0019). Not run in CI |
| A Scryfall ID identifies one exact printing | [verified: https://scryfall.com/docs/api/cards, 2026-12-01] |
| Moxfield takes a CSV import | [verified: third-party copy of Moxfield's help text, see ADR-0011, 2026-12-01]. The exact header is **not** verified |

Not proven: anything about a real machine (seconds per move, how often a pick fails); performance of the catalog on
a Pi 4 at 4,000 cards; loading the real Scryfall data file; any screen.

## Judgment calls

| Call | Chose | Alternative | Cost to switch later |
| --- | --- | --- | --- |
| How the app is split up | Eight screens, as in decision 1 | Fewer, busier screens; or a wizard per job | Screen work only; nothing underneath changes |
| Sign-in on the home network | None | A password or PIN | Small: one login step added in front of the app |
| What happens to cards dug out of the way | Left where they land ("relocate") | Put back in their original pocket | A planner setting; single cards take about twice as long |
| Where returned decks go | Two pockets kept for returns | Mixed back in with everything else | A planner setting; a repeat deck pull goes from about 25 min to between 44 min and 1.6 h (T-0019) |
| Pocket depth | 100 cards | 50 cards, twice as many pockets | Large once pockets are printed: every pocket is redrawn and reprinted |
| Moxfield column layout (C-06, already on your page) | Accept every known variant | Wait for your sample file | None |

## Waiting on the physical world

- **B-002 (pick rig), which needs order O-001:** seconds per move and failures per move. Until then every time in
  decision 3 is [assumed] at 12 s per move, and shown at 20 s as well.
- **Your first real Moxfield import or export file:** settles the CSV header. Nothing is blocked on it.
- Nothing else in this lane needs hardware. The next virtual steps are the service API (ICD-04), the deck planner
  with copy choice (T-0062), and the first screens.
