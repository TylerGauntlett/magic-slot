# The service's pick-and-place state machine

Status: **Proposed** (T-0059, 2026-12-04; moved to the enclosed machine by T-0092, 2026-12-05; on ICD-03 as amended by T-0072 and T-0109 since T-0105, 2026-12-05; no answer from the firmware ends in `FAULT` since T-0149; so do a failed status or sensor read and a cancelled call since T-0156; counts the wall's columns and uses them since T-0170, section 11; counts again after a firmware restart since T-0233, sections 7 and 11; the cover loop specified in section 12 by T-0261 and in the model since T-0298; never releases a held card for a lost count since T-0281, section 4). Owner: `app`. Incremental tier: detail under the app lane's headline
decisions, reviewed by the synthesizer.

The firmware can move, grip and touch, but it cannot decide anything from what it has just measured (finding
T-0015, gap 2). Every decision in moving a card is therefore made by the service on the Pi, between short
firmware commands. This document is that decision logic: every state, what moves it to the next one, what is
written to the catalog and when, and what happens after a jam or a power cut.

It exists twice. `pickplace.py` beside this file is the same machine as about 700 lines of Python, driven against
the machine twin (`simulation/twin`). `test_pickplace.py` fails if the code takes a transition that is not a row of
the table in section 4, or if a row is never taken and is not marked as such. Run both from the repository root:

```
python3 -m pytest software/service
python3 software/service/soak_report.py      # the table in section 9
```

`pickplace.py` is a model for checking this document, not the service. It has no Moonraker client, no camera and
no web API. It runs on the enclosed machine of ADR-0015 and ADR-0016 (ICD-01 section 3): feed, retrieved and reject
piles on front trays 10, 11 and 12, scratch pockets 2 and 8, the photo station at position 7 with the camera bay
below it at position 1. `test_icd03.py` holds every firmware command it sends to ICD-03 section 1, and every error
name it or its tests use to ICD-03 section 3. What the firmware says back is read through `motion.py`, the motion
adapter: the `E_` name searched for inside Klipper's wrapper, Klipper's own messages by their wording, and the touch
height turned from ICD-03's Z (zero at the top, every working height negative) into millimetres above the pocket's
floor. `test_icd03.py` holds the adapter's names equal to section 3 (a) and its phrases to rows of 3 (b).

## 1. What the machine can sense

These are the only inputs. The right-hand column is where each comes from.

| Signal | Meaning | Source |
| --- | --- | --- |
| Touch height | Height at which the cup's contact switch closed, in mm above the pocket floor | `TOUCH`, then `gcode_macro _CC` variable `touch_z` (ICD-03 section 2, since T-0109; not `probe.last_probe_position`). That is Z_motion, 0 at the lift's home switch and negative below it; the service subtracts the pocket's floor Z from its floor table, seeded from the drawings (−42.3 mm on the top level, −142.3 on the bottom, a tray's 1.8 higher [derived from assumed: ICD-03 section 5, finding T-0065]) until calibration measures each floor (ICD-03 section 6 e, f) |
| Vacuum | Whether something is sealed to the cup. One card and two read the same (ADR-0002 D6) | Sensor on the Pi's I2C bus (ADR-0012) |
| Camera | ICD-06's reading of the card over the photo station: its printing (`exact`), its name with the printings it may be (`name_only`: a best guess and a candidate list), or "no match" (`none`) | ICD-06; the station is passed only on the way out of the feed tray and during a re-verify (ADR-0013) |
| Motion error | A command was refused, timed out, or the firmware shut down | Moonraker error text, `notify_klippy_shutdown` (finding T-0015). The adapter searches the text for an ICD-03 section 3 (a) name anywhere (Klipper wraps it), else for Klipper's own wording (3 b); a shutdown is told by the firmware state, never by text (3 c) |
| Homed | Whether the firmware still knows where the axes are | `toolhead.homed_axes` |
| Cover loop | A lid, a back cover or the end cap is off, or a column joint or wire is open; it cannot say which. Read before every cycle, at start-up and on every pass of recovery, and only believed from a firmware that is `ready`; its changes also arrive as events (`cover_opened`, `cover_closed`) | `gcode_button cover_loop` `state`, `PRESSED` = open (ICD-03 section 2; section 12, T-0298) |
| Tray seated | Each of the three front trays (feed, retrieved, reject) is pushed fully in, within 0.7 mm [assumed, ADR-0015] | A switch per tray, read by the Pi (ADR-0015 addendum 2; the twin's `tray_seated`). Read as a level before every cycle, above and after every touch of a destination tray, before every touch of a source tray (section 5), and as events (`tray_opened`, `tray_closed`). On a Pi `tray_pulls` also counts how often each came out (`pi_inputs.py`, T-0395): one pulled and put back between two reads is taken as opened and shut, and under a held card as open (`TRAY_HELD`), for which the next look finds it in |

A touch is sorted into one of five classes. `t` is one card, 0.305 mm [verified: https://mtg.wiki/page/Card, 2026-12-01, via `simulation/twin/params.py`].

| Class | Test | Meaning |
| --- | --- | --- |
| `mouth` | above halfway between a full pocket (100 cards, 30.5 mm) and that pocket's wall top: **34.15 mm** for a storage pocket, **33.25 mm** for a tray, whose pile sits 1.8 mm higher [derived from assumed values in `simulation/twin/params.py`; `pickplace.in_mouth_mm`] | Something is lodged in the pocket mouth |
| `floor` | below `t`/2 with an empty cup | The pocket is empty |
| `match` | within 0.15 mm of the expected height [assumed: `lanes/qa/thresholds.md` TH-H1, stated in ICD-05 section 3.6] | As expected |
| `mismatch` | anything else, **on two touches in a row** | The pocket holds more or fewer cards than expected; the difference is rounded to whole cards |
| `unknown` | no expectation exists (the feed pile after its tray was opened) | Nothing to compare with |

**The first touch of the retrieved or reject tray after it was put back** is its baseline (ICD-05 section 3.8, T-0339): up
to 0.55 mm off the expected height is `match`, for a card set down only once an empty-cup touch of the source has shown
that it lost just the one card. That touch belongs to the cycle, before its transaction, so it has no row in section 4
(`test_a_tray_put_back_higher_or_lower_is_not_doubted`,
`test_two_cards_at_once_on_a_tray_just_put_back_are_told_from_its_seat_at_the_source`). If the power goes or a cover comes
off during it, the card is already down and the journal holds the touch that set it down (`dst_h`): section 7.

**The feed tray's height never says "empty" by itself** (T-0346). Every load is a new seating, and a tray may seat up to
0.5 mm high or low [assumed: TH-Y3], more than a card. So within **0.65 mm** of its kept floor, either way (ICD-05
section 3.8), a grip decides: `floor` there counts as `match`, vacuum means a card, and no vacuum on the last attempt
means the tray is empty (section 4, `no_vacuum_input`). Lower than that is the bay's floor, with no tray in it
(`touch_floor_input`).

**Expected height** is the pocket's last touch, adjusted by one card for each move the service itself made there
since. It is never count × 0.305 mm, except for a pocket that has never been touched (T-0041, rule a). When the
cup carries a card, one card is added.

**Second touch.** A first disagreement is not believed: the service sends `TOUCH` again with the head still down
(the firmware backs off 3 mm itself, ICD-03 section 1; no `LIFT`), and only the second reading is classified. A height check is the difference of two noisy touches; requiring two disagreements in a row
cut false alarms in the soak from 17.7 to 4.0 suspect pockets per run at 0.05 mm noise (section 9). `TOUCH SAMPLES=3`
is a different check (touches agreeing with each other, not with the catalog) and as configured is refused 21 % of
the time at 0.030 mm noise (finding T-0104), so the service does not send it.

**`TOUCH EXPECT=` is not sent yet.** ICD-03 says the service should send it, never lower than the stored touch plus
a carried card. It waits for the twin to model it (T-0140) and for its fast approach to be guarded against a card
lodged in the mouth (T-0137). Until then every touch is the slow one, bounded 2.0 mm under the empty floor [assumed].

**Homing first.** The firmware releases its motors after 600 s with no command, never while the pump runs (ICD-03
section 4), and after any probe error it refuses everything with `E_NOT_HOMED` until `HOME` (T-0109). So before a
cycle's first move, and before any recovery touch, the service sends `HOME` if `toolhead.homed_axes` is not `xyz` or
if it has seen a probe error or an `E_NOT_HOMED` since its last `HOME`. It also sends one that nothing asked for: before a job's first card,
after every 100 cards, and after every answered jam (section 15).

## 2. What the service keeps across restarts

Beside the ICD-05 tables, in the same SQLite file and written with full synchronous commits:

| Table | Content | Why |
| --- | --- | --- |
| `service_pocket_height` | Last height per pocket | The height check compares touch with touch (T-0041 rule a); after a restart there would be nothing to compare with |
| `service_inflight` | At most one row: the card cycle in progress. Phase (`picking`, `carrying`, `jammed`, `loose`), kind, source, destination, catalog card if any, the printing once photographed and the file of its photo (T-0454), the source height before the pick, and, for a tray, its touch just before the release (`dst_h`, T-0347) | Recovery reads it to know what was in the air (ICD-05 section 3.3 left this open) |

The calibrations are kept too: the wall's (ICD-05 3.11) and the camera's (`service_station_cal` and its file, 3.12,
section 13).

Both tables above are defined in ICD-05 (section 2; rules in 3.8 and 3.9, added by T-0075). `SERVICE_DDL` in
`pickplace.py` is a copy that `test_icd05.py` holds equal to the ICD.

Whether a pocket is trusted is not kept here: it is ICD-05's `pocket_check_log`, read through `pocket_state`.

## 3. One card cycle

Every job is a sequence of **card cycles**: take the top card of one pocket and put it on another. There are four kinds.

| Kind | From → to | Passes the camera | Catalog row when it succeeds |
| --- | --- | --- | --- |
| `intake` | feed tray → pocket chosen after the photo | yes | `intake` (new card, or a returning one) |
| `transfer` | pocket → pocket (dig, deliver, restore) | no | `transfer` |
| `reverify` | suspect pocket → holding pocket | yes | `transfer` or `correction`, see section 6 |
| `resolve` | the top card of a pocket that just read one card high → a different pocket | yes | as `intake` or `reverify`, whichever started it; `transfer` of the card already logged, reason `resolve`, if there turns out to be only that one (rule 6) |

The firmware commands per cycle, using the names of finding T-0015 and the twin (ICD-03 will fix them):

```
GOTO_POCKET src · TOUCH · GRIP · LIFT · [GOTO_STATION · LIGHTS ON=1 · capture · LIGHTS ON=0] · GOTO_POCKET dst · TOUCH · RELEASE · LIFT · [GOTO_POCKET src · TOUCH · LIFT]
```

The last bracket is a `resolve` only (T-0403): the pocket the card came from is touched before the catalog is written.

All of them are ICD-03 section 1 commands. On the enclosed machine the camera reads a card only over the station
with the lights on; skip either and every card reads "no match" and goes to the reject tray
(`test_without_the_station_or_the_lights_every_card_goes_to_reject`).

**When the catalog is written.** Exactly one transaction per cycle, after `RELEASE` and `LIFT` at the
destination (for a `resolve`, after the touch that follows them). It contains the `move_log` row, the `ident_log` row for a photographed card, the destination's new
height, and the deletion of the `service_inflight` row. Either all of it is on disk or none of it is. Nothing is
written to `move_log` at the pick: until the place, the catalog still shows the card in its source pocket and the
journal says it is in the air.

## 4. States and transitions

`IDLE` holds nothing and is the only state a cycle starts from. `JAMMED` and `LOOSE` wait for a person and survive a restart. `TRAY_HELD` waits for a tray with a card on the cup. `FAULT` waits for a person to look at the machine itself (a cup switch that cannot be trusted, a failed `HOME`, recovery that kept failing, no answer from the firmware, a firmware shutdown or Stop now: T-0184); it is not kept across a restart, because the restart's own `HOME` and touches find the same fault again (T-0105, confirmed by T-0141: `test_a_restart_with_the_switch_still_broken_comes_up_in_fault`). If the person repaired the machine and then restarted the service instead of saying so, the restart finishes the cycle as any restart does (`test_a_restart_in_fault_with_the_switch_working_again_finishes_the_move`; why, in finding T-0141). No motion error reaches the caller from start-up, recovery or a person's answer: each ends in one of these states (T-0141). Nor does an exception that is not the firmware's answer (a timeout, a dropped Moonraker connection, anything else a command raises): `motion.Link` turns it into a `LinkError`, and it ends in `FAULT` (`link_lost`) on every path (T-0149). Since T-0156 the same holds for the two status reads the service makes of Moonraker (`homed`, `last_probe_z`: `link_lost`), for the Pi's own sensors (the vacuum sensor on I2C, the three tray switches, the camera: `sensor_failed`), and for a call that was cancelled (`asyncio.CancelledError`: `cancelled`, after which the cancellation goes on to the caller). Section 10 lists exactly what is wrapped.

| From | Signal | To | When | What the service does | Checked by |
| --- | --- | --- | --- | --- | --- |
| `BOOT` | `journal_empty` | `WALL` | Service start, no cycle recorded | Rebuild `placement` by replay (ICD-05 3.3); fill `pocket.column_no`; forget the three tray heights; `HOME`; then count the columns (section 11) | `test_start_up_counts_the_columns_and_carries_on_when_they_match` |
| `WALL` | `wall_counted` | `IDLE` | `MEASURE_WALL` gave a count the service can use | Bring the catalog into line (`wall.reconcile`, ICD-05 3.10): carry on, add or bring back columns as `uncalibrated`, or mark columns `absent`; seed a new column's floors from the drawing | `test_start_up_counts_the_columns_and_carries_on_when_they_match`, `test_adding_a_column_keeps_every_filed_card_at_its_id` |
| `WALL` | `wall_count` | `FAULT` | No trip (cap off, switch failed), a travel off a whole number of columns by more than 10 mm, a count outside 2 to 4, any refusal of `MEASURE_WALL` but `E_COVER_OPEN` and `E_NOT_HOMED` (a cover off now, or for a moment since the `HOME`: `motion_error`, T-0298), or a change of width on a catalog numbered by row | Nothing more is sent; `wall_error` holds the plain message; the app asks a person to look at the cap and the joints. `fault_cleared` re-homes and counts again | `test_a_wall_that_cannot_be_counted_ends_in_fault_until_it_can`, `test_a_change_of_width_on_a_catalog_numbered_by_row_is_a_fault` |
| `WALL` | `home_failed` | `FAULT` | The `HOME` before a count (the cover loop closed) or before parking for "Add a column" or "Empty a column" fails | As `BOOT`'s | `test_a_home_or_a_count_that_fails_when_the_cover_closes_ends_in_fault` |
| `WALL` | `link_lost` | `FAULT` | `HOME` or `MEASURE_WALL` got no answer | As `BOOT`'s | `test_a_home_or_a_count_that_fails_when_the_cover_closes_ends_in_fault` |
| `WALL` | `shutdown` | `FAULT` | `HOME` or `MEASURE_WALL` was answered by the firmware shutting down: the state reads `shutdown` or `error`, so it is not `home_failed` or `wall_count` (ICD-03 section 3 c; T-0184) | As `RECOVER`'s `shutdown` | `test_a_shutdown_under_home_or_the_count_is_shutdown_not_home_failed` |
| `WALL` | `cancelled` | `FAULT` | The task counting the wall was cancelled | As `BOOT`'s; not exercised (the path is `_no_answer`, the same as `link_lost`) | not exercised |
| `WALL` | `parked` | `IDLE` | "Add a column" (ADR-0027 section 3 step 1), or the end of "Empty a column" (T-0361): parked in the tower, motors holding | Forget the count: the person takes the cap off next | `test_adding_a_column_keeps_every_filed_card_at_its_id` |
| `WALL` | `columns_checked` | `IDLE` | Every pocket of the uncalibrated columns, and every pocket doubted for `wall_changed`, has been touched | Log `calibrated` for those columns; a pocket whose touch disagreed twice becomes `suspect` (`wall_changed`); one that agreed is `verified` (`height_ok`) | `test_adding_a_column_keeps_every_filed_card_at_its_id`, `test_a_new_column_that_is_not_bare_leaves_that_pocket_suspect`, `test_a_middle_column_taken_is_asked_for_and_the_catalog_follows` |
| `WALL` | `calibration_stopped` | `IDLE` | The calibration job stopped (ICD-03 section 6 step 5): a pocket still more than 0.8 mm from the rest of its bin after its third reading (T-0483), an offset past ±3.0 mm, no land within reach, or no radius for the cup. Nothing is in flight | `calibration_error` names the pocket and why (how the app is told is open in ICD-04); the columns stay `uncalibrated`, so nothing is filed there; the next count, or the app, starts the check again (`wall.to_recalibrate` rereads what to calibrate). A count starts it by itself at most `CHECK_TRIES` (2) times in a row, the first try and one more; after that it waits for a person (the app's `check_columns`, or a count after a column is added or put back), and a service restart gives it its tries back (T-0265) | `test_until_a_new_column_is_checked_nothing_is_filed_there`, `test_a_check_whose_calibration_keeps_stopping_is_tried_twice_then_waits_for_a_person`, `test_a_tray_is_read_four_times_at_most_and_the_last_reading_counts` |
| `WALL` | `calibrated` | `IDLE` | A calibration job asked for by the app (ICD-04 `calibrate`, `what` `full` or `bin`) finished | The record written (ICD-05 3.11): offsets sent with `SET_POCKET_OFFSET`, level heights with `SET_LEVEL_OFFSET`, wall tops, the cup's radius, and the floor kept for each pocket (ICD-05 3.11's rule) taken into the floor table. Each level's row is written as soon as its `SET_LEVEL_OFFSET` is accepted, so a job cut short leaves the record holding what the firmware holds (T-0265) | `test_the_service_calibrates_a_built_wall_through_its_motion_port`, `test_no_trigger_on_a_calibrations_first_touch_homes_measures_again_and_finishes`, `test_the_level_record_is_written_as_each_level_is_sent_so_a_later_partial_run_cannot_lower_it` |
| `WALL` | `calibration_cancelled` | `IDLE` | A person cancelled the job during a calibration or a column check (ICD-04 `/cancel`, `Machine.checkpoint`; T-0352): between two pockets, the head up, nothing in flight | No pocket offset was sent and no record written but a level height already accepted; the columns stay `uncalibrated`, and the next count starts their check again | `test_a_calibration_and_a_columns_check_are_cancelled_between_two_pockets` |
| `WALL` | `motion_error` | `RECOVER` | A command of the check or of parking failed; nothing is in flight | Section 7 (re-home); the column stays `uncalibrated`, doubted pockets stay doubted. A shutdown or Stop now in the job ends in `FAULT` (`shutdown`, `stopped`) with nothing restarted; `fault_cleared` restarts, homes, counts and checks the column again, whole | `test_a_refusal_while_checking_a_new_column_rehomes_and_leaves_it_uncalibrated`, `test_a_refusal_in_a_columns_calibration_rehomes_to_idle_and_leaves_it_uncalibrated`, `test_a_shutdown_or_stop_now_in_a_columns_calibration_ends_in_fault_and_fault_cleared_checks_it_again` |
| `WALL` | `tray_touched` | `IDLE` | The retrieved tray, looked at after it was out, reads more than 0.55 mm above its floor, or something stands in its mouth (T-0342) | Section 8, "The retrieved tray": as it was, or a person is asked. No cup test: there are cards | `test_a_retrieved_tray_put_back_untouched_changes_nothing`, `test_a_partly_emptied_retrieved_tray_asks_and_took_all_checks_out_only_once_it_is_empty` |
| `WALL` | `tray_empty` | `IDLE` | Within 0.55 mm of the floor, and three tries to pick (`PICK_ATTEMPTS`) brought no card up | Every delivered card gets its `checkout` row, all in one transaction (ICD-05 3.5) | `test_an_emptied_retrieved_tray_checks_every_delivered_card_out`, `test_a_power_cut_while_checking_out_leaves_all_the_cards_out_or_none` |
| `WALL` | `tray_open` | `TRAY_OPEN` | A try to pick in a look at a tray brought no card up, and the tray's switch reads out (T-0487) | Not empty: out, with whatever lies on it. `RELEASE`; clear journal; nothing leaves the catalog; the look stays owed until the tray is in | `test_a_tray_pulled_while_the_machine_looks_whether_it_is_empty_is_not_taken_for_emptied` |
| `WALL` | `card_on_tray` | `CARRY` | Within 0.55 mm of the floor, and a card came up: the tray is not empty | Set it down on the tray again. The journal has it as a `transfer` from the tray to itself with no `card_id`, so recovery does the same and writes no catalog row | `test_a_tray_that_sits_higher_or_lower_never_checks_out_a_card_that_is_there`, `test_a_look_cut_short_with_the_card_on_the_cup_puts_it_back` |
| `WALL` | `empty_pictured` | `IDLE` | "Calibrate the camera": the empty station has been photographed with the lights on (T-0295) | Five cycles follow, one card each from the feed tray (section 13) | `test_the_camera_is_calibrated_from_the_feed_tray_and_then_reads_cards` |
| `BOOT` | `home_failed` | `FAULT` | Service start, no cycle recorded, and `HOME` fails | Nothing more is sent; the app asks a person to look | `test_a_home_that_fails_at_start_up_ends_in_fault` |
| `BOOT` | `link_lost` | `FAULT` | Service start, no cycle recorded, and `HOME` gets no answer (a timeout, a dropped connection). At power-on the program first waits in `BOOT` for Moonraker's first answer, at most `serve.FIRMWARE_WAIT_S` (T-0354) | Nothing more is sent; the app says the machine is not answering | `test_no_answer_to_the_home_at_start_up_ends_in_fault` |
| `BOOT` | `shutdown` | `FAULT` | Service start, no cycle recorded, the firmware found not `ready` (it shut down while the service was off), and the restarts its state asks for (section 7) do not bring it to `ready` (T-0184, T-0349) | Nothing more is sent; the app says the controller stopped and asks a person to look (USB cable, power). A firmware that does read `ready` is simply homed: start-up restarts it first, or waits for it if it is still starting | `test_a_shutdown_found_at_start_up_is_restarted_before_home` |
| `BOOT` | `cancelled` | `FAULT` | Service start, no cycle recorded, and the task running start-up is cancelled during `HOME` | Nothing more is sent; the cancellation goes on to the caller, so no `Machine` is returned; the next start begins again from the journal | `test_a_cancelled_home_at_start_up_ends_in_fault_and_a_restart_comes_up` |
| `BOOT` | `journal_found` | `RECOVER` | Service start, a cycle is recorded | Go to section 7 | `test_power_loss_at_any_point_ends_consistent_after_the_prompts` |
| `IDLE` | `start` | `TO_SRC` | A job asks for a cycle; all trays seated; neither pocket suspect (or the cycle is a `reverify`/`resolve`, or forced by a person) | `HOME` first if the firmware is not homed (idle release), a probe error is pending, or it is the job's first card or the 51st since the last `HOME` (section 15); `GOTO_POCKET src`, `TOUCH` | `test_intake_ends_when_the_feed_pile_is_empty`, `test_a_job_after_an_idle_park_sends_home_first` |
| `IDLE` | `count_wall` | `WALL` | The cover loop closed (`cover_closed`), a job starts with the wall not counted since the loop opened, a restart, or a fault, or the app asks | `HOME` if not homed or after the loop closed; `MEASURE_WALL` | `test_start_up_counts_the_columns_and_carries_on_when_they_match`, `test_a_column_taken_off_keeps_its_cards_as_not_connected_and_takes_them_back` |
| `IDLE` | `look_at_tray` | `WALL` | A look at the retrieved or the reject tray is owed (`service_tray_look`: it was out, or the service was off, with catalogued cards on it), it is in again, the covers are on and the retriever is not parked for a change of the wall: as it closes, between two calls of the service, and before any move to or from it (T-0342); the reject tray's before any cycle (T-0382) | `HOME` if needed; `GOTO_POCKET`, `TOUCH`; within 0.55 mm of the floor `GRIP`, `LIFT` | `test_an_emptied_retrieved_tray_checks_every_delivered_card_out`, `test_a_look_waits_for_the_covers_and_comes_after_them` |
| `IDLE` | `add_column` | `WALL` | A person asks to add a column | `HOME` if needed; `PARK` | `test_adding_a_column_keeps_every_filed_card_at_its_id` |
| `IDLE` | `take_column_off` | `WALL` | "Empty a column" has nothing left to move: the column can come off once nothing reaches into it (T-0361) | `HOME` if needed; `PARK` | `test_a_column_emptied_by_the_service_comes_off_with_nothing_in_it` |
| `IDLE` | `check_columns` | `WALL` | After any count that finds a column `uncalibrated` (added, put back, or a check cut short): the start-up count, a job's first cycle, the cover loop closing, `fault_cleared`; after a person answers which column was taken; or the app asks (T-0226) | The calibration job (`calibration.py`) on the uncalibrated columns' pockets and the third pocket column before each (ADR-0027 Amendment 1), both read from the catalog each time (`wall.to_recalibrate`); `GOTO_POCKET`, `TOUCH`, `LIFT` on each pocket to check | `test_adding_a_column_keeps_every_filed_card_at_its_id`, `test_until_a_new_column_is_checked_nothing_is_filed_there`, `test_a_column_found_at_start_up_is_checked_by_itself`, `test_a_column_found_at_a_jobs_first_cycle_is_checked_before_the_cycle`, `test_a_refusal_while_checking_a_new_column_rehomes_and_leaves_it_uncalibrated` |
| `IDLE` | `calibrate` | `WALL` | The app asks for a calibration (ICD-04 `calibrate`): the whole wall, or one bin. The wall is counted first if it is not | `HOME` if needed; the calibration job (ICD-03 section 6): wall tops, `SET_LEVEL_OFFSET`, floors, walls, the fit, `PARK`, `SET_POCKET_OFFSET` | `test_the_service_calibrates_a_built_wall_through_its_motion_port` |
| `IDLE` | `calibrate_camera` | `WALL` | The app asks for `calibrate` `camera` (ICD-04), and no delivered card lies on the retrieved tray (else the job gets `tray_not_empty`) | `HOME` if needed; `GOTO_STATION` with nothing on the cup; `LIGHTS ON=1`; capture; `LIGHTS ON=0`. Again after the fifth card, on a camera with a lens to set (section 13, T-0547) | `test_the_camera_is_calibrated_from_the_feed_tray_and_then_reads_cards`, `test_a_camera_calibration_is_refused_over_someone_elses_cards` |
| `IDLE` | `refused_card_data` | `IDLE` | The cycle passes the camera (`intake`, `reverify`, `resolve`) and the service has no recognition index: none installed, or one that failed a check at start (section 14; T-0324). Asked before the calibration, which would not help | Refuse before anything moves; the job gets `no_card_data`; the app says there is no card data and why (ICD-04 `card_data`). A `transfer` is not refused, so retrievals work | `test_without_card_data_nothing_is_read_and_retrievals_still_work` |
| `IDLE` | `refused_camera` | `IDLE` | The cycle passes the camera (`intake`, `reverify`, `resolve`) and there is no usable station calibration: none taken, its file unreadable, a picture that did not fit it, or a setting changed since (ICD-05 3.12; T-0295) | Refuse before anything moves; the job gets `camera_uncalibrated`; the app asks for "Calibrate the camera" and says why (ICD-04 `camera`). A `transfer` is not refused | `test_the_camera_is_calibrated_from_the_feed_tray_and_then_reads_cards`, `test_a_changed_setting_or_a_damaged_file_asks_for_the_calibration_again` |
| `IDLE` | `refused_calibration` | `IDLE` | The track motor has stalled, so the wall's calibration is lost, and the service will not make it again by itself, or has just tried and could not (section 15; T-0390). Every kind of cycle, a forced one included | Refuse before anything moves; the job ends `wall_uncalibrated`; the app says what to look for and offers "Calibrate the wall" (ICD-04 `wall.calibration_lost`) | `test_the_service_calibrates_twice_by_itself_then_refuses_cards_until_a_person_asks` |
| `IDLE` | `refused_column` | `IDLE` | Source or destination is in an `absent` or `uncalibrated` column (ICD-05 3.10). No kind of cycle is exempt, a forced one included | Refuse; the job gets `column` | `test_until_a_new_column_is_checked_nothing_is_filed_there`, `test_a_column_taken_off_keeps_its_cards_as_not_connected_and_takes_them_back` |
| `IDLE` | `refused_suspect` | `IDLE` | Source or destination is suspect | Refuse; the job gets `suspect` | `test_rule4_a_suspect_pocket_is_not_picked_from_or_filed_onto` |
| `IDLE` | `tray_open` | `TRAY_OPEN` | A tray switch opens, or reads open before a cycle (a tray whose latch missed) | Forget that tray pocket's height; refuse cycles | `test_a_tray_open_stops_cycles_and_forgets_that_piles_height`, `test_a_tray_that_did_not_latch_is_read_from_its_switch_and_stops_cycles` |
| `TRAY_OPEN` | `trays_seated` | `IDLE` | All trays seated again | none | `test_a_tray_open_stops_cycles_and_forgets_that_piles_height` |
| `IDLE` | `sensor_failed` | `FAULT` | Reading a tray's seated switch before a cycle raised (`motion.SensorError`) | Nothing is sent; no tray can be trusted; the job gets `fault`; the app says which read failed | `test_a_tray_switch_read_that_raises_ends_in_fault` |
| `IDLE` | `link_lost` | `FAULT` | Reading the firmware's count (`_CC.wall_columns`, ICD-03 section 2) before a cycle got no answer (T-0235) | Nothing is sent; the job gets `fault`; the app says the machine is not answering. `fault_cleared` homes and comes back to `IDLE` | `test_no_answer_to_the_count_read_before_a_cycle_ends_in_link_lost` |
| `TRAY_OPEN` | `sensor_failed` | `FAULT` | The same, with a tray already read open | As above | `test_a_tray_switch_read_that_raises_with_a_tray_already_open_ends_in_fault` |
| `IDLE` | `cancelled` | `FAULT` | The job was cancelled while the tray switches were read | Nothing is sent; the cancellation goes on to the caller | `test_a_tray_switch_read_that_raises_ends_in_fault` |
| `TO_SRC` | `touch_ok` | `GRIP` | Touch is `match` or `unknown`; or `mismatch` on the feed tray (mark the pocket that received its last card, carry on); or any height during `reverify`/`resolve`/forced | Write journal `picking` with the measured height; `GRIP`; `LIFT` | `test_retrieve_digs_delivers_and_restores`, `test_rule3_feed_pile_low_marks_where_its_last_card_went` |
| `TO_SRC` | `touch_mismatch` | `IDLE` | `mismatch` (or an unexpected `floor`) on a catalogued pocket | `LIFT` without gripping; mark the source **and the pocket that received the last card taken from it** suspect (`height_mismatch`); job gets `suspect` | `test_rule3_source_low_marks_the_source_and_the_last_receiver` |
| `TO_SRC` | `touch_mouth` | `IDLE` | `mouth` | `LIFT`; mark the source suspect (`jam`); job gets `jam_at_source` | `test_jam_found_at_a_source_marks_it_and_moves_nothing` |
| `TO_SRC` | `touch_floor_input` | `IDLE` | The feed tray reads more than 0.65 mm under its kept floor: lower than any tray can sit, so no tray is there whatever its switch says (section 1) | `LIFT` without gripping; job gets `input_empty` | `test_a_feed_tray_whose_switch_lies_reads_below_its_floor_and_ends_intake`, `test_no_grip_is_tried_below_the_lowest_a_tray_can_sit` |
| `TO_SRC` | `tray_open` | `TRAY_OPEN` | The source is a tray and its switch reads out: read above it before every touch, and after a touch that is not what the pile should read (T-0487) | `LIFT`; clear journal; keep no height; nothing is logged or marked, since nothing left the tray; job gets `tray_open` and asks again once the tray is in | `test_a_source_tray_pulled_between_two_tries_to_pick_waits_and_nothing_is_doubted`, `test_a_source_tray_pulled_as_the_cup_comes_down_is_out_not_empty_or_wrong` |
| `TO_SRC` | `touch_floor_reverify` | `IDLE` | `floor` during `reverify` | `LIFT`; the pocket has been emptied (section 6) | `test_reverify_corrects_a_pocket_and_clears_it` |
| `TO_SRC` | `touch_floor_empty` | `IDLE` | `floor` where the catalog also has no card, or during `resolve`/forced | `LIFT`; job gets `empty` | `test_a_forced_move_that_finds_the_floor_stops_with_empty` |
| `TO_SRC` | `wall_count` | `FAULT` | The move to a source beyond the starter read `_CC.wall_columns` 0 (the firmware restarted since the cycle began, and nothing reported it), and the count that followed gave nothing the service can use (T-0242) | Nothing is in flight and nothing more is sent; as `WALL`'s `wall_count`. `fault_cleared` homes and counts | `test_a_silent_restart_before_the_grip_with_no_count_to_be_had_ends_in_fault_wall_count` |
| `TO_SRC` | `motion_error` | `RECOVER` | A command failed (the first `HOME` included) | Section 7 | `test_motion_error_before_anything_is_gripped_just_rehomes`, `test_a_failed_home_stops_until_a_person_clears_it` |
| `TO_SRC` | `calibration_lost` | `IDLE` | The cycle's own `HOME`, owed after the motors let go or by section 15's rule, or the look on the way to the source (T-0519) found a stall nobody had asked about (section 15; T-0390) | Nothing was touched: the cycle starts over, and calibrates first | `test_a_stall_the_idle_timeout_counted_is_found_before_the_next_pick` |
| `GRIP` | `vacuum_ok` | `CARRY` | Vacuum present after `LIFT` | Lower the source's stored height by one card; journal `carrying` | `test_retrieve_digs_delivers_and_restores` |
| `GRIP` | `no_vacuum_retry` | `TO_SRC` | No vacuum; fewer than 3 attempts [assumed] | `RELEASE`; `TOUCH` again | `test_missed_pick_is_retried_then_stops_and_marks_the_pocket` |
| `GRIP` | `tray_open` | `TRAY_OPEN` | No vacuum on the third attempt, and the source is a tray whose switch reads out | As `TO_SRC`'s `tray_open`: neither `no_vacuum_final` nor `no_vacuum_input` | `test_a_source_tray_pulled_between_two_tries_to_pick_waits_and_nothing_is_doubted` |
| `GRIP` | `no_vacuum_final` | `IDLE` | No vacuum on the third attempt, and not the row below | `RELEASE`; clear journal; mark the source suspect (`pick_failed`; not the feed tray); job gets `missed` | `test_missed_pick_is_retried_then_stops_and_marks_the_pocket` |
| `GRIP` | `no_vacuum_input` | `IDLE` | No vacuum on the third attempt on the feed tray, at 0.65 mm above its kept floor or lower: as low as an empty tray may read | `RELEASE`; clear journal; mark nothing; job gets `input_empty` with a `message` for the person: a card may still lie there that the cup cannot lift. **This is how intake ends** | `test_intake_ends_when_the_feed_pile_is_empty`, `test_intake_files_the_last_card_wherever_the_feed_tray_sits`, `test_a_last_card_that_cannot_be_gripped_is_not_called_an_empty_tray_without_a_word` |
| `GRIP` | `motion_error` | `RECOVER` | A command failed | Section 7 | `test_firmware_shutdown_while_gripping_finds_the_card_at_its_source` |
| `CARRY` | `at_station` | `STATION` | Kind passes the camera and no photo is recorded yet; `GOTO_STATION` done | Check vacuum; `LIGHTS ON=1`; settle; capture; ICD-06; `LIGHTS ON=0` | `test_intake_goes_to_the_station_and_lights_up_before_reading_the_card` |
| `CARRY` | `travel` | `TO_DST` | `transfer`, or the photo is already in the journal | `GOTO_POCKET dst`; check vacuum; `TOUCH` | `test_retrieve_digs_delivers_and_restores` |
| `CARRY` | `unread` | `TO_DST` | A card that must pass the camera is already held and there is no usable station calibration, or no card data: recovery after a fault or a restart (T-0295, T-0324) | No photo; the destination becomes the reject tray, where it is logged as an unidentified card. So answering the fault below does not run into it again | `test_a_picture_that_no_longer_fits_the_calibration_is_a_sensor_fault_and_the_card_goes_to_reject`, `test_a_card_on_the_cup_when_the_service_starts_without_card_data_goes_to_reject_unread` |
| `CARRY` | `motion_error` | `RECOVER` | `GOTO_STATION` failed | Section 7 | `test_station_move_refused_with_the_card_held_resumes_through_recovery` |
| `STATION` | `identified` | `TO_DST` | ICD-06 returns `exact`, or `name_only` (the name is certain; the printing is a best guess among candidates, T-0085) | The planner chooses the destination; journal the printing, the candidates of a `name_only` reading, why it is or is not trusted (`read_reason`, T-0383), and the destination; `GOTO_POCKET dst`; check vacuum; `TOUCH` | `test_intake_ends_when_the_feed_pile_is_empty` |
| `STATION` | `unidentified` | `TO_DST` | ICD-06 returns `none`: no match, low confidence, or no card in the picture (a camera read that *raises* is `motion_error` below) | Destination becomes the reject tray; journal it | `test_a_card_the_camera_cannot_identify_goes_to_the_reject_tray` |
| `STATION` | `pictured` | `TO_DST` | A card of "Calibrate the camera" has been photographed (T-0295) | The picture is kept for the calibration; `GOTO_POCKET` the retrieved tray | `test_the_camera_is_calibrated_from_the_feed_tray_and_then_reads_cards` |
| `STATION` | `motion_error` | `RECOVER` | `LIGHTS`, the vacuum read or the camera raised (T-0156; the camera's own failure is a `SensorError`) | Section 7; the lights are switched off first if they can be | `test_the_camera_raising_at_the_station_with_the_card_held_ends_in_fault` |
| `STATION` | `vacuum_lost` | `LOOSE` | No vacuum at the station | Section 5, loose card | `test_a_card_dropped_on_the_way_to_the_photo_is_noticed_at_the_station` |
| `STATION` | `nothing_picked` | `IDLE` | A pick from the feed tray at 0.65 mm above its kept floor or lower, no printing read, and no vacuum at the station: the feed tray is touched again and reads as high as before the pick, so nothing left it (vacuum with no card: the cup sealed on the bare floor, or its line is blocked; T-0346) | `RELEASE`; `GOTO_POCKET` the feed tray, `TOUCH`, `LIFT`; clear journal; **nothing is logged or marked**; job gets `input_empty` with the same `message`. The feed tray out: section 5, "A source tray that is out". One card lower instead: there was a card, and the row above applies | `test_vacuum_with_no_card_on_the_bare_tray_floor_ends_intake_and_logs_nothing`, `test_a_last_card_dropped_on_the_way_is_still_a_loose_card` |
| `TO_DST` | `placed` | `IDLE` | Vacuum still present above the destination; touch is `match` | `RELEASE`; `LIFT`; a `resolve` touches its source again (rule 6); write the cycle's transaction (section 3) | `test_retrieve_digs_delivers_and_restores` |
| `TO_DST` | `placed_mismatch` | `IDLE` | Touch is `mismatch` | `RELEASE`; `LIFT`; mark the destination suspect (`height_mismatch`); if it read high, mark the source too (not the feed tray, and not a source just touched and found right: a tray's first touch, section 1) and lower the source's stored height by the extra cards; a `resolve` touches its source again (rule 6); write the transaction. Then the job applies section 5 | `test_rule2_double_on_a_transfer_is_caught_at_the_place_confirmed_at_the_source_and_repaired` |
| `TO_DST` | `vacuum_lost` | `LOOSE` | No vacuum above the destination, before lowering | Section 5, loose card | `test_a_card_dropped_in_transit_is_noticed_before_the_place` |
| `TO_DST` | `nothing_picked` | `IDLE` | A pick from the feed tray at 0.65 mm above its kept floor or lower, no printing read, and no vacuum above the destination, or the cup has just been released there: the feed tray is touched again and reads as high as before the pick, so nothing left it (vacuum with no card: the cup sealed on the bare floor, or its line is blocked; T-0346) | `RELEASE`; `GOTO_POCKET` the feed tray, `TOUCH`, `LIFT`; clear journal; **nothing is logged or marked**; job gets `input_empty` with the same `message`. The feed tray out: section 5, "A source tray that is out". One card lower instead: there was a card, and the cycle goes on (`placed`, `placed_mismatch`, or `vacuum_lost`) | `test_vacuum_with_no_card_on_the_bare_tray_floor_ends_intake_and_logs_nothing`, `test_a_last_card_the_camera_cannot_read_still_goes_to_the_reject_tray` |
| `TO_DST` | `touch_mouth_card_lost` | `JAMMED` | `mouth`, and the vacuum is gone: the pocket mouth stripped the card off | `RELEASE`; `LIFT`; mark the destination suspect (`jam`); journal `jammed`. **Nothing is logged**; job gets `jam` | `test_jam_waits_for_a_person_then_logs_the_move` |
| `TO_DST` | `touch_mouth_card_held` | `TO_DST` | `mouth`, card still on the cup, first time | `LIFT`; approach again (a fresh `GOTO_POCKET` re-centres the head) | `test_a_blocked_mouth_is_tried_again_and_the_card_placed` |
| `TO_DST` | `divert_to_reject` | `TO_DST` | `mouth`, card still held, second time | Mark the destination suspect (`obstructed`); the destination becomes the reject tray | `test_a_mouth_blocked_twice_diverts_the_card_to_the_reject_tray` |
| `TO_DST` | `reject_blocked` | `JAMMED` | The reject tray is blocked as well | Mark it suspect (`obstructed`); lower, `RELEASE`, `LIFT`; journal `jammed` | `test_reject_tray_blocked_as_well_waits_for_a_person` |
| `TO_DST` | `count_lost` | `RECOVER` | About to send `GOTO_POCKET` to a destination beyond the starter with a card on the cup, `_CC.wall_columns` reads 0, **and the vacuum reads the card gone**: the firmware restarted since the last read, so the pump stopped and the card fell (T-0242, T-0281). Also with the card still held, when the service was told that the loop opened (`cover_opened`): recovery then goes to `COVER` first (section 12, T-0298) | Nothing is sent (`CountLost`); section 7 from the journal: `RELEASE`, `HOME`, count, then the touches | `test_a_silent_restart_while_carrying_sends_no_move_the_firmware_would_refuse` |
| `TO_DST` | `count_lost_held` | `TO_DST` | The same read of 0, **with the vacuum reading the card still held**: the cover loop opened and closed under the cycle (ICD-03 section 4: the head holds, the pump stays on, not homed, the count forgotten), and either nobody told the service or the `cover_open` item has been answered (section 12). `MEASURE_WALL` refuses a held card and the firmware refuses the pocket until it counts (T-0281) | Never `RELEASE`. `HOME` (the card stays on the cup); the destination becomes a scratch pocket (in the starter), the one on the source's level unless it is full, suspect or unusable (`_scratch_free`, T-0447), journal updated; the card is placed and logged there as any move; then a transfer from there to the first destination, which counts first as every cycle does, then does the touches owed (section 12). With no such scratch pocket, the reject tray, and the job ends there | `test_a_cover_opened_and_closed_with_a_card_held_sets_it_down_counts_and_carries_it_on`, `test_a_card_held_with_no_scratch_pocket_to_wait_on_goes_to_the_reject_tray` |
| `TO_DST` | `calibration_lost_held` | `TO_DST` | Recovery's `HOME` found that the track motor had stalled, with the card still on the cup (section 15; T-0390). `CAL_TOUCH` refuses a held card | The destination becomes a scratch pocket other than the source, chosen the same way (`_scratch_free`), journal updated; the card is placed and logged there as any move; then a transfer from there to the first destination, which calibrates the wall first. A card on its way to a scratch pocket goes there; with no such pocket free the card goes where it was going | `test_a_card_on_the_cup_waits_in_a_scratch_pocket_while_the_wall_is_calibrated`, `test_a_card_on_the_cup_goes_where_it_was_going_when_no_scratch_pocket_is_free_of_doubt` |
| `TO_DST` | `motion_error` | `RECOVER` | A command failed | Section 7 | `test_motion_error_with_the_card_held_resumes_and_with_a_shutdown_recovers`, `test_a_probe_error_with_the_card_held_homes_then_finishes_the_move` |
| `TO_DST` | `tray_open_held` | `TRAY_HELD` | The destination is a tray and its switch reads open: read above it, before the card is lowered, and again after the touch, before `RELEASE` (T-0377) | Nothing is lowered; after a touch, `LIFT` first, and the journal forgets that touch. The head stays above the tray with the pump on, the journal at `carrying`; forget the tray's height; the job gets `tray_held` and waits; item `tray_open` (ICD-04 2b). No time limit (judgment call in finding T-0059) | `test_a_tray_pulled_under_a_held_card_holds_it_until_the_tray_is_in` |
| `TRAY_HELD` | `tray_seated` | `TO_DST` | That tray's switch reads closed. Another tray does not matter: it stops the next cycle | The cycle goes on from above the tray: the switch and the vacuum are read again, then `TOUCH`. Afterwards the wall is counted if it was not (after a restart), and the look at the retrieved tray is made if one is owed (section 8) | `test_a_tray_pulled_under_a_held_card_holds_it_until_the_tray_is_in`, `test_another_tray_pulled_meanwhile_does_not_hold_the_card_and_stops_the_next_cycle` |
| `TRAY_HELD` | `sensor_failed` | `FAULT` | A tray switch cannot be read while the service waits for it: no cycle would meet it | As `RECOVER`'s: the card stays held. `fault_cleared` comes back here if the tray is still out | `test_a_tray_switch_that_cannot_be_read_while_a_card_is_held_ends_in_fault_with_the_card_held` |
| `TRAY_HELD` | `stopped` | `FAULT` | Stop now | As `IDLE`'s `stopped`. The card drops; `fault_cleared` looks for it (section 7), without touching a tray that is still out | `test_stop_now_with_a_card_held_over_a_tray` |
| `IDLE` | `one_high_after_transfer` | `CONFIRM` | A `transfer` between two trusted pockets was placed one card high | `GOTO_POCKET src`, `TOUCH` (twice more if it lies between the two answers, section 5), `LIFT` | `test_rule2_double_on_a_transfer_is_caught_at_the_place_confirmed_at_the_source_and_repaired` |
| `CONFIRM` | `source_confirms_double` | `IDLE` | The source reads two cards lower than before the pick | Write a `correction` moving the next card of the source to just under the moved card; append `verified` (`double_confirmed`) for both pockets | `test_rule2_double_on_a_transfer_is_caught_at_the_place_confirmed_at_the_source_and_repaired` |
| `CONFIRM` | `source_denies_double` | `IDLE` | The source reads exactly one card lower | Append `verified` (`height_ok`) for the source; the destination stays suspect | `test_rule2_one_high_but_the_source_disagrees_leaves_the_destination_suspect` |
| `CONFIRM` | `source_unclear` | `IDLE` | Anything else; or the source is a tray that is out, which is not touched (T-0487) | Both stay suspect | `test_rule2_one_high_but_the_source_disagrees_leaves_the_destination_suspect`, `test_two_cards_off_a_tray_that_is_then_out_stay_in_doubt_at_both_ends` |
| `CONFIRM` | `wall_count` | `FAULT` | The confirming touch is beyond the starter, the firmware read no count (a silent restart since the place) and the count then failed (T-0242) | Nothing is in flight; both stay suspect; as `WALL`'s `wall_count`. Not exercised: the path is `_to_pocket` → `WallUncounted`, as `TO_SRC`'s row | not exercised |
| `CONFIRM` | `motion_error` | `RECOVER` | A command failed | Section 7; both stay suspect | `test_motion_error_during_the_confirming_touch_leaves_both_pockets_suspect` |
| `JAMMED` | `person_cleared` | `IDLE` | The person says what they did, `HOME` (section 15), a touch of the pocket agrees, and the pocket was suspect only for this incident (`jam`, or `obstructed` on a blocked reject tray) | Section 5, jam | `test_jam_waits_for_a_person_then_logs_the_move`, `test_jam_cleared_by_taking_the_card_out`, `test_reject_tray_blocked_as_well_waits_for_a_person` |
| `JAMMED` | `person_cleared_unverified` | `IDLE` | The touch does not agree | The catalog is written as the person said; the pocket stays suspect and the source is marked too | `test_jam_cleared_wrongly_leaves_the_pocket_suspect`, `test_double_pick_that_then_jams_marks_the_source_as_well` |
| `JAMMED` | `feel_tray` | `WALL` | The jam is on the retrieved or the reject tray and nothing has touched that tray since it was put back, or since a restart (T-0364) | The catalog is written as the person said. The source has been touched first: how many cards left it. Then as `look_at_tray` goes on: `tray_touched`, `tray_empty` or `card_on_tray` | `test_a_jam_cleared_as_said_on_a_tray_put_back_off_leaves_no_doubt` |
| `IDLE` | `person_cleared` | `IDLE` | After `feel_tray`: the tray is within 0.65 mm of what the person's answer implies, the try to pick found a card or none as they said, and the source lost its one card | As `JAMMED`'s `person_cleared` | `test_a_jam_cleared_as_said_on_a_tray_put_back_off_leaves_no_doubt`, `test_a_tray_taken_out_to_reach_the_stuck_card_is_a_new_seat` |
| `IDLE` | `person_cleared_unverified` | `IDLE` | After `feel_tray`: anything else | Only what is wrong is doubted: the tray if it is not as they said or holds a card too many, the source if more than its one card left it | `test_two_cards_in_the_mouth_of_a_tray_put_back_off_are_found`, `test_a_wrong_answer_on_a_tray_put_back_off_is_found_by_a_try_to_pick` |
| `JAMMED` | `motion_error` | `RECOVER` | The confirming touch failed | Section 7; the pocket stays suspect | `test_motion_error_during_the_touch_after_a_jam_leaves_the_pocket_suspect` |
| `JAMMED` | `wall_count` | `FAULT` | The jam waited through a firmware restart, so the wall's count was forgotten, and the count before the confirming touch fails as in `WALL` (T-0233) | The catalog is written as the person said and the journal is cleared; the pocket stays suspect; `wall_error` holds the plain message. `fault_cleared` re-homes and counts again | `test_a_jam_waiting_through_a_power_cut_counts_the_wall_before_its_touch` |
| `LOOSE` | `person_confirmed` | `IDLE` | The person has looked for the card | Clear the journal; `HOME` | `test_a_card_dropped_in_transit_is_noticed_before_the_place` |
| `LOOSE` | `home_failed` | `FAULT` | The person has looked for the card, and the `HOME` after it fails | The journal stays cleared (the answer is kept); nothing more is sent | `test_a_home_that_fails_after_a_loose_card_is_confirmed_ends_in_fault` |
| `LOOSE` | `link_lost` | `FAULT` | The person has looked for the card, and the `HOME` after it gets no answer | The journal stays cleared (the answer is kept); nothing more is sent | `test_no_answer_to_the_home_after_a_loose_card_is_confirmed_ends_in_fault` |
| `LOOSE` | `cancelled` | `FAULT` | The same, and the call is cancelled instead | As above; the cancellation goes on to the caller | `test_a_cancelled_home_after_a_loose_card_is_confirmed_ends_in_fault` |
| `RECOVER` | `nothing_in_flight` | `IDLE` | No journal row | `HOME` | `test_motion_error_before_anything_is_gripped_just_rehomes` |
| `RECOVER` | `still_waiting` | `JAMMED` | Journal phase is `jammed` | `HOME`; show the prompt again | `test_jam_waits_for_a_person_then_logs_the_move` |
| `RECOVER` | `still_waiting` | `LOOSE` | Journal phase is `loose` | `HOME`; show the prompt again | `test_a_card_dropped_in_transit_is_noticed_before_the_place` |
| `RECOVER` | `card_still_held` | `CARRY` | Vacuum present, and the firmware still homed or only refusing until `HOME` (a probe error, `E_NOT_HOMED`, a fault a person has cleared) | `HOME` if one is owed (the card stays on the cup); `LIFT`; continue the cycle from `CARRY` | `test_service_restart_with_the_card_still_on_the_cup_finishes_the_move`, `test_a_probe_error_with_the_card_held_homes_then_finishes_the_move` |
| `RECOVER` | `switch_failed` | `FAULT` | Klipper's `No trigger on … after full movement` in reply to `TOUCH` (no `EXPECT` was sent, so ICD-03 section 3 b says the switch has failed), or `Probe triggered prior to movement`; also when it happens again while recovery finishes the cycle, at a restart or after a person cleared the fault | `HOME`; a card on the cup stays there with the pump on; the journal is kept; the job gets `fault`; the app asks a person to check the cup switch | `test_a_touch_that_never_trips_stops_the_machine_until_a_person_fixes_the_switch`, `test_a_switch_that_fails_with_a_card_held_keeps_the_card_until_it_is_fixed`, `test_a_fault_cleared_with_the_switch_still_broken_ends_in_fault_again_with_the_card_held`, `test_a_restart_with_the_switch_still_broken_comes_up_in_fault` |
| `RECOVER` | `home_failed` | `FAULT` | `HOME` failed (ICD-03 section 3 b): Klipper has switched the motors off | Nothing more is sent; the job gets `fault`; the app asks a person to look | `test_a_failed_home_stops_until_a_person_clears_it` |
| `RECOVER` | `motion_error` | `RECOVER` | A command of recovery itself failed (a probe while looking for the card), and the firmware answered | Section 7 again from the journal, with this error; at most 3 errors in a row [assumed], counting the one that started recovery | `test_a_refusal_while_recovery_searches_for_the_card_searches_again` |
| `RECOVER` | `recovery_failed` | `FAULT` | 3 motion errors in a row [assumed], counting the one that started recovery, none of them a failed switch, a failed `HOME` or no answer | Nothing more is sent; a card on the cup stays there, pump on; the journal is kept | `test_recovery_that_keeps_failing_stops_in_fault_with_the_card_held`, `test_three_errors_in_a_row_count_the_one_that_started_recovery` |
| `RECOVER` | `link_lost` | `FAULT` | A command got no answer (`motion.LinkError`: the service's timeout per command, a dropped Moonraker connection, any exception that is not the firmware's reply), in the cycle that started recovery or in recovery itself; at a restart; after a person cleared a fault too soon | Nothing more is sent; whether the command ran is unknown; a card on the cup stays there, pump on; the journal is kept; the app says the machine is not answering. `fault_cleared` once it answers again runs section 7 from the journal | `test_a_dropped_connection_while_carrying_ends_in_fault_with_the_card_held`, `test_a_restart_with_no_answer_comes_up_in_fault_with_the_journal_kept`, `test_no_answer_to_the_home_after_an_idle_park_ends_in_fault`, `test_any_other_exception_from_a_command_is_no_answer_too`, `test_no_answer_to_the_homed_read_during_intake_ends_in_fault`, `test_no_answer_to_the_touch_height_read_with_a_card_held_ends_in_fault`, `test_no_answer_to_the_touch_after_a_jam_is_cleared_ends_in_fault`, `test_no_answer_to_the_confirming_touch_ends_in_fault_with_both_pockets_suspect` |
| `RECOVER` | `shutdown` | `FAULT` | The firmware state is not `ready` (ICD-03 section 3 c: `Lost communication with MCU`, a driver fault, an emergency stop the service did not send), read at the top of every recovery pass (T-0184). Recovery entered from a cycle stops here at once; recovery a person started (`fault_cleared`) or a service start restarts it first if it reads not `ready` at the first read, and stops here if it never reads `ready`, or if it shuts down later in the same recovery: that firmware is never restarted (T-0184's first judgment call, kept since T-0235) | Nothing more is sent; the card has dropped (the board's outputs went off), or, if only the board's USB cable came out, drops at the restart (ICD-03 section 3 c); the journal is kept, and Klipper's words are in `fault_message` (T-0349). `fault_cleared`: the restarts the state asks for (section 7), until `ready`, forget the wall's count (a restart is a start-up, ICD-03 section 1), `HOME`, then the touches of section 7 | `test_a_shutdown_at_any_command_of_filing_or_retrieving_ends_in_fault_and_then_recovers`, `test_firmware_shutdown_while_gripping_finds_the_card_at_its_source`, `test_motion_error_with_the_card_held_resumes_and_with_a_shutdown_recovers`, `test_a_restart_that_never_reads_ready_ends_in_fault_shutdown`, `test_a_board_that_comes_back_needs_one_answer_from_the_person`, `test_in_the_state_error_the_service_sends_restart_and_never_silences_moonraker`, `test_a_shutdown_during_a_recovery_ends_in_fault_shutdown_with_no_restart` |
| `RECOVER` | `stopped` | `FAULT` | A person pressed Stop now (`stop`, ICD-04 `POST /stop`) during a cycle or during any recovery (one a person began with `fault_cleared`, or the service's own at start): the service sent Moonraker's emergency stop, and the next command was refused; or recovery's last command had already been sent, and recovery ends here instead of where it would have (T-0235) | As `shutdown`, with the cause `stopped`. No `firmware_restart` and no `HOME` until a person answers, whatever recovery was doing; `fault_cleared` clears `stopping`, so a later shutdown is `shutdown` again | `test_stop_now_ends_in_fault_stopped_and_a_person_carries_on`, `test_stop_now_during_a_recovery_a_person_began_ends_in_fault_stopped_with_no_restart`, `test_stop_now_during_a_recovery_at_service_start_ends_in_fault_stopped_with_no_restart`, `test_stop_now_during_recoverys_last_command_still_ends_in_fault_stopped` |
| `FAULT` | `stopped` | `FAULT` | Stop now while another fault waits (T-0352: a row of its own; pressed again in `stopped` it changes nothing) | As `IDLE`'s: the cause is `stopped` from here on | `test_stop_now_before_start_up_has_moved_anything_is_not_undone_by_start_up` |
| `JAMMED` | `stopped` | `FAULT` | Stop now while a jam waits for a person, or after the person's answer was sent and before it ran (T-0359) | As `IDLE`'s: the jam was not answered, its journal row is kept, and `fault_cleared` comes back to `JAMMED` | `test_stop_now_voids_an_answer_given_before_it` |
| `IDLE` | `stopped` | `FAULT` | Stop now while nothing runs (also from `LOOSE`: the prompt's journal row is kept) | Emergency stop sent; `fault_cleared` restarts, homes and comes back to `IDLE` or to the prompt that was waiting | `test_stop_now_ends_in_fault_stopped_and_a_person_carries_on` |
| `TRAY_OPEN` | `stopped` | `FAULT` | The same with a tray out | The same; if the tray is still out once the fault is cleared, `TRAY_OPEN` again at the next read of the switches (T-0377) | `test_stop_now_with_a_tray_out_comes_back_to_the_open_tray` |
| `RECOVER` | `sensor_failed` | `FAULT` | A read of the Pi's own sensors raised (`motion.SensorError`: the vacuum sensor, the camera), in the cycle that started recovery or in recovery itself | As `link_lost`; the app names the sensor (`LinkError.command`). The firmware may be fine, but without the vacuum the service cannot tell whether a card is on the cup, and without the camera it cannot file one. A picture whose size is not the station calibration's (`recog.CaptureError`, "retake the calibration") is this fault too, and ends that calibration (`stale`, ICD-05 3.12) | `test_the_camera_raising_at_the_station_with_the_card_held_ends_in_fault`, `test_a_picture_that_no_longer_fits_the_calibration_is_a_sensor_fault_and_the_card_goes_to_reject`, `test_the_camera_failing_in_a_calibration_ends_in_fault`, `test_the_vacuum_read_raising_over_the_destination_ends_in_fault` |
| `RECOVER` | `cancelled` | `FAULT` | The call was cancelled (`asyncio.CancelledError`, a `BaseException`, which `except Exception` would pass), in a cycle or in recovery | As `link_lost`: whether the command ran is unknown; the journal is kept; then the cancellation goes on to the caller, so the cancelled task ends cancelled. `fault_cleared` resumes from the journal; the app may call it without a person, since nothing physical went wrong | `test_a_cancelled_command_ends_in_fault_and_the_cancellation_reaches_the_caller`, `test_a_cancelled_job_in_an_asyncio_task_ends_cancelled` |
| `RECOVER` | `wall_count` | `FAULT` | After a firmware restart (`_CC.wall_columns` reads 0 before recovery's touches, however the restart came: a shutdown, a power loss, a restart reported as a dropped link; T-0235), the count recovery sends before its touches fails as in `WALL`; or a pocket in the journal is in a column the count found `absent` or `uncalibrated` (T-0233) | Nothing more is sent; the journal is kept; `wall_error` holds the plain message. `fault_cleared` re-homes, counts again and runs section 7 from the journal | `test_a_wall_that_cannot_be_counted_after_a_restart_ends_in_fault_with_the_journal_kept`, `test_a_journal_pocket_whose_column_came_off_in_the_dark_ends_in_fault` |
| `FAULT` | `person_repaired` | `RECOVER` | The person says the machine is fixed | Section 7 again, `HOME` first | `test_a_touch_that_never_trips_stops_the_machine_until_a_person_fixes_the_switch`, `test_a_failed_home_stops_until_a_person_clears_it` |
| `RECOVER` | `card_in_source_mouth` | `JAMMED` | After `HOME`, the source reads `mouth` | Mark the source suspect (`jam`); journal `jammed` | `test_power_loss_at_any_point_ends_consistent_after_the_prompts` |
| `RECOVER` | `card_at_source` | `IDLE` | The source reads its height from before the pick | Clear the journal; nothing happened | `test_power_loss_at_any_point_ends_consistent_after_the_prompts` |
| `RECOVER` | `card_in_destination_mouth` | `JAMMED` | The destination reads `mouth` | Mark the destination suspect (`jam`); journal `jammed` with the move pending | `test_power_loss_at_any_point_ends_consistent_after_the_prompts` |
| `RECOVER` | `card_at_destination` | `IDLE` | The destination reads one card higher than before, and the card's identity is known; a tray reads as it did when the card was put on it (section 7) | Write the cycle's transaction: the move happened | `test_power_loss_at_any_point_ends_consistent_after_the_prompts`, `test_power_loss_after_the_photo_with_the_card_set_down_keeps_the_identification` |
| `RECOVER` | `card_not_found` | `LOOSE` | The card is at neither end | Section 5, loose card | `test_power_loss_at_any_point_ends_consistent_after_the_prompts` |

Specified here but not in the model, because the model runs one command at a time and the twin has no such signal:

| Situation | Behaviour |
| --- | --- |
| Stop button | `POST /printer/emergency_stop` (finding T-0015), then exactly the `motion_error` path |
| A tray opens while the card is on its way down onto it | `TOUCH` cannot be cut short. The switch is read again after it (`tray_open_held`, above) |
| A tray opens during a cycle that does not set a card down on it (the feed tray always) | Finish the cycle, then `TRAY_OPEN`. If it is the source, it is not touched again (section 5, "A source tray that is out"; T-0487) |
| A firmware command does not return | The service's own timeout per command (`motion.timeout_s`: [assumed 30 s; T-0015 could not find Moonraker's]; `HOME` 60 s, because from a far pocket it takes longer than 30 (T-0353); a travel 60 s, because its look at the track may take 38.6 [derived from assumed] (T-0519); `MEASURE_WALL` 150 s [derived from assumed: its longest run, about 112 s, with a quarter to spare], T-0281; a status read or an endpoint 10 s [assumed], T-0349) raises `TimeoutError`; `motion.Link` turns it into `LinkError`, then the `motion_error` path ends in `FAULT` (`link_lost`). The model checks the path, not the timer (`test_a_dropped_connection_while_carrying_ends_in_fault_with_the_card_held`) |
| A status read does not return (`toolhead.homed_axes`, `_CC.touch_z`) | The same timeout and the same path: `LinkError`, `FAULT` (`link_lost`) (T-0156; `test_no_answer_to_the_homed_read_during_intake_ends_in_fault`) |
| A Pi sensor read raises (vacuum on I2C, a tray switch, the camera) | `SensorError`, `FAULT` (`sensor_failed`) (T-0156). How long the service waits on each before it raises is the real driver's (`pi_inputs.py`, `pi_camera.py`); the model raises at once. The vacuum sensor is also read before every `GRIP`, to measure the air with the pump off: if that fails, nothing is gripped (T-0395) |

## 5. Rules for doubt

A pocket is **suspect** when the service has evidence that its real stack may differ from the catalog (ICD-05
section 3.6). These are all the ways a pocket becomes suspect and stops being suspect. Each is checked by a test in
`test_pickplace.py`, or by the named test of the reference controller in `simulation/twin/test_controller.py`.

| # | Rule | From | Test |
| --- | --- | --- | --- |
| 1 | Heights are compared touch with touch and kept across restarts | T-0041 (a) | `test_rule1_heights_are_compared_touch_to_touch`; reference: `test_noisy_touch_raises_false_alarms_on_a_faultless_machine` |
| 2 | The destination is checked when the card is set down. One card high on a `transfer` between trusted pockets is **confirmed at the source and repaired** (state `CONFIRM`); if the source does not agree, the doubt stays | T-0041 (b), extended | `test_rule2_double_on_a_transfer_is_caught_at_the_place_confirmed_at_the_source_and_repaired`, `test_rule2_one_high_but_the_source_disagrees_leaves_the_destination_suspect`; reference: `test_place_height_finds_a_double_pick_before_the_next_move` |
| 3 | A source that reads wrong is marked together with the pocket that received the last card taken from it, and is not picked from. For the feed tray, which has no catalog, only the receiver is marked | ICD-05 3.6 | `test_rule3_source_low_marks_the_source_and_the_last_receiver`, `test_rule3_feed_pile_low_marks_where_its_last_card_went`; reference: `test_source_height_finds_a_double_pick_one_visit_late` |
| 4 | No job takes a card from, digs through, or files onto a suspect pocket | ICD-05 3.6 | `test_rule4_a_suspect_pocket_is_not_picked_from_or_filed_onto` |
| 5 | If a person forces a move out of a suspect pocket without the camera, the destination becomes suspect (`spread`) | T-0041 (c) | `test_rule5_a_forced_move_out_of_a_suspect_pocket_spreads_the_doubt`; reference: `test_a_card_from_a_suspect_pocket_makes_its_destination_suspect` |
| 6 | One card high at **intake** or in a re-verify is sorted out on the spot through the camera, and the first pocket is touched again to tell two cards from one that only read high (below) | new; the second touch T-0403 | `test_rule6_one_card_that_only_read_high_at_intake_moves_and_is_not_catalogued_twice`, `test_rule6_double_at_intake_is_sorted_out_on_the_spot`, `test_rule6_double_again_while_sorting_out_is_followed`, `test_rule6_without_a_second_pocket_the_destination_stays_suspect` |
| 7 | A pick that fails three times, a jam, an obstruction, and a fault that leaves heights unexplained each mark the pockets involved | T-0015 gap 5, ICD-05 3.6 | `test_missed_pick_is_retried_then_stops_and_marks_the_pocket`, `test_jam_found_at_a_source_marks_it_and_moves_nothing`, `test_double_pick_that_then_jams_marks_the_source_as_well` |
| 8 | Only a re-verify (section 6), a confirmed double (rule 2, 6), a jam cleared as the person said, or a person's word clears a pocket | ICD-05 3.6 | `test_reverify_corrects_a_pocket_and_clears_it`, `test_jam_waits_for_a_person_then_logs_the_move` |
| 9 | A re-verify that stops before its floor (a jam, a fault, a loose card, a cover, a tray pulled from under a held card, a cancel, a power cut) makes its hold and spare suspect where they hold a card (`reverify_stopped`), once the card in flight is dealt with: its cards were placed one reading at a time and settled nothing (section 6). Asked for again, it goes on from its readings and its hold is trusted again (T-0306) | T-0291, T-0306 | `test_a_reverify_jammed_on_its_second_card_settles_nothing_and_doubts_the_hold`, `test_a_reverify_stopped_before_its_floor_settles_nothing`, `test_a_reverify_that_stopped_goes_on_and_its_floor_matches_every_card_read_before_and_after` |

Rule 4 is where this machine differs most from the reference controller. The controller keeps picking from a
pocket after marking it, so doubt spreads with every card and about 14 of 36 pockets end up suspect after 300
cards (finding T-0041). This machine stops at the first sign and repairs what two touches can prove, so doubt
rarely spreads at all (section 9).

**Why rule 2 may repair without the camera.** A double pick takes the top two cards of the source and sets them
down in the same order (finding T-0041). If the destination reads one high *and* the source reads one low, two
separate touches say the same thing, and the catalog knows which card was second from the top of a trusted source.
The service writes one `correction` row for it. This rests on the same trust as every dig (judgment call C-07:
cards are identified at intake only). If Tyler would rather every double went through the camera, switch `CONFIRM`
off and both pockets go to re-verify instead.

**A touch that decides where a card is must be clear** (T-0430). Rule 2's touch of the source and recovery's touches (section
7) ask which of two heights a pocket has, one card apart. A single touch is believed only within 0.075 mm (`CLEAR_MM`, half
of TH-H1) of one of them. Any other is made twice more where the head stands, and the mean of the three is believed within
0.12 mm (`SETTLED_MM`). If that is not near either, nobody knows: rule 2 leaves both pockets in doubt and recovery marks the
pocket. Before this one touch was believed within 0.15 mm, half a card, so two touches 0.08 mm off in opposite ways hid where
a card was with no pocket in doubt (finding T-0421). The limits are derived in finding T-0430. A height check in ordinary
work still counts a mismatch from 0.15 mm (section 1). Tests: `test_the_check_of_a_double_touches_again_between_two_answers`,
`test_a_motion_error_in_the_added_touch_of_a_doubles_check_leaves_both_in_doubt`; end to end
the 15 cases of two touches a little off in `simulation/e2e/test_e2e.py` (T-0421).

**Rule 6, a double at intake.** The feed pile is not catalogued, so nothing can be inferred. If two cards came, the
camera saw the lower one and the catalog has logged it; the upper card lies on top of it, unseen. The service picks
that top card again, photographs it, and puts it on a **different** pocket that the planner offered. Then, before
anything is written, it **touches the first pocket again** (T-0403), because the reading may have been wrong and the card
just moved may be the one already logged. That touch is held against the pocket's height from before the filing:

| First pocket, after its top card has left | Means | Catalog |
| --- | --- | --- |
| As high as before the filing | One card, or the pair came up together again | The logged card's row moves to the second pocket (`transfer`, `resolve`); no new card |
| One card higher | Two cards: the logged one is still there | The card just moved is a new card (in a re-verify: matched as any reading) |
| Anything else | Nobody knows | The camera saw what may be the same card: written as one card, whose row moves (T-0492; also if the second pocket read high too). It saw another card, or could not read it: written as a second card. **Both pockets are in doubt** either way |

If the second pocket read right too, both are trusted again (`verified`, cause `resolved`). If it read one high and the
first is as high as before, the chase repeats from the second pocket, three times at most [assumed]; if it read one high
and the first still holds its card, both stay in doubt.

The height from before the filing is itself one noisy touch, and one read too low is just how a single card comes to look
like two, in this touch as well. So the camera is heard too: one card by height but two different cards by the camera is
"anything else"; and if the camera saw what may be the same card twice, "one card higher" must be at least 0.205 mm
(`COPY_MM`, 0.10 mm short of a card [assumed]) instead of 0.155. Without that, 7 pockets in 25,440 filings were still
silently wrong at 0.05 mm of touch noise (finding T-0403). Tests: `test_rule6_the_camera_must_agree_with_the_height`,
`test_rule6_two_copies_of_one_card_that_came_together_are_two_cards`,
`test_rule6_a_first_pocket_that_reads_neither_one_nor_two_leaves_both_in_doubt`,
`test_rule6_two_that_stay_apart_are_not_chased_when_the_second_place_reads_high_too`,
`test_rule6_one_card_that_reads_high_in_every_pocket_is_followed_and_then_doubted`,
`test_rule6_one_card_the_camera_cannot_read_again_takes_its_row_to_the_reject_tray`.

**Why one row when nobody knows** (T-0492). Both pockets are checked afterwards, and a check mends only one of the two mistakes. A card with no
row is found and gets one. A row with no card ends in `missing`, as a card the machine lost, until a person writes it off or a real copy is fed in and taken for it. It was written as two
until T-0492, and one wall in 3,000 ended with such a card at 0.030 mm of touch noise (finding T-0492). Test:
`test_rule6_when_nobody_knows_and_the_camera_saw_one_name_twice_no_card_is_made_up_and_none_stays_unknown`; end to end the case that
was found, in `simulation/e2e/test_e2e.py` (T-0492).

A command refused in this touch goes through recovery, which touches the first pocket anyway and draws the same
conclusion (`test_a_motion_error_in_the_touch_that_counts_the_cards_still_counts_them`). A **power cut** or a restart
forgets the height from before the filing (it is kept in memory only), so nobody knows how many there were: where recovery finds the card,
it is written by the same rule. The first pocket stays in doubt, and its re-verify finds what is there
(`test_a_power_cut_while_a_high_reading_is_sorted_out_is_never_silently_wrong`).

**Never put a card back onto the pocket it was just picked from.** If the pick was a double, the pocket ends at
the expected height and nothing can ever show it. This is why rule 6 needs a second pocket and why a re-verify
needs two holding pockets.

**Jam.** A card in a pocket mouth needs a person. The app names the pocket and asks one question: *pushed onto
the pile* or *taken out*. Pushed in: the pending move is logged. Taken out: a catalogued card gets a `correction`
to outside (`removed_by_hand`); an uncatalogued one gets nothing. Then `HOME` (section 15), and the pocket is touched. If the height is what
the answer implies, the pocket is trusted again (`verified`, cause `user`). If not, it stays suspect and so does the
source, because two cards may have lodged together (found by the soak; `test_double_pick_that_then_jams_marks_the_source_as_well`).

**A source tray that is out** (T-0487). A cycle touches its source more than once: at every try to pick, and again where only the source can say what
arrived. If the source is a tray, its switch is read before each of these touches (`_need_source_in`, `_stands`). If it is out, or has been out since the
pick (a card can wait in `TRAY_HELD` while the feed pile is changed), it is not touched and no height is kept. What is concluded instead:

| Second touch | Tray out: the card | Tray out: the destination and the source |
| --- | --- | --- |
| Another try to pick, or the verdict after the third | None left the tray. Nothing is logged; the job gets `tray_open` and starts the card again when the tray is in | No doubt. The intake does not end |
| `_nothing_picked`, no vacuum at the station or above the destination | It fell, or there was none: `LOOSE`, a person looks | Not touched, no doubt |
| `_nothing_picked`, after the release | The destination's own height decides. One card higher: logged. Unchanged: the cup came down bare, nothing is logged, the job gets `tray_open`. A tray just put back has no height to compare: logged | Doubted only in the last case: a card or none |
| `_settle_seat`, the first card on a tray just put back reads off | Logged | From 0.55 mm under one card to 0.245 mm under it: no doubt, because two cards would need a seat further off than 0.55 mm. Anything else: doubted, because one card on a high tray and two on a low one read alike. Read as more than one card, a catalogued source is doubted too |
| `_confirm_double`, after a transfer that landed one card high | The one planned is logged | Both stay in doubt (`source_unclear`): the second card's row may be wrong |
| After a `resolve` (rule 6) | As when nobody knows how many there were | Both in doubt. No job reaches this: intake files in storage pockets and a re-verify uses the scratch pockets |

After a restart of the service with the card still on the cup, a tray that is in is believed, as in all of recovery, and compared with the pick's height in
the journal (`src_h0`). What this cannot see: two cards on a tray put back a card low read as one; with the source in, its next touch finds that, and
with the source out nothing does. Tests: the section "the source tray pulled out before a cycle touches it again" of `test_pickplace.py`.

**A jam on a tray that is a new seat** (T-0364, `Machine._check_tray`): the retrieved or the reject tray, not touched since it was put back or since
a restart. Its height may be further off than a card is thick (ICD-05 3.8), so by itself it can neither confirm the answer nor contradict it. Three things do:

1. **The source is touched**: it is one card lower for each card that was in the mouth. More than one: the source is suspect, and after *pushed
   in* the tray too, even if it reads right (two cards on a tray 0.3 mm low read as one).
2. **The cup tries to pick from the tray** up to 0.65 mm over its floor (the feed tray's figure, ICD-05 3.8), otherwise as in section 8's look: a card is there, or none. That finds a wrong answer on a tray that
   was empty. A card that comes up is set down again; if it sticks, falls or the power goes meanwhile, a look at the tray is owed (`service_tray_look`).
3. **The height** has to lie within 0.65 mm of what the answer implies: with the first two known, it only has to be possible.

Cards that lay on the tray before are looked at before its next move, as after any opening, so a wrong answer there is asked about. If the source is a
tray that came out as well, it proves nothing: after *pushed in* the jammed tray is trusted only if its height agrees within 0.15 mm
(`test_a_jam_from_a_tray_that_came_out_too_is_judged_by_the_tray_alone`). A tray that is out when the person answers is not touched: the
answer is refused until it is in. The feed tray, once it was out, has no height to compare and no catalog to doubt: any pile below its mouth clears it
(`test_a_feed_tray_taken_out_to_free_a_card_is_not_doubted`).

**Loose card.** The vacuum disappeared somewhere that is not over a pocket the service can check. A catalogued
card gets a `correction` to outside at once (`dropped`): the service knows it left its pocket. An uncatalogued one
gets nothing. The machine stops in `LOOSE`, because a card on the corridor floor could foul the carriage, and the
app asks the person to look. A card that left this way is **missing**: still in the catalog, in no pocket, not
checked out. When that printing next comes through the feed tray or turns up in a re-verify, the service reuses the
missing card's row instead of creating a new card (`test_reverify_finds_strays_and_reports_missing_cards`).

## 6. Re-verify

Re-verify empties a suspect pocket through the photo station and rewrites the catalog to match what the camera
sees. It is the only automatic way to clear a pocket whose heights two touches cannot explain.

It needs two empty, trusted pockets: a **holding** pocket and a **spare**. The two scratch pockets serve, the
one on the pocket's own level as the hold (T-0447). The planner should also keep one storage pocket empty, so that a suspect scratch pocket can itself be re-verified.

1. Run `reverify` cycles from the pocket to the holding pocket until the touch reads `floor`.
2. For each card the camera sees, decide which catalog card it is. Copies of a printing are interchangeable (R5).
   "Of that printing" means the reading and the card share a printing: the reading's one printing (`exact`) or any of
   its candidates (`name_only`), against the card's `card_option` rows (its printing, or any of its candidates if it
   is `name_only`; ICD-05 3.4, T-0193). Within a step the best-scored card wins (lowest sum of the two ranks, 0 when
   both best guesses agree), then the step's own order. First step with a match wins:
   1. a card of that printing the catalog has in this pocket → `transfer` if it is the catalog's top card, else `correction`;
   2. a **missing** card of that printing → `correction` from outside;
   3. a card of that printing the catalog has in another suspect pocket → `correction` from that pocket. Not from this re-verify's own
      hold or spare: what lies there was read already, and a card is read once. A scratch pocket that is neither of the two counts as any other (T-0451);
   4. otherwise a new card → `intake`, reason `found`.

   A card a person corrected is also found by what the camera said of it before: in this pocket after step 1, elsewhere after
   everything else and before step 4 (below, "A corrected card read again").

   This places each card for the moment and settles nothing; step 4 decides (T-0280).
3. If a place on the holding pocket reads one high, two cards came out together, or one that only read high: sort it out as in rule 6, using the spare. One card gives one reading (`test_reverify_of_one_card_that_only_read_high_finds_one_card`).
4. At the floor, the readings are matched to the cards as a whole (below, "Matched as a whole at the floor"): cards
   that change readings move by `rematch` corrections, and an `exact` reading settles a `name_only` card only where the
   evidence decides it. Then every card the catalog still lists in the pocket gets a `correction` to outside (`missing`).
5. Append `verified`, cause `reverify`. The pocket is empty and trusted.
6. Either leave the cards where they are (the holding pocket was an empty storage pocket: one cycle per card), or
   move them back with ordinary `transfer` cycles (two cycles per card). The planner chooses.

Tests: `test_reverify_corrects_a_pocket_and_clears_it`, `test_reverify_finds_strays_and_reports_missing_cards`,
`test_reverify_by_relocation_leaves_the_cards_in_the_new_pocket`, `test_reverify_survives_a_double_pick_of_its_own`,
`test_a_reverify_does_not_take_a_card_from_its_own_hold`, `test_a_reverify_finds_a_card_the_catalog_has_in_a_doubted_scratch_pocket`.

Cost, at the 12 s per move the twin assumes [assumed] plus about 7 s per card for the station detour
[derived in ADR-0013 from assumed speeds]: a 60-card pocket takes about 19 minutes by relocation and about 31 with
the cards moved back. This is why the cheaper repairs of rules 2 and 6 come first.

A card the camera cannot identify during a re-verify goes to the reject tray as a new, unidentified card. At the floor it gets its own row
back when only one card can be it (T-0532, below); otherwise its catalog row in the pocket ends up `missing`, and the person resolves
both in the review queue. The same holds for a
returned card read as `none` at intake: its checkout stays open. The soak's third table (section 9) counts both: they
are the only duplicates left once matching uses candidates (`test_soak_with_wrong_best_guesses_catalogues_twice_only_cards_read_as_none`).

**A `name_only` reading (T-0085).** The name is certain and the printing is one of a short list (ICD-06 section 3), so
the card is filed like an `exact` one, never rejected: it goes to storage under its best guess with
`printing_sure = 0` and its candidates in `ident_candidate`, and ICD-05's `review_queue` lists it until a person
picks the printing in the app (ICD-05 3.4). Wherever the service matches a photographed card to a catalogued one (this
re-verify, a found or a returned card at intake), a `name_only` reading matches a card of any of its candidates, and
the match keeps the catalogued identity: a `name_only` reading never downgrades an `exact` one
(`test_a_name_only_reading_matches_a_catalogued_card_by_any_candidate_and_never_downgrades_it`,
`test_a_lost_card_read_as_name_only_is_found_and_keeps_its_identity`). The candidates are journalled with the printing,
so a restart after the photo files the card the same way (`test_a_power_cut_after_a_name_only_photo_keeps_the_candidates`).

**An `exact` reading of a `name_only` card (T-0193).** The other direction: the catalogued card is `name_only` and
its best guess is wrong, and a later reading is `exact` and among its candidates. It is that card (before T-0193 the
card was marked `missing` at the floor and a second card created, because only the best guess was compared). The
`exact` reading then settles the printing: a `source = 'vision'` row with `printing_sure = 1`, so the card leaves the
review queue, as a card first read `exact` would never have entered it (judgment call, finding T-0193). An `exact`
reading outside the candidates is a different card
(`test_an_exact_reading_outside_a_name_only_cards_candidates_is_a_different_card`). Tests:
`test_an_exact_reading_among_a_name_only_cards_candidates_is_that_card_and_settles_it` (re-verify),
`test_a_returned_name_only_card_read_exact_closes_its_checkout` (return).

**Exact cards first (T-0241).** A settle is for good, so an `exact` reading must not settle a `name_only` card while
an `exact` card of that printing is the card it really is. Score alone cannot tell them apart: a `name_only` card
whose (wrong) best guess is the printing read scores 0, as the exact card does, and the rule's own order (oldest
missing first, missing before checkouts) then picked whichever came first. So an `exact` reading is matched in two
passes. The first goes through every step of the rule (re-verify: this pocket, missing, other suspect pockets;
intake: missing, then checkouts) with only the cards whose identity is already `exact` as that printing; the second,
only when the first found none, goes through the same steps with every card, `name_only` ones included, and settles
what it finds. A `name_only` reading settles nothing and keeps one pass. Tests:
`test_an_exact_reading_goes_to_the_exact_card_of_that_printing_before_a_name_only_card` (intake, with the exact
card missing and with it checked out),
`test_a_reverify_reading_goes_to_a_lost_exact_card_before_a_name_only_card_in_the_pocket` (re-verify) and
`test_an_exact_reading_prefers_an_exact_card_over_a_name_only_card_whose_best_guess_it_is` (both best guesses agree;
fails on the code before T-0193 too). A database made before T-0085 gets `service_inflight.candidates`
added at start-up (`test_a_journal_table_from_before_t0085_gains_its_candidates_column`).

**A corrected card read again (T-0446).** A person corrects a card because the camera took it for another, and the camera may do so
again. Matched by its identity alone the card was `missing` after the next check of its pocket, or its checkout stayed open, and a
new card stood under the old misreading. So a card with a `user` row also matches by its old readings, the `vision` rows before that
row (ICD-05 3.4; `MISREAD` and `MISNAMED` in `pickplace.py`), and the person's answer stays its identity.

| Where the reading is matched | When the old readings count | Which of them |
| --- | --- | --- |
| The pocket being re-verified | After an `exact` card of the printing (a `name_only` reading: after every card that matches as it is), before missing cards: the card is expected here | All |
| Missing cards and other suspect pockets (re-verify), missing cards and open checkouts (intake) | After every other catalogued card | For a `name_only` reading all; for an `exact` one only what a reading named first |

A real copy of the misread printing, fed in while the corrected card is in the machine, is a new card, because intake looks only at cards
that are out. What nothing can tell apart, and what the service does:

- **The corrected card is out, and another card of the misread printing comes in.** If the catalog has such a card out too, it is
  that one, and the corrected card is found by the next such reading. If not, it is taken for the corrected card: right when the camera
  misread again, wrong when it is a card new to the machine or a copy the catalog has elsewhere. Wrong, the
  catalog holds one card fewer than there are, until the corrected card comes in too and becomes a new card under what it is read as.
- **A `name_only` card and a corrected card are both out, and an `exact` reading fits both.** It is taken for the `name_only` card, which is not
  settled and stays on Review (`_ident_known`; at a floor, `_rematch`).
- **The camera misreads a corrected card in a new way.** Nothing links that reading to the card: it goes `missing` and a new card is made, as for
  any card misread for the first time.

At a floor an old misreading costs less than a missing card in the pocket itself, and more than every other card already catalogued when
its card is lost. A stray read as the old misreading may take the corrected card first, whose own right reading then makes a new card. So the
job's new cards join the match of the next section (T-0446; in every re-verify since T-0499): one given to another reading takes that
reading's identity, and one no reading needs is removed (`remove`, reason `rematch`). Tests: `test_corrections.py`, from
`test_a_corrected_card_misread_as_before_stays_that_card` on.

**With as many readings as the pocket had cards, a corrected card's place comes first (T-0451).** The card `q`, read `p`, and the card
`p`, read `q`, lie in one pocket and a person named both. Read the same way again, each reading is the other card's printing now, and
the two rows changed places in silence (section 9, fifth table). So when nothing is lost or added, an old misreading
costs less than one step of the stack's order (`KEPT_COST`) at the card's own place. At another place an `exact` reading of it costs what it does
on a `name_only` card, `PASS_COST`, or the corrected card would take the sure reading of an unsettled one. With another number of readings (a card
lost or added) the places prove nothing and the order above holds. A card read as `none` counts as read, and its reading keeps its place among the others
(T-0499; before, every place below it was one off). Tests:
`test_two_corrected_cards_that_are_each_others_old_misreading_keep_their_places`,
`test_two_corrected_cards_keep_their_places_under_a_card_that_could_not_be_read`,
`test_a_corrected_card_does_not_take_the_sure_reading_of_an_unsettled_card`.

**Matched as a whole at the floor (T-0280).** The two passes still left wrong settles, and silent ones: 1.15 a run at
50 % wrong best guesses and 3.15 at 100 % in section 9's fourth table, which said nothing was settled wrongly. The
mechanism is the card-by-card order. A `name_only` reading whose wrong best guess is an exact card in the same pocket
takes that card (score 0, against 1 for its own card); the true copy of that printing, read `exact` next, finds no
exact card left and its second pass settles the `name_only` card still in the pocket as the wrong printing. So in a
re-verify `_log_found` only places each card for the moment (step 2 above), keeps the reading (`service_reverify_read`) and
settles nothing; at the floor `_rematch` matches the readings again, all at once:

1. **Who takes part.** Every reading that took a card from this pocket or from the missing cards, against the
   pocket's cards when the job began plus every missing card a reading could be (T-0291: before, only the missing
   cards the job took, so a lost `name_only` card whose lost partner was not read had no rival and was settled; seed
   37 of the physical soak at 100 %, `test_a_lost_name_only_card_is_not_settled_because_its_lost_partner_was_not_read`).
   A reading that took a card from another suspect pocket keeps it. One that made a new card takes part with that card, which costs
   more than any other (T-0499; since T-0446 only where a reading fitted a corrected card's old misreading): a `name_only` reading may have taken
   an exact card's row, and that card's own reading then made a new card. The one no reading needs is removed
   (`test_a_card_made_because_another_reading_took_its_row_is_removed_at_the_floor`). A new card a person named meanwhile stays. A reading of
   `none` is matched to nothing: it only keeps its place (`service_reverify_read` with no printing); what becomes of it follows item 6.
2. **One minimum-cost assignment** (`pickplace.assign`, the Hungarian method, standard library only; a pocket holds
   at most 100 cards). A reading and a card must share a printing. The cost is lexicographic: an `exact` reading on a
   card not `exact` as its printing (T-0241's second pass); then a missing card rather than one of the pocket's (the
   rule's step order); then **the stack's order**, the squared distance between the card's place from the top when the
   job began and the reading's place (the camera reads top first; squared, so a stray or a lost card that shifts every
   place below it never makes a crossed match cheaper); then the score. A tie keeps the card-by-card choice.
   **Two cards that came up together** (rule 6) were read the lower one first, because the camera sees the pair from below, and the
   upper one when the pair was sorted out: their two places are exchanged (T-0306; before, an `exact` reading of the upper card settled the
   lower one wrongly, seed 11 of the physical soak at 50 %, `test_two_cards_that_came_up_together_were_read_the_lower_one_first`).
3. **Cards that change readings move** by `rematch` corrections (ICD-05 3.3): each pocket is rewritten from the bottom,
   so taking a card from higher up never disturbs a place already written. A card no reading takes goes outside with
   reason `missing`, as the floor would make it.
4. **Settle only what the evidence decides** (`Machine._decided`, T-0280, T-0291). An `exact` reading matched to a
   `name_only` card settles it only when all of these hold:
   - every card the pocket held when the job began was read (a card taken away unseen shifts every place above it,
     so the stack's order is no evidence; then only a margin of a whole step without it decides: an `exact` card, a
     lost card, or no other possible match). A card no reading took counts as read when the reading at its own place was `none` (T-0499,
     `test_a_card_is_settled_beside_one_that_could_not_be_read_at_its_own_place`); a `none` at any other place may be a stray;
   - every other complete match that gives that reading another card costs at least one step of the stack's order
     more, or is impossible;
   - the ranks do not prefer another card for it: without the stack's order, the best complete match that gives it
     another card is no cheaper;
   - with every card read, the step holds as well without the first claim an `exact` card has to an `exact` reading (T-0532). That card may lie
     further down and take the reading of an unsettled copy, which is then left with its neighbour's reading: seed 27 of the physical soak
     at 50 %, `test_an_exact_card_that_takes_an_unsettled_copys_reading_settles_nobody_as_the_wrong_printing`.

   A rank score alone never decides a settle, because wrong best guesses invert it. And where the stack's order and
   the ranks disagree, nothing tells right from wrong: two `name_only` partners each filed with the other's printing
   first read exactly like the same two filed rightly and put back with their places swapped (T-0280 let the stack
   win, which settled both of the second pair wrongly). Two lost cards with the same candidates have no place to
   compare. In each case nothing settles and the cards stay in the review queue, right by their candidates. The
   placement still follows the cost: with the places swapped, the row shown at each place has the other card's best
   guess first (accepted, judgment call T-0291: the person sees both printings in the review queue).
5. **A re-verify that stops before its floor settles nothing** (a jam, a fault, a loose card, a power cut; T-0291).
   The cards already read stay placed card by card, and the card in flight is logged the same way after `jam_cleared`
   or a restart from the journal; none of them is settled (`_log_found` settles only inside a running job's floor).
   Placed one reading at a time they can be wrong (the mechanism above), so the hold and the spare, each that holds a
   card, become suspect (`reverify_stopped`, rule 9) as soon as nothing is in flight: at the job's own stop, or after
   the person's answer or the restart has finished the cycle (an answer that verifies the jammed pocket comes first,
   so the mark is not cleared by it). `service_reverify` (ICD-05 3.9) keeps the job open across a power cut.
6. **A stopped re-verify goes on when it is asked for again** (T-0306). Its readings are in the catalog's file, that of the card in flight
   included (it is logged after the stop, by the answer or the restart, and its reading with it). A re-verify of the same pocket
   takes the same hold and spare, whatever it is offered, touches those that hold cards (section 12, `hold_touches`), and carries on with the
   pocket's next card; the floor matches every reading, so a stop changes nothing in what is settled. It cannot go on, and the hold needs a
   re-verify of its own as before, if a card was moved in or out of one of the three pockets since, if the hold or the spare is doubted for another
   reason than the stop, if its touch disagrees, or if a person said `cards_touched` (`pickplace.resumable`, ICD-05 3.9). Only the last re-verify is
   kept: one begun afresh, of the hold too, drops the readings of the one before.
   Tests: `test_a_reverify_that_stopped_goes_on_and_its_floor_matches_every_card_read_before_and_after`,
   `test_a_reverify_stopped_in_the_middle_reads_only_the_cards_that_are_left`, `test_a_reverify_that_stops_twice_goes_on_twice`,
   `test_a_hold_that_no_longer_reads_its_cards_stops_the_going_on`, `test_the_touch_of_the_hold_cut_short_is_made_again`,
   `test_what_happened_to_the_three_pockets_since_decides_whether_it_can_go_on`,
   `test_a_check_that_stopped_and_goes_on_still_tells_a_stray_from_the_corrected_card`,
   `test_a_catalog_made_before_the_readings_were_kept_opens_and_doubts_as_before`.

**The one card that could not be read keeps its own row (T-0532).** After the match, `Machine._give_back` looks at a reading of `none` once more. If it is
the only one, exactly one card of the pocket was taken by no reading, that card lay at the place of the `none`, and as many cards were read as the
pocket held, then it is that card. The new card is removed (`remove`, `rematch`) and the old row takes its place on the reject tray (a `rematch`
correction), with the identity it had and the new picture. The review list says so: "The machine could not read this card when it checked its pocket …"
(`catalog_read.UNREAD`), until a person says which card it is. Two unread cards, a `none` at another place, a card more or fewer than the pocket held, and a
new card that a person named or took away meanwhile change nothing: the old row goes `missing`, the new card waits for its name.
What it gets wrong: a card taken out unseen, and a stray that cannot be read put exactly where it lay. The stray goes by the name of the card that was
taken, on the reject tray, until a person looks at it; before, that card was `missing` and the stray had no name. Tests (`test_corrections.py`, `test_photos.py`):
`test_the_one_card_that_could_not_be_read_keeps_its_own_row`, `test_the_only_card_of_a_pocket_that_could_not_be_read_keeps_its_row`,
`test_two_cards_that_could_not_be_read_are_told_apart_by_nobody`, `test_an_unread_card_at_another_place_or_beside_a_card_too_many_is_nobodys`,
`test_an_unread_card_a_person_named_or_took_during_the_check_stays_as_they_left_it`,
`test_a_stray_that_cannot_be_read_in_the_place_of_a_card_taken_unseen_goes_by_that_cards_name_until_a_person_looks`,
`test_a_card_a_check_could_not_read_keeps_its_name_and_shows_the_picture_that_said_nothing`.

Tests: `test_a_reverify_matches_the_pockets_readings_to_its_cards_as_a_whole` (the mechanism in one pocket; fails on
T-0241's code with a wrong settle), `test_two_name_only_partners_settle_nothing_when_the_stacks_order_and_the_ranks_disagree`,
`test_two_name_only_cards_filed_rightly_with_their_places_swapped_settle_nothing`,
`test_a_card_taken_by_hand_leaves_the_stacks_order_no_evidence_for_a_settle` (the three fail on T-0280's code),
`test_an_exact_reading_settles_nothing_when_nothing_tells_two_cards_apart`,
`test_a_reverify_jammed_on_its_second_card_settles_nothing_and_doubts_the_hold` and
`test_a_reverify_stopped_before_its_floor_settles_nothing` (both fail on T-0280's code with a wrong settle),
`test_assign_finds_the_cheapest_whole_match`. Each cost and rule of the match has a test that fails without it
(review of T-0280 found six that did not): `test_an_exact_reading_goes_to_the_exact_card_even_against_the_stack_and_the_ranks`
(`PASS_COST`), `test_a_reading_goes_to_a_card_of_the_pocket_before_a_lost_card_and_the_lost_card_stays_missing`
(`LOST_COST`, and a displaced card sent outside), `test_a_tie_keeps_the_card_by_card_choice_and_moves_nothing` (the
own-card tie-break), `test_ranks_that_differ_by_less_than_a_step_of_the_stack_never_settle` (the margin is a step, not
any margin), `test_a_stray_on_top_shifts_every_place_and_the_squared_distance_still_settles` (squared, not linear); and
`test_soak_with_wrong_best_guesses_that_are_printings_in_the_wall_keeps_the_ledger`, which now also asserts no wrong
settle on four seeds at 50 % (seed 3 fails on T-0241's code). Section 9's fourth table counts wrong settles with
`test_pickplace.wrong_settles`: a settle whose printing is not the twin's printing of the physical card that catalog
card was made for (`record_creation`). Intake still matches card by card (one reading at a time is all it has); no
wrong settle came from it in the soak.

## 7. Recovery: power loss, firmware fault, service restart

A power cut or firmware shutdown switches the pump and valve off (finding T-0015), so a card on the cup falls. The
firmware forgets its position. What the service knows is the journal row.

0. If the error was Klipper's "No trigger" or "Probe triggered prior to movement" in reply to `TOUCH`: `HOME` and
   stop in `FAULT` (the switch cannot be trusted). If `HOME` itself failed: stop in `FAULT` with nothing more sent.
   A person looks, says it is fixed, and recovery starts again here. After any other probe error, or an
   `E_NOT_HOMED`, a `HOME` is owed: it is sent before the next move. A motion error during any step below,
   including the rest of the cycle once the card is found on the cup, starts recovery again here with that error;
   after 3 in a row [assumed] that are neither of the two above, stop in `FAULT` (`recovery_failed`). The 3 include
   the error that started recovery, whether that was a cycle's, a restart's or none (T-0149). A command that got no
   answer at all (a timeout, a dropped connection: `link`) stops in `FAULT` (`link_lost`) at once, wherever it
   happens, since whether it ran is unknown. So does a failed read of the Pi's own sensors (`sensor_failed`) and a
   cancelled call (`cancelled`; the cancellation then goes on to the caller) (T-0156). The journal is kept consistent at every step, so starting again is
   always safe (T-0141).

   **A firmware shutdown** (ICD-03 section 3 c) is told by the state, read through the link at the top of every pass
   (T-0184), never by the error's text. A cycle that meets one stops in `FAULT` (`shutdown`, or `stopped` after Stop
   now) with nothing more sent: the board's outputs went off, so a carried card has dropped, and a lost link to the
   board is a cable or power a person should see. When a person clears it (or the service starts and finds the
   firmware not `ready`), recovery sends what ICD-03 section 3 c names for the state (`motion.next_restart`, T-0349):
   `firmware_restart` after a `shutdown`, `restart` in `error` and after a Stop now that found Klipper still starting
   (no `ready` read since the last restart: `firmware_started`, T-0381), nothing in `startup`, where it waits (`RESTART_POLLS`
   reads, `RESTART_POLL_S` apart: 120 × 1 s, since Klipper looks for its board for 90 s); a board that was unplugged may
   need two requests, and each reason is acted on once. For `RESTART_SEEN_POLLS` reads an unchanged answer is taken for the
   old one. Stop now ends the wait (`stopped`). Then it owes a `HOME`, forgets the wall's count (a restart is a start-up for it,
   ICD-03 section 1) and goes on below; the error that came before the restart no longer stands. A state that never
   reads `ready`, or a second shutdown, is `FAULT` (`shutdown`) again. **Only a firmware found down at the first read
   of the recovery is restarted** (T-0235): one that goes down later in the same recovery, whether a shutdown or Stop
   now pressed while recovery runs, ends in `FAULT` (`shutdown` or `stopped`) with no `firmware_restart` and no `HOME`
   until a person answers. Stop now pressed during recovery's last command, with nothing after it to be refused,
   still ends in `FAULT` (`stopped`) rather than where recovery would have ended; the journal says where the card
   was, so `fault_cleared` picks up from there. `stopping` is cleared when a person answers the fault. A failed `HOME`, a failed count or
   `recovery_failed` whose firmware turns out not `ready` is reported as `shutdown` too.

   **A card on the cup in `FAULT` is held, pump on, with no time limit** (T-0149, judgment call in its finding). The
   firmware never releases the motors or parks while the pump runs (ICD-03 section 4), and the service sends nothing
   until a person answers. A limit would have nowhere safe to put the card: after `switch_failed` the head has homed
   to the well, after `home_failed` it cannot move, after `link_lost` or `cancelled` it cannot be told to (or was
   told to stop), after `sensor_failed` it cannot tell where the card is, and after
   `recovery_failed` what keeps being refused may be the very move a release needs. Releasing there drops the card
   into the base. Whether the pump may run that long is B-002's to measure (the pick rig, where the pump is; T-0161
   adds the continuous-run step) [assumed: continuous duty];
   `test_a_card_held_in_fault_stays_on_the_cup_with_the_pump_on_until_a_person_answers`.
   **A cover off** is asked next, on every pass (section 12, T-0298): the loop reads open, the error is `E_COVER_OPEN`, or
   the loop opened unasked under the job running. Nothing is sent, the error is not one of the 3, and the state is `COVER`
   until the loop closes (and, under a job, a person answers); then recovery starts again here with a `HOME` owed.
1. If the journal is empty: `HOME`, done. Nothing was in the air.
2. If the phase is `jammed` or `loose`: `HOME` and show the same prompt again.
3. If the firmware is still homed (or only owes a `HOME`) and the vacuum is present, the card is still on the cup:
   `HOME` if one is owed (it keeps the card on the cup), `LIFT` and continue the cycle. An intake card that was not yet photographed goes to the station first.
4. Otherwise (the firmware is `ready` again by step 0: a restart drops a held card) `HOME`, count the wall if its count is not known, and look for
   the card with empty-cup touches. **A firmware restart forgets the count** (T-0223): Klipper starts again from
   `machine.cfg` and holds an unmeasured wall to the two-column starter, refusing any pocket beyond it. The service
   learns this from the firmware itself, not from how it heard of the restart (T-0235): before the touches it reads
   `_CC.wall_columns` (ICD-03 section 2), which is 0 after any restart (a shutdown, a power loss, a restart reported
   only as a dropped link) and after the cover loop opens. On 0 it forgets its own count and sends `MEASURE_WALL`
   after the `HOME` and before the first touch, as at start-up (T-0233). T-0233 told a restart by the error
   (`motion.classify` `other` with the firmware not homed); that missed a restart seen as `link_lost` and was dropped. A count that fails ends in `FAULT` (`wall_count`)
   with the journal kept; so does a journal pocket in a column the count found `absent` or `uncalibrated`, since the
   wall changed while the power was off with a card on its way there. Step 3 never counts: `MEASURE_WALL` refuses
   with the pump on, and a card still on the cup means the firmware did not restart, so it still has its count.
   Steps 1 and 2 send only `HOME`; the next move to a pocket beyond the starter (`_to_pocket`, T-0242) reads the
   firmware's count and counts first if it is 0.

A reading in the table is one of the heights it is held against by the rule of section 5: clearly so in one touch, or by the
mean of three; what is still between them is "anything else" (T-0430). A motion error in an added touch starts recovery again.

| Touch | Reading | Conclusion | Catalog |
| --- | --- | --- | --- |
| Source, a tray that is out | not touched, no height kept (T-0398) | Unknown | Go on to the destination. If the card is not found there: loose card, and the tray suspect (`fault`) if it has a catalog, because the card may have fallen back on it. Not the feed tray, and not a tray that was only looked at (section 8), whose look is still owed |
| Source | `mouth` | Fell back and lodged | `JAMMED` at the source; pushing it in logs nothing (it never left) |
| Source | height before the pick | Never left, or fell back flat | Nothing; journal cleared |
| Source | one card lower | It left | Go on to the destination |
| Source | anything else | Unexplained | Mark the source suspect (`fault`); go on |
| Destination | `mouth` | Lodged there | `JAMMED` with the move pending, as any jam |
| Destination, a pocket, or a tray whose height is still stored | one card higher, identity known | It was set down before the cut | The cycle's transaction, as if nothing had happened |
| Destination, a tray touched with the card (`dst_h`) | the height of that touch | It was set down, read or not | The cycle's transaction; the tray also suspect (`fault`) if the source is not exactly one card lower, or is a tray that is out, or the tray is further off than a first touch may be |
| Destination, a tray with neither | anything below `mouth` | The card never got there: a tray may sit a card's thickness off, so its height proves nothing | Loose card; the tray suspect (`fault`) unless it reads unchanged |
| Destination, a tray that is out | not touched: there is no pile, and the bay's floor is no height (T-0377) | Not there | Loose card; the tray suspect (`fault`) only if the card had been set down on it (`dst_h`), because it then went out with the tray |
| Destination | unchanged | Not there | Loose card |
| Destination | anything else | Unexplained | Mark the destination suspect (`fault`); loose card |

"Out" is read from the tray's switch just before the touch. A tray that came out and went back since the switch was last read counts as
out (T-0395). With the card still on the cup (step 3) the source is not touched at all, and its height is lowered by the card only if one is still stored: a tray
that came out during the fault has none, and may hold another pile (T-0398). Tests:
`test_power_lost_in_an_intake_and_the_feed_tray_then_out_leaves_its_bay_alone`,
`test_two_cards_set_down_and_the_feed_tray_then_out_doubt_the_pocket`,
`test_power_lost_in_a_move_from_the_retrieved_tray_and_that_tray_then_out`,
`test_power_lost_as_a_look_holds_a_card_and_the_tray_then_out_is_looked_at_again`,
`test_a_card_still_held_after_a_fault_keeps_no_height_of_a_feed_tray_that_was_out_meanwhile`.

A destination that was not yet chosen (intake, before the photo) is not touched. A restart forgets every tray's height, so
after a power cut a tray is judged by `dst_h` alone (T-0347; `test_a_cut_after_a_card_is_down_on_a_tray_put_back_off_logs_it_once`,
`test_a_cover_opened_in_the_source_touch_after_a_seating_logs_the_card_once`,
`test_a_card_that_never_reached_a_tray_put_back_off_is_not_logged_there`).

ICD-05 section 3.6 carries the same table (T-0075; its first draft marked both pockets suspect after any fault).
A tray with neither is touched once: its height answers nothing. Tests of the added touches:
`test_a_recovery_touch_between_two_answers_is_repeated_and_then_doubted`,
`test_a_motion_error_in_the_added_touch_of_recovery_starts_recovery_again`,
`test_a_tray_that_is_a_new_seat_and_was_never_lowered_onto_is_touched_once`,
`test_a_tray_the_card_was_set_down_on_is_touched_again_against_that_touch`.

Two touches settle most cases, and a suspect pocket costs a re-verify. The pockets are marked only when a height is unexplained.
`test_power_loss_at_any_point_ends_consistent_after_the_prompts` cuts the power (the twin's `power_loss`) at six
points of a transfer, with the card falling where the head is or between pockets, and checks that the catalog
matches the machine after the person has answered whatever prompt appeared.
`test_power_loss_at_the_station_drops_the_card_where_no_pocket_is` does the same over the photo station.

Not covered, and passed to other lanes in the finding: the head may be down inside a pocket when power returns,
and the lift may have sunk (ADR-0003, B-002). `HOME` must be safe from that position. That is the firmware's
homing sequence, not this state machine.

## 8. What a job gets back, and what the planner must do

| Result | Meaning | Job should |
| --- | --- | --- |
| placed | The card is where the plan said; `delta` 0 | Continue |
| placed, one high, repaired | Rule 2 or 6 fixed it | Continue; re-read `placement`, it changed |
| placed, pocket now suspect | The catalog row is written; a pocket is doubtful | Re-plan around the suspect pockets; queue a re-verify |
| `input_empty` | The feed tray is empty, as far as a grip can tell. `Stop.message` then says what to look for: a card that cannot be lifted reads like the tray's own floor (T-0346) | End the intake job normally; show the message |
| `suspect` | Refused, or the source read wrong; nothing moved | Re-plan (another copy of the card, another pocket); queue a re-verify |
| `missed`, `jam_at_source` | Nothing moved; the pocket is marked | Re-plan; tell the user |
| `jam`, `loose` | The machine is waiting for a person | Pause the job; resume after the prompt |
| `tray_open` | A tray is out | Wait |
| `tray_held` | The tray the card on the cup goes to is out (`TRAY_HELD`) | Wait: the cycle ends by itself once the tray is in, and its move is in the log |
| `no_card_data` | Refused: the service has no recognition index; nothing moved | End the job; say there is no card data, with why (section 14). A re-verify the service would start by itself waits until there is |
| `camera_uncalibrated` | Refused: the camera has no usable station calibration; nothing moved | End the job; ask for "Calibrate the camera" (section 13) |
| `wall_uncalibrated` | Refused: the track motor stalled and the wall could not be calibrated again; nothing moved. `jobs.refusal` gives the same code on a machine never calibrated (section 11) | End the job; ask for "Calibrate the wall" (section 15) |
| `tray_not_empty` | "Calibrate the camera" refused: delivered cards lie on the retrieved tray | Ask the person to empty it |
| `tray_unsettled` | Refused: a person took part of what lay on the retrieved or the reject tray and is being asked about it; nothing moved. Only moves to or from that tray, a `retrieve` before its first dig (retrieved), an `intake` (reject) | Pause the job until the `retrieved_tray_not_empty` or `reject_tray_not_empty` item closes (`tray_answered`) |
| `fault` | Recovery ran and could not finish the cycle | Read the state: `IDLE` → re-plan; `FAULT` → pause and ask a person to look at the machine, naming the cause (`switch_failed`, `home_failed`, `recovery_failed`, `link_lost`, `sensor_failed`, `cancelled`; `fault_cleared` when done; after `cancelled` nothing physical went wrong and the app may call it itself); otherwise as `jam`/`loose` |

The planner must also: offer a second pocket with every intake (rule 6); keep the two scratch pockets and one
storage pocket empty and trusted between jobs; never plan a move that returns a card to the pocket it just left;
and finish or undo an interrupted dig, which can leave correctly catalogued cards sitting in a scratch pocket (the next retrieval or
the tidy-up below does).

**The reference retrieve job re-reads the catalog after every move (T-0174).** A double confirmed at the source
(rule 2) moves two catalog rows at once, so a count of the cards above the wanted one, taken before the dig, is
wrong from that move on: it dug the wanted card itself into scratch, or left the card under it on the retrieved
tray (finding T-0045). `Machine.retrieve` now chooses each transfer from `placement` as it stands: a card on the
retrieved tray the job did not mean to put there goes back to the storage pocket it last left (the wanted card
steps aside to scratch while it lies on top); a card that should be on the tray and is not is delivered, digging
what lies above it to the scratch pocket of the level it is lifted from, or to the other one only when that one is full or
in doubt (T-0447); then scratch is emptied, both pockets, wherever an earlier run's dig went (`_waiting`; a doubted one is
left to its own check, unless cards of the pocket being dug lie in it: `Stop("suspect")`), each card to the storage pocket it last left. The
job ends when the tray holds what it held before plus the wanted card and scratch is empty, so a double on the
last restore no longer ends in `Stop("empty")`, and a job run again after a `Stop` finishes the one before. The real
planner must keep the same rule: plan the next move from the catalog after the last one, never from a list made
before the job.

**The real one is `retrieval.py`** (T-0360), used by the job `retrieve` (`jobs._retrieve`) and by its estimate; `Machine.retrieve` stays the
reference for one card. `next_move` looks at a picture of the catalog and gives one `transfer`, the first of these that applies:

1. A card a job put on the retrieved tray that nobody asked for (a double) goes to storage; if other cards lie on it, those
   step aside to scratch first, and come back.
2. A wanted card on top of its pocket is delivered.
3. A card in scratch goes to a storage pocket that holds no wanted card, if there is one. So a dig is finished before the next begins,
   and what a cut job left in scratch is put away first.
4. The pocket with the fewest cards to move is dug: its top card goes to the shortest storage pocket without a wanted card, on its own level
   if one has room, and **stays there** (`lanes/app/RECORD.md` decision 3). With no such pocket it goes to scratch, then to the two pockets
   kept for returned decks, then onto a wanted card.

The copies are chosen once (finding T-0062's rule) and kept while each can still be had; a copy in a pocket that comes into doubt, or
that is lost, is replaced by the next easiest. A pocket is never dug twice for one card, and a card never goes back to the pocket it just left, except
from scratch.

**An extra card outlives its job** when that job ends before step 1 has taken it back: a power cut, a restart, a retrieved tray in doubt, a cancel
while a person was needed. The next `retrieve` takes it back before it brings anything (T-0402), and its estimate counts those moves. An extra card
(`retrieval._unasked`) is one that a retrieval put on the tray, and that neither that retrieval's list nor a later one wanted. Each job writes the cards
it went for into `service_job.detail` (`chosen`) before every move; a card that came with its very last move is held against its list again. So a card an
earlier list wanted stays, also when its name is corrected afterwards, and so does an extra card that the new list wants: it is `already_on_tray`. Where
the cards above it do not fit in scratch, or storage has no room, it stays and the job's `message` says so. While the tray is in doubt nothing is taken from it.
If a person empties the tray before that, the extra card goes out to no deck, or to the deck of a later list that wanted it (`jobs.deck_of`,
T-0425). Nobody is told: it is listed under "No deck" (`GET /decks/none`).

Three moves in a row refused with nobody asked end the job (`STALLS`): a pump that has failed would otherwise put every pocket in doubt.
After a cancel only steps 1 to 3 are made, and of step 2 only for a card that stepped aside (`jobs.TIDY`). Tests: `test_retrieve_job.py`.

**Recovery does not mark the feed tray.** The feed pile has no catalog, so a height mark on it could never be
cleared by a re-verify (review of T-0156). When recovery finds the feed pile at a height the cycle does not explain
(two cards came off it and fell away, say), it marks nothing there; the card that fell is `loose` and is handled as
such (T-0174). A jam in the feed tray's mouth still marks it, and `jam_cleared` clears that.

**The retrieved tray (T-0342, `Machine.look_at_tray`).** Delivering to it is a `transfer` (ICD-05 section 3.5). When it
comes out with delivered cards on it, the service writes down the height the pile had (`service_tray_look`) and, once it
is in again, looks at it before anything else uses it. A service start owes the same look, because the tray may have been
out meanwhile. The look has three ends:

1. **Empty**: every delivered card becomes a `checkout` row.
2. **As it was**: nothing changes.
3. **Anything else**: the `retrieved_tray_not_empty` item (ICD-04 2b), and `tray_answered` when the person answers.
   `took_all` looks again; `put_back` leaves the cards delivered. A look that a motion error cut short ends here too.

If the tray came out while a card was held over it (`TRAY_HELD`, T-0377), the look comes after that card is set down, because the
cup is not free before. The height written down is raised by the card as it is logged, so a card taken meanwhile still shows. A
tray that reads off by whole cards at that set-down is not marked suspect, provided the source lost just its one card: the look
asks the same question (`test_what_a_person_took_from_the_tray_while_a_card_was_held_over_it_is_asked_about_once`).

A height alone cannot tell these apart near the floor: a seating may move the tray's floor by 0.5 mm
`[assumed: TH-Y3]` and a card is 0.305 mm. So within 0.55 mm of the floor the cup tries to pick, three times as in any
pick. No card three times: empty. A card: set down again, and compared. Above that, or with a card there, "as it was" is a
reading from 0.15 mm (TH-H1) under the height it had to 1.1 mm over it (both seatings), or a card felt where one was
delivered. Two things follow:

- A tray put back untouched but **lower** is asked about without need. The answer is one tap.
- One card taken from a tray that now sits a card **higher** looks untouched, and stays in the catalog as delivered.

Whether the cup lets go of a bare tray floor when it lifts is contact physics the twin cannot show `[assumed]`; if the
floor came up as "a card", an emptied tray would be asked about, never checked out wrongly.

A person may open the tray again instead of answering: the question closes, and the next look compares with what was
delivered. They may also empty it while a retrieval runs: those cards were delivered, and `retrieve` goes on to put
scratch back, also when it is run again after the open tray stopped it
(`test_a_tray_emptied_in_the_middle_of_a_retrieval_still_gets_its_scratch_cards_home`).

**The reject tray (T-0382)** gets the same look, for the same reasons, with a row, an item (`reject_tray_not_empty`) and an answer
(`tray_answered(…, tray)`) of its own. Three things differ:

- **Empty** splits the cards by what is known of them (`Machine._taken`, ICD-05 3.5): a card with a printing or a name is checked out to no deck, so
  that intake finds its row again; one never read is written off (`remove`), because the card fed in again can only be a new one.
- **Its look comes before every cycle**, not only those to and from it: any card may end there (`unidentified`, `divert_to_reject`).
- **While the question is open only a cycle from the feed tray, or one planned to or from the reject tray, is refused** (`tray_unsettled`): the next
  card on the feed tray may be one the person took. A re-verify and other moves go on; a card that ends on the pile is counted into the height the next look compares with.

The limits are the retrieved tray's, and here they count a card twice: one card taken from a pile of three or more, on a tray that now sits half a
card or more higher, looks untouched (about one seating in three with TH-Y3's ± 0.5 mm evenly spread, for two cards one in seven, for
three one in 36 `[derived from assumed: lanes/app/findings/T-0382.md]`). A tray emptied altogether is always found empty
(`test_an_emptied_reject_tray_is_found_empty_wherever_it_sits`, `test_a_partly_emptied_reject_tray_asks_and_only_intake_waits`,
`test_an_emptied_reject_tray_leaves_the_catalog_and_every_card_comes_back_once`).

**A re-verify as a job** (`jobs._reverify`, T-0366), begun by the answer to a doubted pocket. `Machine.reverify` does a re-verify in one piece;
the runner asks for the same a card at a time (`reverify_begin`, `reverify_one`, `reverify_give_up`), so that a cancel, a tray and a cover are
met between two cards. It chooses the hold and the spare itself (`jobs.holds`): two empty pockets in state `ok`, scratch before
storage, and of each those on the pocket's own level first (T-0447). A tray
pulled out between two cards is waited for with the readings kept, because nothing moved. Every other stop in the emptying is rule 9: the
hold is doubted once the answer has come, and the job goes on from its readings on the same hold (section 6 item 6, T-0306). Where it cannot, it
begins again on what is left in the pocket with two other pockets, three times at most `[assumed: CHECK_STARTS]`, because each time may
cost one more doubted pocket. **A cover that comes off stops the emptying too** (`_pause_for_cover`): hands may have been in the hold. Its touch
tells a card added or taken; two swapped it cannot tell, so after `cards_touched` the readings are dropped, and after `nothing_moved` they
are kept. A check asked for the hold of a stopped one is the rest of that one (`jobs.checking`), so a hold is not matched
by itself while the readings that filled it are there. In the putting back every card is catalogued and both pockets
are trusted, so it goes on after any answer; it ends if one of the two comes into doubt. The cards of a doubted scratch pocket go to the storage
pocket each last left (`_came_from`), else where a new card would go, so scratch is empty again. That also brings the cards of a stopped
re-verify home, when its hold was a scratch pocket and is checked in turn. A cancel in the putting back leaves catalogued cards in the
hold; the tidy-up below brings them home from a scratch pocket. Tests: `test_reverify_job.py`.

**The tidy-up** (`jobs._tidy`, T-0384) is a job nobody asked for, so that no card stays in scratch for good. `Jobs.start_own` looks for it on
every turn of the machine's thread in `IDLE` and starts it once it could have started at any moment of the last 60 s `[assumed: QUIET_S]`; a job, a
tray, a cover, a question about a tray or a lost calibration starts that minute again. What it moves is read from the catalog
(`jobs.strays`), so it needs no note of how the cards got there: a cancel or restart in a re-verify's putting back, a retrieval cancelled while a
person was needed, stopped or cut in a dig, or a card set down for a count or a calibration.

- **Where a card goes: the storage pocket it last left** (`_home`, `_came_from`), else where a new card would go; with no such place it stays, and
  goes when there is one. That is a finished re-verify's own rule, so a check that was cut ends as one that was not. A retrieval sends a card in
  its way elsewhere (`retrieval._aside`) for a reason a tidy-up does not have: the pocket it came from holds the wanted card. The price: the
  same list asked for again after a tidy-up digs those cards once more, two pockets' worth at most.
- **A doubted scratch pocket** is left to its own check. **So are the hold and the spare of a stopped re-verify that can still go on**
  (`pickplace.resumable`), also when a person has said that the hold is right, as long as the pocket under check is doubted: a card moved would
  make that check begin afresh. That pocket's item is open meanwhile, so nothing is forgotten. Once both are said to be right the cards go home.
- **Cancelled or failed, it is not tried again** for the same pockets until another job has ended or the service has restarted (`Jobs._left`, in
  memory). It meets a jam, a tray or a cover as any job does.

Tests: `test_tidy_job.py`.

**The job runner** (`jobs.py`, T-0352) does this for the jobs a person starts. A job is one stretch of `Machine.job()`, and
between two of its steps the machine's thread takes answers and reads the switches. In any state but `IDLE`, and while parked for
"Add a column" or "Empty a column", the job waits; back in `IDLE` it plans again from the catalog. Three tries in a row that moved nothing and asked nobody end
it `[assumed: STALLS]`. **Stop now does not wait for the machine's thread**: `Machine.stop_now` sends the emergency stop from the
request's own thread, the command in flight or the next one is refused, and `settle_stop` then does the rest of `stop` on the machine's
thread. A stop therefore also counts when the cycle's last command had already run.

**A person's answers** (`attention.py`, T-0359) are looked at by the request and again on the machine's thread, where the methods of
section 5 to 8 and 12 run (`jam_cleared`, `loose_resolved`, `fault_cleared`, `cover_answered`, `tray_answered`, `column_answer`);
what the machine asks is `Machine.prompt`, set on entering `JAMMED`, `LOOSE` or `FAULT`. **Stop now wins over an answer that has not
begun**: every press is counted (`Machine.stops`), and an answer that came in before the last press is void, so the machine ends in
`FAULT` (`stopped`) with nothing restarted. A press while `fault_cleared` restarts the firmware, when there may be no firmware to
stop, is held too: the restarted firmware is not believed ready and nothing moves. **A pocket a person marks, or clears, is written by
the request itself** (`catalog_file.writing`), so it does not wait for a move and the next cycle goes by it.

**A column check that nobody asked for** (section 4, `IDLE` `check_columns`) is a job of its own when a job runner is there
(`Machine.own_check`, `Jobs.start_own`): the count ends in `IDLE` and the runner starts `check_columns` next, before any request.

## 9. What the soak shows

`soak_report.py` runs the same job as `simulation/twin/soak.py` (300 cards in, 15 pulled) through this machine on
the enclosed layout, then re-verifies every suspect pocket. Averages over 20 seeds. Fault rates are the twin's
`ASSUMED_RATES` (missed 2 %, double 1 %, jam 0.5 %), invented round numbers [assumed]. The table says what the logic
does at those rates, nothing about the real machine. [measured: T-0177 run, `python3 software/service/soak_report.py`;
the first three tables re-run by T-0291 (run R-20261214-1504, 20 seeds), its rows above the *T-0280's code* rows]

**T-0403** re-ran the first table only (run R-20261224-0856, 20 seeds). Its last row is new: with the second touch of rule 6
no pocket ends wrong at 0.05 mm noise. At 0.00 to 0.03 mm nothing is wrong either, before or after; the counts of faults
differ by the draw, because every added touch shifts the twin's random numbers.

**T-0291 moves three things in the first three tables.** A re-verify that stops now doubts its hold (section 6 item
5), and the soak's planner stand-in may re-verify onto any empty, trusted storage pocket, not only the scratch and
reserve pockets. At 0.05 mm noise "suspect after" falls from 0.25 to 0.00 and "wrong after" from 0.35 to 0.25 (the
runs that had no two empty pockets left now find them); in the third table "suspect after" rises from 0.15 to 0.50:
holds left with cards by a stopped job, doubted, that the stand-in could not re-verify because every storage pocket
holds cards. The extra re-verifies read about 0.15 more cards `none` a run, each a duplicate and a phantom missing card
(third table, 3.80 and 3.55 against 3.65 and 3.30), and settle about two more `name_only` cards a run (72.90 against
70.70). The doubles and misses at 0.05 mm count the extra cycles. Every other figure is unchanged to the digit.

| touch noise (mm, 1 sigma) | doubles | missed | jams | suspect before re-verify | wrong and unmarked before | suspect after | wrong after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.0 | 5.05 | 11.70 | 2.85 | 0.05 | 0.00 | 0.00 | 0.00 |
| 0.02 | 5.30 | 9.95 | 2.95 | 0.00 | 0.00 | 0.00 | 0.00 |
| 0.03 | 5.15 | 9.85 | 2.85 | 0.00 | 0.00 | 0.00 | 0.00 |
| 0.05 | 4.70 | 9.75 | 2.45 | 3.95 | 0.25 | 0.00 | 0.25 |
| *T-0280's code:* 0.05 | 4.65 | 9.70 | 2.45 | 3.95 | 0.25 | 0.25 | 0.35 |
| *T-0403's code:* 0.05 | 4.60 | 9.25 | 2.25 | 3.60 | 0.00 | 0.00 | 0.00 |

- Up to 0.03 mm the catalog ends exactly right in all 20 runs, and almost no pocket is ever suspect. The reference
  controller, which marks and carries on, ends the same job with 13.6 suspect pockets (finding T-0041).
- At 0.05 mm a noisy touch occasionally hides a real double (0.25 to 0.35 wrong pockets per run that nothing marked). No
  rule here can fix that: it is the measurement. `lanes/qa/thresholds.md` TH-H2 fails a head above 0.050 mm and
  passes 0.030 to 0.050 only if every touch is a three-sample touch (`TOUCH SAMPLES=3`) and the firmware accepts such a
  touch at that noise, which it does only after T-0137 (TH-H2 as restated by T-0113). The service sends no `SAMPLES` yet.
- The 0.05 mm row moved from the run on the layout before T-0092 (T-0059: 4.00 suspect, 0.35 wrong, 0.00 suspect after) for two
  reasons: the threshold is now TH-H1's 0.15 mm instead of half a card, 0.1525 mm (with the old figure the same
  enclosed run gives 3.80, 0.50 and 0.00), and the twin's random stream differs on another layout. The 0.25
  suspect after is the soak's own limit: in 2 of 20 runs its re-verify loop found no two empty, trusted pockets left.
- T-0105 moved every row again (T-0092's 0.05 mm row read 4.60, 0.60, 0.25, 0.60): the second touch is now sent with
  the head down instead of after a `LIFT`, so it no longer travels back up and draws the twin's faults a second time,
  and the twin's random stream shifts with it. Fault counts move by about a card either way at every noise level, so
  read the change as the stream's, not as a better machine; the conclusions above hold on both runs.
- T-0174 moved every row once more (T-0105's read 5.40/11.60/2.70, 5.05/9.35/2.95, 5.30/9.40/2.80 and, at 0.05 mm,
  5.20/9.10/2.55 with 3.85 suspect, 0.35 wrong, 0.10 suspect after): the soak's 15 pulls now take a different number
  of moves after a double (the retrieve job re-reads the catalog), so the twin's random stream shifts again. Same
  reading: the stream's, not a better machine.
- T-0177 renumbered the pockets by column and moved only the 0.05 mm row (T-0174's read 9.45 missed, 0.00 suspect
  after, 0.25 wrong after): the same pockets in the same places, but the re-verify loop and the soak take pockets in
  id order, so at that noise they are visited in another order. The three rows up to 0.03 mm are unchanged to the digit.

**The review queue (T-0085).** The same soak at 0.03 mm, with an ICD-06 stand-in at the station answering `name_only`
and `none` at two sets of rates on its own random stream (the twin's faults draw as above). Its `name_only` best guess
is the true printing, so the storage check still compares printings. Queue counted once filing ends; 20 seeds.
[measured: T-0085 run, `python3 software/service/soak_report.py`, second table]

| ICD-06 at the station | name_only | none | cards filed | queued name_only per 100 | queued none per 100 | review queue per 100 | name_only filed to the reject tray | suspect after | storage pockets wrong after |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CI on scans | 50.4% | 1.1% | 300.0 | 50.6 | 1.0 | 51.6 | 0 | 0.00 | 0.00 |
| qa targets | 25.0% | 2.0% | 299.9 | 25.4 | 2.0 | 27.3 | 0 | 0.00 | 0.00 |

- Rates: CI on scans is 605 and 13 of 1,200 `[measured: CI, lanes/qa/thresholds.md TH-R2a, TH-R2b; finding T-0073]`;
  qa targets are TH-R2b's 25 % and TH-R2a's 2 % `[assumed: lanes/qa/thresholds.md]`.
- **About 52 cards in 100 are queued at today's recognition, 27 at qa's targets** `[computed from the rates above]`,
  as T-0035 predicted. Every `name_only` card is in storage, none on the reject tray. At qa's 12.6 min of picking per
  100 cards at 50 % (TH-R2b), the queue is time spent later in the app; the cards are findable by name meanwhile.
- "Storage pockets wrong after" leaves out the trays: a `none` card sits on the reject tray with no identity, which
  the catalog-against-twin check counts as a difference although the queue lists it (reported, not wrong).

**A wrong best guess (T-0193).** The same soak at 0.03 mm and CI's rates, with a share of the `name_only` answers
putting another printing first and the true one second `[assumed: no measurement of how often recognition's best
guess is right; T-0073 measured only that the true printing is in the list]`. After the retrievals and the doubt
clearing above, a person takes the retrieved cards and feeds them back (returns), every storage pocket holding cards is
re-verified (an audit), and any doubt that leaves is cleared again, so every card is read a second time, at the
station's same rates. 20 seeds. "Phantom missing": rows of ICD-05's `missing` beyond the cards the twin really lost;
"duplicates": catalogued cards beyond the physical cards that have left the feed tray. "Wrong by candidates" compares
each storage pocket card for card, a card counting as right when the true printing is any of its `card_option`
printings. [measured: T-0291 run R-20261214-1504 (first three rows), T-0280 run R-20261213-1537, `python3 software/service/soak_report.py wrong`; the T-0241 rows from
its run R-20261213-0720; the "before T-0193" rows from the T-0193 run with `main`'s `pickplace.py` at 9a25348]

| wrong best guess (share of name_only) | cards | name_only with a wrong best guess | phantom missing | duplicates | open checkouts | none on the reject tray | settled by an exact re-read | suspect after | storage pockets wrong by candidates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0% | 303.80 | 0.00 | 3.55 | 3.80 | 0.30 | 6.10 | 72.90 | 0.50 | 0.10 |
| 50% | 303.80 | 75.05 | 3.55 | 3.80 | 0.30 | 6.10 | 72.90 | 0.50 | 0.10 |
| 100% | 303.80 | 152.00 | 3.55 | 3.80 | 0.30 | 6.10 | 72.95 | 0.50 | 0.10 |
| *T-0280's code:* 0% | 303.65 | 0.00 | 3.30 | 3.65 | 0.30 | 5.95 | 70.70 | 0.15 | 0.10 |
| *T-0280's code:* 50% | 303.65 | 75.10 | 3.30 | 3.65 | 0.30 | 5.95 | 70.70 | 0.15 | 0.10 |
| *T-0280's code:* 100% | 303.65 | 151.95 | 3.30 | 3.65 | 0.30 | 5.95 | 70.70 | 0.15 | 0.10 |
| *T-0241's code:* 0% | 303.65 | 0.00 | 3.30 | 3.65 | 0.30 | 5.95 | 72.65 | 0.15 | 0.10 |
| *T-0241's code:* 50% | 303.65 | 75.10 | 3.30 | 3.65 | 0.30 | 5.95 | 72.85 | 0.15 | 0.10 |
| *T-0241's code:* 100% | 303.65 | 151.95 | 3.30 | 3.65 | 0.30 | 5.95 | 71.90 | 0.15 | 0.10 |
| *T-0193's code:* 0% | 303.65 | 0.00 | 3.25 | 3.65 | 0.30 | 5.95 | 73.60 | 0.15 | 0.10 |
| *T-0193's code:* 50% | 303.65 | 75.10 | 3.25 | 3.65 | 0.30 | 5.95 | 73.55 | 0.15 | 0.10 |
| *T-0193's code:* 100% | 303.65 | 151.95 | 3.25 | 3.65 | 0.30 | 5.95 | 72.50 | 0.15 | 0.10 |
| *before T-0193:* 0% | 303.65 | 0.00 | 3.25 | 3.65 | 0.30 | 5.95 | 3.80 | 0.15 | 0.10 |
| *before:* 50% | 338.20 | 75.05 | 35.85 | 38.20 | 2.15 | 5.95 | 1.95 | 0.15 | 0.15 |
| *before:* 100% | 376.25 | 151.90 | 71.85 | 76.25 | 4.10 | 5.95 | 0.00 | 0.15 | 0.20 |

- **A wrong best guess no longer costs anything in the catalog**: the rows are the same at 0, 50 and 100 %. Before,
  about one phantom missing card and one duplicate per two wrong-guessed cards (35.85 and 38.20 per run at 50 %),
  since each was matched by its best guess only. `test_soak_with_wrong_best_guesses_catalogues_twice_only_cards_read_as_none`
  runs four seeds at 50 % and fails on the old matching.
- What is left at every rate is the station reading a card `none` the second time (5.95 per run on the reject tray
  across the whole job, about 1.1 % of some 600 reads): a re-verified card read `none` is a new card on the reject
  tray and its row ends `missing` (3.25), a returned one leaves its checkout open (0.30). A person resolves both in
  the review queue (section 6). Duplicates exceed the two by 0.10 per run, and 0.10 storage pockets are wrong, in the
  2 of 20 runs whose last re-verify could not find two empty, trusted pockets (suspect after 0.15): the soak's own
  limit, as in the first table, and marked, not silent.
- "Settled by an exact re-read": about 74 `name_only` cards per run read `exact` the second time and leave the review
  queue on the spot (judgment call, finding T-0193). Before, only the few found or returned at intake were rewritten.
- The first two tables are unchanged to the digit: the stand-in draws its wrong guesses on a third random stream.
- **Exact cards first (T-0241, section 6) changes the third table a little**: about one `name_only` card per run is
  no longer settled (72.65 against 73.60 at 0 %), because its exact reading went to an exact copy of the same printing
  instead; the card stays in the review queue for a person, which costs a click and is never wrong. One run in 20 that
  had a duplicate with no row left behind for it now leaves that row `missing` (phantom missing 3.30 against 3.25,
  duplicates unchanged): the duplicate is no longer silent.
- **Matching at the floor (T-0280, section 6) settles about two cards a run fewer** (70.70 against 72.65 at 0 %), the
  same at every rate now: a re-verify that stops before its floor (about one a run in this soak, a jam or a fault)
  settles nothing, and in about 0.4 a run nothing but the ranks tells two cards apart [measured: T-0280 run, 5 seeds at
  0 %, counting stopped re-verifies and undecided settles]. Each is a card left in the review queue; the one card in flight at the stop can be a wrong one (section 6 item 5).
  Every other column is unchanged to the digit.

**A wrong best guess that is a printing in the wall (T-0241, T-0280).** In the third table the other printing
("-other") never exists, so an exact copy of the wrong guess is never lost or out when the card comes back. Here it
does: the two printings of a name are both in the wall (`soak(physical=True)`: p0 with p1, p2 with p3, ...), so a
wrong best guess is a printing other cards really are. Same soak, 20 seeds; the wrong-guess column counts readings, not
cards. **"Wrong settles"** (T-0280, `test_pickplace.wrong_settles`): settles whose printing is not the twin's printing
of the physical card that catalog card was made for (`record_creation` reads it when the card row is created).
[measured: T-0280 run R-20261213-1537, `python3 software/service/soak_report.py physical`; the T-0241 rows with T-0241's
`pickplace.py` (`main` at 1dea280) and this run's measure; wrong-guess rates [assumed]]

| wrong best guess (share of name_only), printings in the wall | cards | name_only readings with a wrong best guess | phantom missing | duplicates | open checkouts | none on the reject tray | settled by an exact re-read | wrong settles | suspect after | storage pockets wrong by candidates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0% | 303.65 | 0.00 | 3.30 | 3.65 | 0.30 | 5.95 | 70.60 | 0.00 | 0.15 | 0.10 |
| 50% | 304.25 | 148.20 | 3.90 | 4.25 | 0.30 | 5.95 | 70.25 | **0.00** | 0.15 | 0.15 |
| 100% | 304.45 | 296.95 | 4.10 | 4.45 | 0.30 | 5.95 | 70.25 | **0.00** | 0.15 | 0.25 |
| *T-0241's code:* 0% | 303.65 | 0.00 | 3.30 | 3.65 | 0.30 | 5.95 | 72.65 | 0.00 | 0.15 | 0.10 |
| *T-0241's code:* 50% | 304.25 | 148.20 | 3.90 | 4.25 | 0.30 | 5.95 | 72.55 | 1.15 | 0.15 | 1.30 |
| *T-0241's code:* 100% | 304.45 | 296.95 | 4.10 | 4.45 | 0.30 | 5.95 | 71.70 | 3.15 | 0.15 | 1.85 |

**T-0291: 40 seeds, this code against T-0280's.** [measured: T-0291 run R-20261214-1504, `python3
software/service/soak_report.py physical --seeds 40`, on this branch and on `main` at 46b6d7e; wrong-guess rates
[assumed]]

| wrong best guess (share of name_only), printings in the wall | cards | name_only readings with a wrong best guess | phantom missing | duplicates | open checkouts | none on the reject tray | settled by an exact re-read | wrong settles | suspect after | storage pockets wrong by candidates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0% | 304.18 | 0.00 | 3.90 | 4.17 | 0.35 | 6.55 | 71.60 | 0.00 | 0.57 | 0.10 |
| 50% | 304.77 | 154.07 | 4.50 | 4.78 | 0.35 | 6.55 | 70.20 | 0.03 | 0.57 | 0.15 |
| 100% | 304.95 | 309.95 | 4.67 | 4.95 | 0.35 | 6.55 | 69.62 | 0.03 | 0.57 | 0.17 |
| *T-0280's code:* 0% | 303.62 | 0.00 | 3.23 | 3.62 | 0.35 | 6.00 | 67.22 | 0.00 | 0.17 | 0.12 |
| *T-0280's code:* 50% | 304.05 | 146.07 | 3.65 | 4.05 | 0.35 | 6.00 | 67.03 | 0.03 | 0.17 | 0.17 |
| *T-0280's code:* 100% | 304.32 | 294.90 | 3.92 | 4.33 | 0.35 | 6.00 | 66.95 | 0.00 | 0.17 | 0.20 |

**T-0306: the same 40 seeds, a stopped re-verify going on, against `main` at 51c2bb3b.** [simulated: T-0306 run R-20261226-0350, `python3
software/service/soak_report.py physical --seeds 40 --strict`; wrong-guess rates [assumed]] CI runs it on every change of the service (`service`,
job `soak`) and fails on one wrong settle or one card catalogued twice in silence. The rows of `main` differ from T-0291's above because the
service changed in between.

| wrong best guess (share of name_only), printings in the wall | cards | name_only readings with a wrong best guess | phantom missing | duplicates | open checkouts | none on the reject tray | settled by an exact re-read | wrong settles | suspect after | storage pockets wrong by candidates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0% | 304.40 | 0.00 | 4.05 | 4.40 | 0.35 | 6.42 | 74.75 | **0.00** | **0.00** | 0.07 |
| 50% | 305.23 | 155.60 | 4.88 | 5.22 | 0.35 | 6.42 | 73.33 | **0.00** | **0.00** | 0.07 |
| 100% | 305.32 | 313.38 | 4.97 | 5.33 | 0.35 | 6.42 | 72.50 | **0.00** | **0.00** | 0.07 |
| *`main`:* 0% | 304.18 | 0.00 | 3.95 | 4.17 | 0.35 | 6.22 | 68.60 | 0.00 | 0.85 | 0.17 |
| *`main`:* 50% | 304.77 | 151.53 | 4.55 | 4.78 | 0.35 | 6.22 | 67.28 | 0.05 | 0.85 | 0.25 |
| *`main`:* 100% | 304.90 | 305.07 | 4.67 | 4.90 | 0.35 | 6.22 | 66.62 | 0.07 | 0.85 | 0.20 |

- **`main`'s wrong settles are five: seeds 11 and 28 at 50 %, 9, 11 and 28 at 100 %.** Seed 11 at 50 % was traced: the two cards of a double
  taken in the order they were read (section 6, item 2). That is closed by itself; the other four are gone with both changes and were not
  traced one by one.
- **The doubted pockets that T-0291 cost are gone** (0.85 a run to none), and with them about half the wrong storage pockets. More
  re-verifies reach their floor, so more cards are read again: about six more settle, 0.2 more are read `none` and 0.2 to 0.4 more are catalogued
  twice a run, each with a row that is `missing` or checked out (the bullets below); why the last is more than the `none` was not traced.

**T-0499: the same 40 seeds with an unread card's place kept and a check's new cards always in the floor's match, against `main` at 0a78cf01.**
[simulated: T-0499 run R-20261229-1344, the same command on both; wrong-guess rates [assumed]]

| wrong best guess (share of name_only), printings in the wall | cards | name_only readings with a wrong best guess | phantom missing | duplicates | open checkouts | none on the reject tray | settled by an exact re-read | wrong settles | suspect after | storage pockets wrong by candidates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0% | 304.40 | 0.00 | 4.05 | 4.40 | 0.35 | 6.47 | 75.67 | **0.00** | 0.00 | 0.05 |
| 50% | 305.35 | 155.47 | 4.05 | 4.40 | 0.35 | 6.47 | 74.67 | **0.00** | 0.00 | 0.05 |
| 100% | 305.57 | 313.32 | 4.05 | 4.40 | 0.35 | 6.47 | 73.72 | **0.00** | 0.00 | 0.05 |
| *`main`:* 0% | 304.40 | 0.00 | 4.05 | 4.40 | 0.35 | 6.47 | 74.80 | 0.00 | 0.00 | 0.07 |
| *`main`:* 50% | 305.35 | 155.47 | 5.00 | 5.35 | 0.35 | 6.47 | 73.17 | 0.00 | 0.00 | 0.07 |
| *`main`:* 100% | 305.55 | 313.32 | 5.20 | 5.55 | 0.35 | 6.47 | 72.38 | 0.00 | 0.00 | 0.07 |

- **A wrong best guess that is in the wall no longer makes a card twice**: the phantom missing and the duplicates are those of the 0 % row at every rate. The new
  card is made, and removed at the floor (the "cards" column counts removed rows too). At 50 % every one of the 176 second rows in 40 runs is a
  card the camera could not read; on `main` 38 of 214 were not.
- **About one card a run more settles** (0.9 to 1.5): a pocket with an unread card in it counts as read when that card's place is known.

**T-0532: the same 40 seeds with the one unread card's row given back at the floor, against `main` at d1674bc6.** [simulated: T-0532 run
R-20261230-2222, `python3 software/service/soak_report.py physical --seeds 40 --strict` on both; wrong-guess rates and the share read as `none` [assumed]]

| wrong best guess (share of name_only), printings in the wall | cards | name_only readings with a wrong best guess | phantom missing | duplicates | open checkouts | none on the reject tray | settled by an exact re-read | wrong settles | suspect after | storage pockets wrong by candidates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0% | 304.40 | 0.00 | 0.90 | 1.25 | 0.35 | 3.33 | 76.05 | **0.00** | 0.00 | 0.05 |
| 50% | 305.35 | 155.47 | 0.90 | 1.25 | 0.35 | 3.33 | 75.05 | **0.00** | 0.00 | 0.05 |
| 100% | 305.57 | 313.32 | 0.90 | 1.25 | 0.35 | 3.33 | 74.10 | **0.00** | 0.00 | 0.05 |
| *`main`:* 0% | 304.40 | 0.00 | 4.05 | 4.40 | 0.35 | 6.47 | 75.67 | 0.00 | 0.00 | 0.05 |
| *`main`:* 50% | 305.35 | 155.47 | 4.05 | 4.40 | 0.35 | 6.47 | 74.67 | 0.00 | 0.00 | 0.05 |
| *`main`:* 100% | 305.57 | 313.32 | 4.05 | 4.40 | 0.35 | 6.47 | 73.72 | 0.00 | 0.00 | 0.05 |

Cards left over at a floor that read a card as `none`, a run, the same at every rate (the report's second table, `test_pickplace.count_unread`):

| | one, at the place of the only `none` | that, but a card more or fewer was read | one, the `none` at another place | several cards or several `none` |
| --- | --- | --- | --- | --- |
| *`main`* | 3.12 | 0.00 | 0.03 | 0.47 |
| this code | 3.15 | 0.00 | 0.03 | 0.40 |

- **Three of four phantom missing cards were of the first kind** (3.12 of 4.05), and every one of those, 125 in 40 runs, was the card it was taken
  for. They have one row now. What is left is mostly two unread cards in one pocket (0.40 a run); where the other 0.5 come from was not traced.
- **The soak has no strays put exactly in the place of a card taken unseen**, so 125 of 125 says nothing about that case (section 6).
- **A wrong settle came up on the way, at 50 % in seed 27, and is closed.** A lost card that no longer was lost made a pocket count as wholly read, and
  the match then settled a card by an `exact` card's first claim. It fails on `main` too, in a pocket of three cards; section 6, step 4 has the rule. The rule
  costs one settle in 40 runs at 50 %, that one.

*About T-0291's table:*

- **One wrong settle is left at 50 % and the same one at 100 %, seed 6; it is right by the card at its place.** A
  re-verify of pocket 13 stopped (a jam) after placing its cards on scratch pocket 8 card by card. There the reading of
  a physical `p72` card (made into card 181, filed `name_only` with `p73` first) took card 283's row (truly `p73`,
  filed `p72` first: score 0 against 1), and card 181 later went `missing`. Pocket 8 was doubted (`reverify_stopped`),
  and its own re-verify read `p72` exact exactly where card 283's row lies, with every card of the pocket read and the
  ranks agreeing: it settled card 283 as `p72`. The physical card at that place is a `p72`, so the catalog is right
  about the pocket; what is wrong is which row it is (card 283 was made for the `p73` card, which is elsewhere and whose
  row, card 181, says `p73` first and is missing). By the judge T-0280 chose (the printing of the card the row was made
  for) it is wrong; by the printing of the card at the settle's place it is right. On T-0280's code the same row lies
  in pocket 8 unchecked and unsettled. **Closed by T-0306**: the stopped job's readings are kept and the next job matches every card it placed.
- **T-0280's 0.03 at 50 % is seed 38**, the defect of section 6 item 5: a jam on a re-verify's card in flight; gone.
  Writing the tests found three more ways T-0280's floor settled wrongly, none of them in these 40 seeds on its own
  code but each reachable: a pair filed rightly and put back swapped, the top card taken by hand, and (seed 37 at 100 %
  on this branch before the last fix) a lost `name_only` card whose lost partner was not read. Section 6 items 1 and 4.
- **The price is doubted pockets**: suspect after 0.57 a run against 0.17, each a stopped job's hold with cards on it
  that the stand-in could not re-verify (every storage pocket holds cards by then; the reserve went to earlier holds).
  Marked, not silent: before, those cards lay on a trusted scratch pocket in an order nobody checked. The extra
  re-verifies read about 0.55 more cards `none` a run (6.55 against 6.00), and each is a duplicate and a phantom missing
  card, and they settle about four more cards a run.
- **Wrong storage pockets: 0.10 / 0.15 / 0.17 a run (T-0280's code 0.12 / 0.17 / 0.20).** At 0 % they are four
  pockets in 40 runs: three left suspect because the stand-in found no two empty pockets to re-verify them onto (seeds
  7, 10, 36), and one trusted with a single wrong card (seed 27) [measured: this run, per-seed traces]. The three more
  at 100 % (seeds 6, 16, 37) are one mechanism: a `name_only` reading whose wrong best guess is an `exact` card the
  pocket is believed to hold, when that card is not there (lost, or carried off by a stopped job's card-by-card
  placement in seed 6). A `name_only` reading may be an `exact` card (the camera can read a catalogued card less
  well the second time), and the card is in the pocket by the catalog, so it is the cheapest match; the reading's own
  row stays where it is, often missing. Nothing among the pocket's readings says the `exact` card is gone; the pocket
  ends trusted with one row of the wrong printing, silent. The two more at 50 % were not traced one by one. Closing
  it belongs with the proposal of T-0280 to take every reading's own row into the match (a `name_only` reading's row
  that is missing, rather than an exact card of its wrong guess).
- *(T-0280, 20 seeds; seed 38 is closed by T-0291 above.)* **No settle is wrong on these 20 seeds, at any rate; over seeds 0 to 39 at 50 % one is** (seed 38: 0.03 a run
  `[reviewer's measurement, review of T-0280, with this file's own counter]`): a re-verify stopped by a jam settles
  its card in flight card by card (section 6 item 5, T-0291). On T-0241's code 1.15 settles a run were wrong at 50 % and 3.15 at
  100 %: silent, since a settled card leaves the review queue. (This section said "nothing is settled wrongly" until
  T-0280; it was false, as T-0241's review measured.) The first cause was the card-by-card order (section 6, "Matched
  as a whole at the floor"): matched as a whole by score alone it fell to 0.95 at 50 %. The rest were cases the ranks
  cannot decide: two `name_only` partners in one pocket, each filed with the other's printing first, and two lost
  `name_only` cards with the same candidates found together. The stack's order decides the first, nothing decides the
  second, and a settle now waits for a decision [measured: T-0280 run, per-seed traces of seeds 0 and 4 at 50 %].
  Settling only when every other match is impossible (before the stack's order was a cost) settled 62.90 a run at 0 %
  and had no wrong settle in seeds 0 to 5 at 50 % [measured: T-0280 run; its 50 % row was not run to 20 seeds].
- **Wrong storage pockets fall from 1.30 to 0.15 a run at 50 %** (1.85 to 0.25 at 100 %): the floor puts each card
  under the reading that is it, where card by card a `name_only` reading's wrong guess put it under another's.
- *(Closed by T-0499, its table above.)* What T-0280 left: about 0.6 duplicates and 0.6 phantom missing cards a run at 50 % beyond the 0 % row (0.8 at
  100 %). The catalog held one card twice, once as a new card and once `missing`: an `exact` reading in a re-verify had matched no card in its
  step order, because another reading had its row, and became a new card (step 4), which the floor's match then left alone.
- At 0 % the rows are those of the third table except the settles: no wrong guess, so nothing for the floor to move.
  `test_soak_with_wrong_best_guesses_that_are_printings_in_the_wall_keeps_the_ledger` now also asserts `settles > 0`
  and no wrong settle on four seeds at 50 %; seed 3 fails on T-0241's code.

**A person's answers, and a camera that repeats its mistakes (T-0451).** The fourth table's soak at 50 % wrong best guesses, with one sure reading in
ten naming the other printing too. Once filing ends a person names a share of the stored cards that were misread or not read surely, and the
camera says of a card it saw before what it said the last time, always or 8 times in 10. Then every card is read again, as above. All
these rates are [assumed]. Averages a run over 40 seeds. "Listed where another lies": an answered card that the catalog has at the place of a card of
another printing, in silence. "A second row": cards in the machine whose first row is `missing` or checked out. Both are counted by cause
(`test_pickplace.judge_answers`), and one with no known cause is wrong.
[simulated: T-0451 run R-20261228-1213, `python3 software/service/soak_report.py answers --seeds 40 --strict`; the last four rows with
`pickplace.py` at d12ef113] CI runs it on every change of the service (`service`, job `soak (answers)`) and fails on one undone
answer, one case with no known cause, or a trusted pocket with another number of cards than the catalog has.

| answered by a person | camera repeats itself | cards answered | answers undone | answered card listed where another lies | cards with a second row | cause: read as none | cause: read in a new way | cause: out with another | cause: check never gone on with | wrong for no known reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50% | 100% | 85.83 | **0.00** | 0.05 | 0.60 | 0.60 | 0.00 | 0.00 | 0.05 | **0.00** |
| 100% | 100% | 169.82 | **0.00** | 0.05 | 0.60 | 0.60 | 0.00 | 0.00 | 0.05 | **0.00** |
| 50% | 80% | 85.83 | **0.00** | 0.17 | 2.83 | 0.68 | 2.33 | 0.00 | 0.00 | **0.00** |
| 100% | 80% | 169.82 | **0.00** | 0.12 | 2.10 | 0.68 | 1.55 | 0.00 | 0.00 | **0.00** |
| *T-0499's code:* 50% | 80% | 85.83 | 0.00 | 0.17 | 3.60 | 1.45 | 2.33 | 0.00 | 0.00 | 0.00 |
| *T-0499's code:* 100% | 80% | 169.82 | 0.00 | 0.12 | 2.88 | 1.45 | 1.55 | 0.00 | 0.00 | 0.00 |
| *T-0451's code:* 100% | 80% | 169.82 | 0.00 | 0.23 | 2.88 | 1.45 | 1.55 | 0.00 | 0.00 | 0.10 |
| *before T-0451:* 50% | 100% | 85.83 | 0.00 | 0.50 | 0.62 | 0.60 | 0.00 | 0.00 | 0.05 | 0.48 |
| *before T-0451:* 100% | 100% | 169.82 | 0.00 | 2.05 | 0.62 | 0.60 | 0.00 | 0.00 | 0.05 | 2.03 |
| *before T-0451:* 50% | 80% | 85.83 | 0.00 | 0.80 | 3.65 | 1.45 | 2.38 | 0.00 | 0.00 | 0.68 |
| *before T-0451:* 100% | 80% | 169.82 | 0.00 | 1.75 | 2.90 | 1.45 | 1.70 | 0.00 | 0.00 | 1.51 |

The first four rows are this code [simulated: T-0532 run R-20261230-2222, 40 seeds]: with T-0532 an unread card seldom has a second row; the two rows at 100 % repeated are
T-0499's to the digit, because there a card that was read once is never `none` later. T-0499's rows are its run R-20261229-1344. T-0451's other three rows are the same to the digit. T-0451 counted two more causes,
*row lent at the floor* and *beside a card read as none*. T-0499 closed both, so a case of either is wrong now; in the older rows they are added to the last column.

- **No answer is undone, and an answered card that kept its place is found there again**, but for the causes in the table. Before T-0451 two answered cards of one pocket that were each
  other's old misreading traded places in silence (2.05 cards a run with every card answered). Section 6 says what changed.
- **What is left, by cause.** A photograph nothing can be read from, or a new mistake: section 6's ambiguous cases, and all of the second
  rows. *Check never gone on with*: a re-verify stopped, and its hold was checked by itself, so the order it had put the cards in, one reading at a
  time, was taken for the pocket's. *Out with another* did not occur.
- **Closed by T-0499**: a reading of `none` was not kept with the others, so the places of the cards below it were one off (4 cards in 40 runs at 100 % and
  80 %, now none); and a card whose row a `name_only` reading had taken made a new one, which the floor left alone. That one needs no corrected
  card: it is counted in T-0499's table above.
- **Two wrong results had nothing to do with corrections**: a re-verify whose hold was a storage pocket took a row out of that hold for the second card of a double, and
  one card stayed behind in a trusted pocket (seed 1 at 80 %, with and without answers); and a card carried back from scratch by a double became a new
  card. Both are closed (section 6, item 2). With them the fourth table has 0.02 to 0.03 fewer second rows a run than `main` (0 %: 4.40 duplicates against 4.42;
  50 %: 5.35 against 5.38; 100 %: 5.55 against 5.58; 40 seeds) and no wrong settle, as before. The soak's new arguments alone change no table.

## 10. Limits

- Every number is [assumed] except the card thickness. Thresholds belong to T-0020; rates and noise to B-002.
- Whether a touch with a card on the cup can tell one card from two is contact physics (the bellows may compress).
  Rules 2 and 6 depend on it. B-002 measures it (finding T-0041 asked for this).
- Every row of section 4 is exercised against the twin since T-0092, which added the photo station, the tray
  switches, power loss and a card that stays on the cup at a blocked mouth (T-0063). The twin is still not
  evidence for contact physics: whether a blocked mouth really leaves the card on the cup is B-002's question.
- The "specified but not in the model" table of section 4 still holds: the model runs one command at a time.
- `TOUCH EXPECT=` is not sent (section 1). When it is (after T-0137 and T-0140), a "No trigger" under `EXPECT` means
  `HOME` and touch again without it, and only a second one means `FAULT`; `switch_failed` then gains that condition.
- What `motion.Link` wraps (T-0149, T-0156), and the cause each ends in. Any exception that is not the firmware's
  answer (`MotionError`), a bug in the client included, counts; `asyncio.CancelledError` counts too (`cancelled`).

  | Read or command | Served by | Cause |
  | --- | --- | --- |
  | Every ICD-03 section 1 command (`twin.COMMANDS`) | Moonraker | `link_lost` |
  | `homed` (`toolhead.homed_axes`), `last_probe_z` (`_CC.touch_z`) | Moonraker (ICD-03 section 2) | `link_lost` |
  | `vacuum_ok` | the Pi's I2C bus (ICD-03 section 2, ICD-02 section 3) | `sensor_failed` |
  | `tray_seated` | the Pi's GPIO (ICD-02) | `sensor_failed` |
  | `visible_printing` (the twin's stand-in), `station.Station.capture` and `identify` | the camera (ICD-06) | `sensor_failed` |
  | `state` and `shutdown_message` (`/printer/info` `state`, `state_message`), `firmware_restart`, `restart`, `emergency_stop` | Moonraker (ICD-03 sections 2 and 3 c; T-0184, T-0349) | `link_lost` |
  | `wall_columns` (`_CC.wall_columns`) | Moonraker (ICD-03 section 2; T-0235) | `link_lost` |
  | `cover_open` (`gcode_button cover_loop`) | Moonraker (ICD-03 section 2; T-0298) | `link_lost` |

  Not wrapped: `KeyboardInterrupt` and `SystemExit` (the process is ending; the journal makes the restart safe),
  and exceptions from the service's own code and the catalog database, which are bugs, not the machine.
- A restart does not know it was in `FAULT` (no journal phase for it, a judgment call in finding T-0141): a person who
  restarts the service is taken to want it to carry on. No recovery move starts while a cover is off (section 12, T-0298),
  which is what keeps a restart from moving the machine with a person's hand inside.
- The floor table is the drawings' until the calibration job (T-0226) measures each floor (ICD-05 3.11); a floor that is off moves
  every height in that pocket alike, so touch-against-touch comparisons are unaffected and only the empty-floor
  (`floor`) class and the never-touched estimate (count × t) see it.
- Three states of the world are indistinguishable by height and are treated alike: a double pick, a card someone
  added by hand, and a pocket that was already one card off.

## 11. The wall's columns (ADR-0027, T-0170)

The wall grows one column at a time (O-5). Pocket ids are by column (ICD-01 section 2, ICD-05 3.2), so a new column
takes the next twelve ids and nothing filed is renumbered. `wall.py` beside this file keeps the columns in the catalog
(ICD-05 3.10); the state `WALL` above does the moving. Each row of ADR-0027 section 6's events table:

| ADR-0027 event | The service | Checked by |
| --- | --- | --- |
| The first count of a new machine, whose catalog holds the starter's two columns and has never moved a card (T-0407) | `WALL` → `IDLE`; the columns counted beyond them get their pocket rows, `present` and `ready` like the first two: nothing is reported added or missing. No job moves a card until the wall is calibrated ("Never calibrated" below) | `test_a_new_catalog_is_made_with_the_columns_the_machine_counted` (`test_moonraker.py`) |
| Count equals the catalog's | `WALL` → `IDLE`; nothing written after the first start | `test_start_up_counts_the_columns_and_carries_on_when_they_match` |
| One or more columns more | New pocket rows, column `uncalibrated` (no cycle touches it), heights forgotten; `check_columns` calibrates it and the third pocket column before it, touches each pocket for a bare floor, then the column is `ready`. A pocket that is not bare is `suspect` (`wall_changed`) and the app asks. Capacity rises by 12 pockets, 1,200 cards `[derived from assumed: 100 a pocket]` | `test_adding_a_column_keeps_every_filed_card_at_its_id`, `test_a_new_column_that_is_not_bare_leaves_that_pocket_suspect`, `test_until_a_new_column_is_checked_nothing_is_filed_there` |
| Fewer columns | The last columns `absent`; their cards stay in `placement` as not connected and are refused to every cycle. Put back: `uncalibrated`, then checked against their cards. A middle column possible (four to three): every pocket that may have shifted `suspect` (`wall_changed`) and the app asks which; the answer moves the catalog (`column_shift`) and a touch settles the rest. Gone for good: `column_gone` corrections, the cards `missing` | `test_a_column_taken_off_keeps_its_cards_as_not_connected_and_takes_them_back`, `test_a_middle_column_taken_is_asked_for_and_the_catalog_follows`, `test_a_column_gone_for_good_makes_its_cards_missing_and_its_place_new_again` |
| The user wants to take a column away ("Empty a column") | `empty_column`: every card of the column is transferred, top first, to free pockets in the other ready columns that are neither suspect nor unusable, nearest the tower first (the reference choice; the planner owns the real one); refused `wall_full` before anything moves if they do not fit. Then the retriever parks and holds, and the column comes off with nothing in it (`take_column_off`; the rest is below) | `test_a_column_emptied_by_the_service_comes_off_with_nothing_in_it` |
| Count above four, or a bad remainder | `WALL` → `FAULT` (`wall_count`) with a plain message; `fault_cleared` counts again | `test_a_wall_that_cannot_be_counted_ends_in_fault_until_it_can` |

- **Never calibrated** (T-0426, `wall.never_calibrated`). `ready` means counted and in use, not measured: a new machine has no offset on record, and would file by
  the drawing's positions. So `jobs.refusal` refuses every job that moves cards, the camera's calibration among them, as `wall_uncalibrated` while a pocket of
  a `ready` column has no offset in the calibration record (ICD-05 3.11). The wall's calibration, whole or one bin, and the changes and checks of columns are
  not refused. The service does not start the first calibration by itself, unlike one that was lost (section 15): the trays have to be empty, and only a
  person knows that. The refusal is the job's, not the cycle's: `Machine` driven without `jobs.py` (tests, `sim e2e`'s own cycles) does not ask.
  The twin of `serve.py --hardware twin` and of `sim e2e` starts with an offset of 0 for every pocket in its firmware, as a machine calibrated at set-up, and
  the service takes them into the record at the first count (`_restore_calibration`). Tests: `test_moonraker.py`, "a wall that was never calibrated".
- **Which column went, after "Empty a column"** (`jobs._empty_column`, T-0361). At three columns only one can go. From four the count
  leaves the question open (`ask_which`) and column 2's pockets doubted. The job settles it by touch: `check_columns` first reads
  the wall as if the last column had gone. All agree: it had, or the two cannot be told apart because neither position holds a card, and
  then nothing is lost by it. A pocket disagrees and the emptied column was the middle one: the catalog follows that
  (`column_taken`) and the check runs again. A pocket disagrees and it was the last one: another column was taken, and the person is
  asked. Only a check that touched every pocket counts (`Machine.checks_ended`), never one cut short by a refusal. Heights compare
  piles, not cards, so two columns whose piles are equally high pocket by pocket would pass for each other; the emptied column
  never does, unless the other is empty too. Tests: `test_attention.py`.
- **When the count runs.** After the start-up `HOME`; when the cover loop closes (`cover_closed`; the firmware is not
  homed again until `HOME`, ICD-03 section 1); in recovery after a firmware restart, before its first touch
  (section 7, step 4; T-0233); before a job's first cycle, and before the touch that confirms a cleared jam, if none
  of these has happened since the loop opened (`cover_opened`), a firmware restart, a restart that ended in a prompt,
  or a fault. The firmware forgets its count at every start-up and whenever the loop opens, and until it counts again
  refuses any pocket beyond the starter (ICD-03 section 1 "The measured wall", T-0223), so the service forgets its
  own at the same moments. **It reads them from the firmware** (T-0235): before every cycle, before recovery's
  touches and before the touch after a cleared jam it reads `_CC.wall_columns`, and a 0 means the firmware has
  restarted since the service counted, whether or not anything told the service (a restart while it sat in `IDLE`,
  one it saw only as a dropped link). **And before every `GOTO_POCKET` beyond the starter** (T-0242): the service
  sends that command from one place, `_to_pocket` (the pick's source, the destination, and every empty-cup touch of
  recovery, `check_columns`, a confirming touch and a cleared jam), which reads `_CC.wall_columns` first. With nothing
  on the cup a 0 is counted there and then (`HOME` if owed, `MEASURE_WALL`) and the job goes on; with a card on the
  cup nothing is sent. Only a restart or the loop opening zeroes the count, and the vacuum tells them apart: a restart
  stops the pump and the card has fallen (`TO_DST` → `RECOVER`, `count_lost`); the loop opening leaves the pump on and
  the card held, so it is set down on a scratch pocket in the starter, the wall counted, and the card carried on from
  there (`count_lost_held`, T-0281; a card the vacuum says is held is never released). A count made inside `_to_pocket`
  that finds the pocket's own column `absent` or `uncalibrated` sends nothing there: `WallUncounted`, so `FAULT`
  (`wall_count`) saying which pocket, as recovery's `_wall_before_move` does (T-0281). `check_columns` and
  `calibrate_wall` read it as they start and count first on a 0 (T-0242, T-0281), so the pockets they calibrate and
  touch are read from the catalog after the count. A count inside a cycle or a check is logged under that job's id
  (`_job_id`, set for the job and cleared after it, T-0281). The window left is between that read and the command
  itself; a restart inside it costs one refusal, which recovery handles as before. The read is one Moonraker status
  query; only a 0 costs a count. `MEASURE_WALL` takes about 18, 49 and 80 s at two, three and four columns, and about
  112 s with a switch that never trips (every window searched, then `HOME`) `[derived from assumed: ICD-03 section 1,
  simulation/twin/TIMES.md, movetime.measure_wall_plan, T-0249]`, so the service does not count before every job, and
  its wait for the count's answer is 150 s, not the 30 s of the other commands (60 s for `HOME`, T-0353, and for a travel, T-0519; `motion.timeout_s`, T-0281); a status read or an endpoint has 10 s (T-0349).
- **The count is the service's.** `wall.columns_from_travel` is ADR-0027's formula, the same as the twin's and the
  firmware's (`test_the_service_counts_as_the_twin_and_the_adr_do`). Until T-0169 merges, `MEASURE_WALL` is in the twin
  as a proposed command, and the twin returns no travel where the firmware will refuse with a name: both end in
  `wall_count`.
- **Calibration** (T-0226) is the service's job, `calibration.py`, ported from the twin's `calibrate.Job`: it measures
  a new or returned column's twelve pockets and the four of the column before it whose third pocket column runs on the
  new base's rack (ADR-0027 Amendment 1), keeps the record's cup radius unless its own pockets' is more than 0.18 mm
  from it (T-0323), and never lowers a level. The firmware keeps pocket offsets by id across a wall change (finding T-0163); this job is where they are
  measured again. A touched floor becomes the pocket's floor only if the catalog says it is empty and it lies within
  0.15 mm of the land beside it less the drawn 37.8 mm, so a card left in a new bin is found by the bare-floor touch,
  not mistaken for the floor (`test_a_card_left_in_a_new_bin_is_not_taken_for_its_floor`). Otherwise an earlier floor
  stays as it was unless the land moved more than 0.15 mm, and with none the floor is taken from the land: ICD-05
  3.11 states the one rule (`test_the_floor_a_calibration_keeps_is_the_rule_icd05_states`, T-0265). The trays' floors are
  kept by the same rule at their own drawn depth, 36.0 mm (T-0339,
  `test_a_trays_floor_is_kept_by_the_calibration_and_survives_a_restart`).
- **The firmware's saved calibration is compared with the record before every count** (T-0323, ICD-03 section 6 b
  "Restore", `Machine._restore_calibration`): what the firmware has lost or holds differently is sent again, before a job
  moves over a pocket
  (`test_a_lost_variables_file_is_sent_again_from_the_record_before_anything_moves_over_a_pocket`); what only the
  firmware holds goes into the record
  (`test_a_lost_record_is_filled_from_the_firmware_and_a_part_run_lowers_no_level`). A value the firmware will not take
  back is `WallUncounted`, so `FAULT` (`wall_count`) with a message that names the pocket or level
  (`test_a_value_the_firmware_will_not_take_back_stops_the_machine_with_a_plain_message`). `calibrate_camera` reads the
  count first, since it goes to the station before its first cycle.
- **What survives a restart.** Which pockets the check calibrates, and whether the app asks which column was taken,
  are read from the catalog each time (ICD-05 3.10), never held in memory: `test_a_refusal_while_checking_a_new_column_rehomes_and_leaves_it_uncalibrated`,
  `test_the_question_which_column_was_taken_survives_a_restart`.
- **A catalog numbered by row** (the twin's default until T-0177) counts and carries on, but any change of width is
  a `wall_count` fault, since new ids would collide.

## 12. The cover loop (T-0261, T-0298)

**What opens it.** One input, the firmware's `gcode_button cover_loop` on `^PA0` (ICD-02 section 6, ICD-03 section
2): `PRESSED` is open, `RELEASED` closed. It opens when any lid or back cover is lifted (about 15 mm opens a reed,
ICD-02 section 6 `[model, not bench]`), the end cap is off, a column joint is pulled apart, or a wire or contact
breaks, and it cannot say which. **How the service reads it**: as a value at start-up, before every cycle and on every
pass of recovery, and as events from Moonraker's status subscription to `gcode_button cover_loop` (`state`); each change
calls `cover_opened` or `cover_closed` (`pickplace.py`). ICD-04 `covers.closed` is that reading (`Machine.covers`), `null`
while the firmware cannot be read. **A firmware that is not `ready` is not believed**: it still answers with the button
as it was when it stopped, and no closing would change that `[assumed: not tried on Klipper]` (`test_a_loop_a_stopped_firmware_reports_is_not_believed`).
**What the firmware does meanwhile** (ICD-03 section 4): no move starts while it is open, every
command that moves a motor is refused `E_COVER_OPEN` first; a command already running finishes and the head holds
there, motors on, pump as it was; the head counts as not homed and the wall as uncounted until `HOME` and
`MEASURE_WALL` after it closes. So the loop opening never drops a held card; a firmware restart does (section 4,
`count_lost`).

**Asked or unasked.** An opening is *asked* when a prompt told the person to lift a cover: a jam (`JAMMED`), a loose
card (`LOOSE`), a fault (`FAULT`), "Add a column" or "Empty a column" (parked). Every other opening is *unasked*. Between jobs
an unasked opening is ordinary (looking inside) and costs only the count. **During a
job it costs a touch of every storage pocket that holds cards**, because a hand may have been in any of them and
the loop cannot say where `[assumed: T-0219's call, kept by T-0261]`: one empty-cup `TOUCH` each, as the jam check
does, at most 29 pockets at three columns. A touch finds a card added or taken; it cannot find two cards swapped in
place, so ICD-04's `cards_touched` answer also sends the person to mark the pockets they moved cards in (ICD-04 2b).

**In the model since T-0298.** Before it, a cover off in the middle of a cycle ended in `FAULT` (`home_failed`): the
refused `HOME` was taken for a broken one, and with the head over or in a pocket the card was released first
`[measured: finding T-0298]`. What a job is: every job method of `pickplace.py`, or a stretch of calls the job runner wraps
in `Machine.job()`. A job method that meets `COVER` stops with `Stop("cover_open")`, as it does for a jam; after the
answer (`cover_answered`, which finishes the cycle in flight and does the touches) the job runner asks for the rest again.
**A card photographed with a cover off is not believed** (daylight on it): the picture is thrown away and the card goes
back to the station after `COVER`.

| From | Signal | To | When | What the service does | Checked by |
| --- | --- | --- | --- | --- | --- |
| `BOOT` | `cover_open_at_start` | `BOOT` | At service start the loop reads open, or the start-up `HOME` is refused for it. A loop that cannot be read is `link_lost` instead, as a `HOME` with no answer is: a person has to be told, and waiting for a loop nobody can read would say nothing (corrected by T-0298) | Sends nothing; ICD-04 `state` stays `starting`; on `cover_closed` it goes on with `journal_empty` or `journal_found` | `test_the_service_started_with_a_cover_off_waits_for_it_and_sends_nothing`, `test_a_loop_that_cannot_be_read_at_start_is_link_lost_and_refuses_no_answer` |
| `BOOT` | `stopped` | `FAULT` | Stop now pressed while start-up waits for the loop, or before it has moved anything (T-0352: a firmware stopped by a person is not restarted by start-up) | As `IDLE`'s `stopped`: the loop closing then restarts nothing | `test_stop_now_while_waiting_for_a_cover_is_fault_stopped` |
| `IDLE` | `cover_opened` | `IDLE` | The loop opens with no job running | Forget the count. No item. On `cover_closed`: `HOME`, count, check a column added or put back (section 11, `IDLE` `count_wall`) | `test_a_cover_opened_between_jobs_costs_a_count_and_refuses_every_job_until_it_closes` |
| `TRAY_OPEN` | `cover_opened` | `TRAY_OPEN` | The same with a tray out | The same; closing the loop with the tray still out leaves the count to the next cycle | `test_a_cover_opened_between_jobs_costs_a_count_and_refuses_every_job_until_it_closes` |
| `IDLE` | `refused_cover` | `IDLE` | A job asked for while the loop is open | Nothing is sent: `Stop("cover_open")`, ICD-04's `409 cover_open`. Jobs that begin with no cycle (calibrate, check columns, "Add a column") are refused the same way before any state changes | `test_a_cover_opened_between_jobs_costs_a_count_and_refuses_every_job_until_it_closes` |
| `IDLE` | `cover_opened_in_job` | `COVER` | The loop opens while a job runs, between two of its cycles, and no prompt asked for it; or the next cycle's read finds it open | Forget the count; open a `cover_open` item (ICD-04 2b, `{opened_at}`); the job is `waiting_for_person`; the touches are owed | `test_a_cover_opened_between_two_cycles_of_a_job_pauses_it_and_the_job_run_again_finishes` |
| `TRAY_OPEN` | `cover_opened_in_job` | `COVER` | The same with a tray out between two cycles | The same; the next cycle reads the tray again | `test_a_job_of_many_calls_is_one_job_to_the_cover_loop` |
| `TRAY_HELD` | `cover_opened_in_job` | `COVER` | The same while a card is held over an open tray (T-0377) | The same; the card stays held. After the answer the card is brought back above the tray, and waits there again if it is still out | `test_a_cover_opened_while_a_card_is_held_over_a_tray_comes_first` |
| `TRAY_HELD` | `cover_opened` | `COVER` | The same with no job running (it was cancelled, or the service restarted) | The same without an item: the loop closing is enough | `test_a_cover_opened_while_a_card_is_held_over_a_tray_comes_first` |
| `RECOVER` | `cover_open` | `COVER` | The error that started recovery, or a command of recovery, is `E_COVER_OPEN`; or the loop reads open; or its event arrived under a cycle, a count, a check or recovery itself, with no prompt asking | After the link and the firmware's state, before anything else in recovery: nothing more is sent, the error is not counted toward `RECOVER_TRIES`, the journal is kept; a card on the cup stays there, pump on. The `cover_open` item and the touches only if a job runs. With no job (recovery at start or after `fault_cleared`, the count after a cover closes) only the loop has to close; if it already has, recovery homes and goes on without `COVER` | `test_a_cover_opened_at_any_state_of_a_cycle_waits_in_cover_and_the_job_carries_on`, `test_a_cover_opened_again_and_again_in_one_cycle_is_never_counted_as_a_failure`, `test_a_cover_opened_in_a_recovery_no_job_runs_waits_for_the_loop_alone`, `test_a_cover_opened_and_closed_in_a_recovery_no_job_runs_homes_and_goes_on`, `test_a_cover_opened_during_the_count_waits_and_counts_again`, `test_a_cover_off_for_a_moment_between_the_home_and_the_count_is_not_a_wall_that_cannot_be_counted` |
| `COVER` | `cover_closed_answered` | `RECOVER` | The loop reads closed, and the `cover_open` item, if there is one, is answered (an answer while it is open is refused `409 cover_open`; closing alone does not answer it) | `HOME` (a held card stays on the cup), then section 7 from the journal, which finishes the cycle in flight; the cup is then empty. The count comes before the first touch of an empty cup; with a card held `MEASURE_WALL` would be refused, so it waits until the card is down (`count_lost_held` if it was bound beyond the starter; corrected by T-0298, which had it before section 7). Then the touches, if owed | `test_a_cover_opened_at_any_state_of_a_cycle_waits_in_cover_and_the_job_carries_on` |
| `COVER` | `stopped` | `FAULT` | Stop now pressed while the item waits | As `IDLE`'s `stopped`; the item is closed. The touches stay owed | `test_stop_now_while_waiting_for_a_cover_is_fault_stopped` |
| `IDLE` | `cover_touches` | `WALL` | Touches are owed and recovery after `cover_closed_answered` ended in `IDLE`, or, if a prompt or a fault came between, the next cycle of any job begins | One empty-cup touch of every storage pocket holding cards, nearest the tower first, except those already `suspect` or not on the wall. In `WALL` rather than `IDLE` (corrected by T-0298): the machine is moving, and a refusal, a failed `HOME` or count is `WALL`'s own row. A disagreement is touched again; twice in a row makes the pocket `suspect` (`height_mismatch`; `jam` if a card lies across its mouth) and offers a re-verify (ICD-04 2b `suspect_pocket`). Moves no card | `test_the_touches_after_a_cover_find_a_card_taken_added_or_left_in_a_mouth`, `test_touches_cut_short_stay_owed_and_are_finished_before_the_next_cycle` |
| `WALL` | `cover_touched` | `IDLE` | Every one of those pockets has been touched | Nothing is owed; the job carries on round a pocket now `suspect`. Cut short, the pockets not yet touched stay owed | the same two |
| `IDLE` | `hold_touches` | `WALL` | The first cycle of a re-verify that goes on after a stop (section 6 item 6), its hold or spare holding cards | One empty-cup touch of each of the two that holds a card, a disagreement touched again | `test_a_reverify_that_stopped_goes_on_and_its_floor_matches_every_card_read_before_and_after` |
| `WALL` | `hold_touched` | `IDLE` | Both have been touched | They read their cards: `verified` (`height_ok`), and the cycle begins. One does not: the readings are dropped, both stay `suspect`, `Stop("suspect")`. Cut short: `WALL`'s own rows, and the re-verify can still go on | the same, and `test_a_hold_that_no_longer_reads_its_cards_stops_the_going_on` |
| `JAMMED` | `cover_opened_asked` | `JAMMED` | The loop opens while the jam prompt waits (asked) | Forget the count; the answer is refused `409 cover_open` until the loop closes; then the jam's own rows (`HOME`, count, one touch: section 5) | `test_a_cover_lifted_because_a_prompt_asked_costs_no_touches_and_the_answer_waits_for_it` |
| `LOOSE` | `cover_opened_asked` | `LOOSE` | The loop opens while the loose-card prompt waits (asked) | As `JAMMED`'s; `looked` then `HOME`, no touch (ICD-04 2b) | `test_a_cover_lifted_because_a_prompt_asked_costs_no_touches_and_the_answer_waits_for_it` |
| `FAULT` | `cover_opened_asked` | `FAULT` | The loop opens while a fault waits (asked: the prompt sends the person to look) | Forget the count; `fault_cleared` is refused `409 cover_open` until it closes, except cause `cancelled`, which sent nobody to the machine: that answer is taken and recovery waits in `COVER` for the loop; then recovery as section 7, which counts | `test_a_fault_is_not_cleared_with_a_cover_off` |
| `IDLE` | `cover_opened_asked` | `IDLE` | The retriever is parked for "Add a column" or "Empty a column" (asked). `parked` left the model in `IDLE`, so the row starts there and not in `WALL` (corrected by T-0298) | Forget the count; the loop closing answers the `add_column` or `take_column_off` item: `cover_closed` homes, counts and checks the new column (section 11) | `test_adding_a_column_keeps_every_filed_card_at_its_id` |

**What the service does when nobody told it.** An opening and closing shorter than Moonraker's status interval (0.25 s
`[assumed]`) may bring no event. It then costs only the `HOME` and the count, with one exception: with a card on its way beyond the starter the count
reads 0 with the card still held, which only the loop does: the cycle carries on by itself (`count_lost_held`) and the touches are owed
(`test_a_cover_opened_and_closed_with_a_card_held_sets_it_down_counts_and_carries_it_on`). **When the loop opens under the job's last command**
there is no cycle left to pause: no item, and the touches come before the next cycle, whichever job asks for it
(`test_a_cover_opened_under_a_job_s_last_command_owes_the_touches_and_asks_nothing`). **A card set down on scratch for the
count stays there** if the touches then doubt the pocket it was bound for: the cycle stops with `suspect`, the card is
catalogued on scratch, and the job plans again
(`test_a_card_set_down_for_the_count_stays_on_scratch_when_the_touches_doubt_where_it_was_going`). Openings at random
commands of random jobs drop and lose nothing (`test_covers_lifted_at_random_drop_nothing_and_lose_nothing`). A re-verify that `COVER` stops ends as any stopped re-verify does (section
6; resuming it is T-0306), and a calibration is asked for again.

**`COVER` is not kept across a restart.** A service restart in `COVER` starts as section 7 does: the loop is read
at start-up (`cover_open_at_start`), then `HOME`, count and recovery from the journal; the item and the touches it
owed are dropped (`test_a_service_restart_in_cover_with_the_card_held_finishes_the_move_and_owes_no_touches`) `[judgment call, finding T-0261]`, since the start-up count and the cycle's own touches remain.

## 13. The camera's station calibration (T-0295)

Recognition finds a card at the station only through a station calibration (ICD-06 section 1a): without one, 0 of 40
stand-ins were confident `[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/49081468768,
2026-12-13]`. So the service takes one, keeps it (ICD-05 3.12), checks it before every cycle that passes the camera, and
refuses the cycle without it. `station.py` holds the camera's side; `Machine(station=None)`, where the twin's oracle
answers for the camera, is for tests and simulation only.

**"Calibrate the camera"** (`Machine.calibrate_camera`, ICD-04 `calibrate` `camera`): one picture of the empty station,
then five cards (`recog.CALIBRATION_CARDS`) from the feed tray, each a cycle of section 3 whose photo is kept instead of
read, set down on the retrieved tray. Then `recog.calibrate` and the store.

- **The scale and the focus follow the machine (T-0547; `station.Station.tuning`, `focus.py`, `test_focus.py`).** On a camera whose lens can be set (the
  Pi's; the twin's has none and skips this), the job first gives it the scale and the expected focus of a held card at level 1's height as it is now.
  At the station each card is photographed there, then at six more lens positions or, while it still gets sharper, up to eleven. After the fifth card the lens goes to the mean of the five and
  the empty station is pictured once more (`calibrate_camera`, `empty_pictured` again; a refused move is tried once more); that picture is the one kept. About 40 s more than the 70 s it took `[derived from assumed]`.
  Until it is kept, `camera` in `/status` goes by the settings before the job, and any other end puts them back.
- **Kept over a restart**: `Station.attach` sets the camera to the scale and focus in the calibration's row (ICD-05 3.12). None taken: the defaults of `pi_camera.py`.

- **Five different cards, not one card five times.** The calibration is the mean of where cards hang. A card put back and
  picked again would hang where it hung before `[assumed: contact physics, B-002]`, and five pictures would count as one.
- **The cards are never catalogued.** The journal holds each as a `transfer` with no `card_id`, so every row of section 4
  and section 7 applies: a restart with one on the cup sets it on the retrieved tray, one that fell is `LOOSE`
  (`test_power_loss_in_a_camera_calibration_leaves_no_catalog_rows`,
  `test_a_service_restart_with_a_calibration_card_on_the_cup_sets_it_on_the_retrieved_tray`). Two at once mark nothing
  suspect (`test_two_calibration_cards_at_once_doubt_nothing`). A cycle recovery finished without a picture is made up by
  one card more (`test_a_refusal_with_a_calibration_card_held_takes_one_card_more`).
- **What ends it without a calibration**: the feed tray runs out, `recog` refuses the pictures (no card found, or one far
  from the others), a card had no sharpest focus (`test_a_card_with_nothing_to_focus_on_is_named_and_the_earlier_settings_stay`), or a setting changed meanwhile. The state is `IDLE`, `calibration_error` says why, and the earlier
  calibration stays in use (`test_a_camera_calibration_that_does_not_finish_keeps_the_earlier_one_and_says_why`).
- **What ends a calibration**: a change of `px_per_mm`, exposure, gain, focus or level 1's travel height by more than 0.15 mm (section 15) or
  the station's own X or Y offset by more than 1.0 mm (ICD-05 3.12, T-0325); a damaged file; a
  picture of another size. The service cannot see the station reprinted or the camera knocked: the person retakes it.
- **Not checked**: the station's bin seated again and then calibrated alone. That job does not measure the station
  (`calibration.Job.station_in`), so its offset stays the old one and nothing ends the camera's calibration. After moving
  that bin, calibrate the whole wall (finding T-0325).

## 14. Card data (T-0324)

`serve.py` starts all this in order (T-0341): the catalog, the card data, the station, the machine, the guide.

A card is read against the recognition index the firmware install puts in `~/card-catalog/index/` (ICD-06 section 5).
`card_data.py` reads it: `CardData.load()` at service start settles a swap that was cut off, checks the pair, and gives
`station.Station` the index, or None. It never raises, so the service starts either way.

- **Without card data** every cycle that reads a card is refused (`refused_card_data`), and a card already on the cup
  goes to the reject tray unread (`unread`). Everything else works: retrievals, moves, the wall's calibration, and "Calibrate the
  camera", which takes pictures and reads none
  (`test_the_camera_can_be_calibrated_without_card_data_and_still_reads_nothing`).
- **The index is loaded at start only.** After a re-run of the install the service must be restarted to use the new pair;
  a service that keeps running keeps the index it has in memory. "Check for an update" will load it between two cards
  (ICD-06 section 5, not built).
- **What is checked**: the manifest's `sha256` against the `index.npz` that is loaded, and its `format` and
  `hash_version` against `card_data.READS`. The tests of the files, the kill points among them, are `test_card_data.py`.

## 15. A stalled track motor (T-0390)

A cart that jams stalls its motor and no command fails. The next `HOME` finds the lost steps and the firmware counts them in `track_slips`
(ICD-03 section 4, T-0369). `HOME` puts the cart's position right again, but the shove may have turned the cart bridge, by up to 0.8 mm at the front row
`[derived from assumed: finding T-0336]` against 0.75 mm for placing a card. The pockets' offsets are then wrong, and only a calibration of the whole wall
finds the new ones.

- **When it is known.** The service reads the number (`_read_slips`; the rule is ICD-05 3.11's) after every `HOME`, and after every travel that changed
  level (T-0519), because the firmware homes the track alone on every fifth level change with an empty cup (T-0494). `motion.Link` sees every
  command, the calibration job's too, and tells the machine (`_track_looked`). The mark is in the catalog, so it survives a restart.
  **Between the stall and the next look or `HOME` nothing knows**: at most 12 cards of a filing, up to 43 of a 40-card list (its digs counted)
  and up to 64 when all its cards lie on the top level, where the trays are `[computed from assumed: finding T-0520, table 1]`. Only the card in the air at the stall lands beside its pocket, and may jam. Every card after it is picked
  as far off as it is set down, so it goes into its pocket and nothing shows the stall `[computed from assumed: finding T-0493]`.
- **A stall found on the way to a card** ends that cycle before anything is touched (`calibration_lost`, `TO_SRC` to `IDLE`), and it starts over with the
  calibration. Found on the way to a pocket that is only touched, it waits for the next card, as below. The wall's calibration reads the number once
  more as it ends: a stall during it makes it again, within `CAL_TRIES` (T-0519).
- **A track switch that is not found** counts as a stall at once, because the firmware forgets it when the power goes: `No trigger on stepper_x` in reply to `HOME`,
  or that or `Endstop stepper_x still triggered after retract` in reply to a travel (`motion.LOOKS`). A travel that answers so is a failed `HOME`
  (`motion.HomeFailed`): `FAULT` (`home_failed`), a `HOME` owed, and never `switch_failed`, which sends a person to the cup (T-0519).
- **When `HOME` is sent to look for one** (T-0489). No command fails, so the service sends `HOME` where a stall is likely or could go on for long:
  1. **After every answered jam**, before the touch that checks the answer and before any card moves, wherever the jam was (`jam_cleared`). A stall may be
     why it jammed. At a front tray no cover opens, and without this the check set the card down in the same wrong place again and again
     (finding T-0420). A `HOME` that fails here is `home_failed`, with the person's answer kept.
  2. **Before a job's first card** (`Machine.home_due`, set by `Jobs.start`), unless something has homed since the job began.
  3. **After every 100 cards** (`pickplace.HOME_EVERY` `[assumed: finding T-0520, "Read together"; settled by B-002 step 58 and B-007 step 4.3
     together]`), counted from the last `HOME` of any kind, across jobs. It was 50 until T-0569. In a filing the firmware's look finds a stall within 12
     cards, so a `HOME` in the middle of 100 found next to nothing more and cost 14 to 21 s `[computed from assumed: finding T-0520, table 2]`.
     **It is not dropped**, because the look comes only when the lift changes level with an empty cup: a list whose cards lie on one level with the
     trays can go long without one, and a 100-card deck pull went 651 card moves `[computed from assumed: finding T-0520]`. There this `HOME` is the only bound.
  A list's estimate has both in it, rule 2's and 3's `HOME` and the firmware's looks (`retrieval.play`, `Picture.apply`; T-0569).
  Rules 2 and 3 (`_owe_home`) act in `TO_SRC`, with nothing on the cup, after the cycle's checks of trays and covers: a tray that is out or an open cover
  stops the cycle first, and the `HOME` stays owed. It also stays owed, not sent, when the feed pile's height says the tray is empty (the look that ends
  an intake), and between a card and the sorting out of its double (`resolve`).
- **What the machine does.** It calibrates by itself: it takes about 10, 16 or 22 minutes at two, three or four columns `[computed from assumed:
  lanes/fw/calibration_sim.py]` (the app says up to 30, which leaves room for a roughly printed wall: finding T-0523), moves no card and needs nobody. `_one_cycle` does it before the next pick (`_calibrate_lost`), so **a running job waits
  and goes on**; with no job running the service starts a `calibrate` job (`Jobs.start_own`). Touches that move no card (a tray that was closed, a jam a person
  cleared, the check of a new column) do not wait for it: 0.8 mm beside the centre the cup still meets the pile.
- **A card on the cup** is set down in a scratch pocket first (`_set_down_for_calibration`) and goes on from there afterwards. Scratch is in the rear row, 19.5 mm from
  the track where the front row is 116.5 `[derived: lanes/mech/section_check.py cup_lever, ICD-01's pitch]`, so the same turn is 0.13 mm there.
- **It gives up** after `CAL_TRIES` (2 `[assumed]`) calibrations of its own since a person last started a job, whether they stopped or the motor stalled
  again after them; when a person cancels one; and after one that a person asked for and that did not finish. Then every job that moves cards is refused or ends
  `wall_uncalibrated`, and a person looks for what is in the way. `calibrate` `full` clears it. A bridge turned so far that a pocket is past ±3.0 mm
  (`SET_POCKET_OFFSET`'s limit) ends here too: it has to be squared by hand.
- A calibration inside another job counts no pockets into that job's `done`; a cancel ends both.
- **The camera's calibration stays in use.** Every calibration of the wall measures the station's level afresh, a few hundredths of a millimetre off, which
  used to end it (section 13), so an intake would have stopped at `camera_uncalibrated` after each. A level within 0.15 mm of where it was is the same
  (`station.LEVEL_SAME_MM`, ICD-05 3.12), and so is an X or Y offset of the station within 1.0 mm (`station.OFFSET_SAME_MM`, T-0325).
