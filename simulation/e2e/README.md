# e2e — the end-to-end suite

The real service (`software/service/pickplace.py`, lane `app`) driving the machine twin (`simulation/twin`), with the
synthetic station camera (`simulation/camera`) and the recognition prototype (`software/recognition`) in the loop
where a scenario asks for them, and a simulated person answering the service's prompts (task T-0045, ADR-0007 row
"End to end"). After every scenario the catalog is held against the twin's ground truth.

It answers "with these fault rates, does the whole software stack keep the catalog right and deliver what was
asked, and how long does it take on the twin's clock?". It does **not** say how often the real machine faults or
how fast it is: every rate, limit and wait is `[assumed]` (`simulation/twin/params.py`), and every time here is
computed from them.

```
python3 -m pytest simulation/e2e -q            # about two minutes; needs numpy, opencv, Pillow and tesseract for the camera scenario
python3 simulation/e2e/report.py > simulation/e2e/REPORT.md    # about half a minute
```

CI runs it as `sim e2e` (`.github/workflows/sim-e2e.yml`, job and check-run `sim e2e`, no skips allowed, the report in
the job summary) and on arm64 Debian trixie in `sim pi parity` (`simulation/pi/parity.sh`).

## Klipper in the loop (T-0175)

Every scenario writes the G-code it sent, one file per `World`, to `.streams/<test>.gcode` (`stream.py`; not
committed; `E2E_STREAM_DIR` moves it). `simulation/klipper/replay.py` runs each file through the real Klipper in batch
mode with `machine.cfg` unchanged, and fails on any command Klipper refuses that the twin carried out, a different
refusal (its name, or since T-0264 its text after the name), a parameter the firmware does not read, a command it does not have (also inside a macro body, which Klipper
reports only at INFO), a move out of range, or klippy exiting non-zero. Since T-0195 the streams hold 42 refusals of
seven `E_` names (`test_refusals.py`), each refused by Klipper with the same name. Batch mode stops a few dozen lines
after any command error when its input is a file; replay.py switches that exit off, as a live Klipper carries on:

```
simulation/klipper/run.sh simulation/klipper/config/printer-batch.cfg simulation/klipper/smoke.gcode   # once, about 20 s
python3 simulation/klipper/replay.py simulation/e2e/.streams/*.gcode                                  # about 6 min on 2 processors, all of them used
python3 simulation/klipper/replay.py --self-test       # bad-stream.gcode and a planted unknown command must be failed
```

Batch mode has no switches, mains or clock, so after a `TOUCH` the head is put where the twin's switch tripped, and
after a power cut, a shutdown, a failed probe or home, or the idle timeout the firmware's variables are set as
machine.cfg's own code leaves them (`simulation/klipper/config/sim-replay.cfg`; replay.py checks the two agree). A
command the twin answered without checking (a `fail_next` failure, anything while shut down) is written as a comment.
What this proves and what it does not: `simulation/klipper/README.md`, "The end-to-end replay".

| File | What |
| --- | --- |
| `harness.py` | `World` (twin + service + person), `Person`, `Verdict`, `CameraEye` (camera and recognition standing where `Twin.visible_printing` stands), `World.bring` (a list of cards through the service's own job runner, T-0389), `shutdown_in_transit`, `shut_down_on_the_way`, `cut_power_at`, `cancel_at`, `pick_two_on` (a pair on the cup, T-0421), `track_moves` (stalls the track motor in a chosen move, T-0420), `THRESHOLD_RATES` |
| `predict.py` | `Snapshot`: the estimate the app shows, T-0062's plan for the same list on the same wall, and the price of the moves really made |
| `test_e2e.py` | The scenarios |
| `test_paths.py` | Paths the first scenarios never took (T-0176): a real suspect pocket three ways and the repair, two more suspect causes, an `E_` refusal, `FAULT` and recovery three ways, `PARK`, the idle timeout, `SET_POCKET_OFFSET` |
| `test_trays.py` | A front tray in a person's hands (T-0397): pulled out under a card on its way there, for longer than the idle timeout; Stop now while the card waits; the reject tray emptied, or partly emptied, and its cards fed in again; a retrieved tray that does not hold the list, emptied and fed in again (T-0404) |
| `test_cancelled_lists.py` | A list cancelled on the way (T-0404): in a dig, in a delivery, with one card or a pair in the air; with a card in scratch; while a jam waits for a person |
| `test_stalled_track.py` | The track motor stalls in a random move of a list (T-0420): with a card on the cup, found by a jam; small or with an empty cup, by nobody until the idle timeout (T-0493); and with the bridge turned too far to calibrate. The service calibrates the wall twice in each stream |
| `test_camera_calibration.py` | T-0608: "Calibrate the camera" on the service's own photo station (`World(station_folder=)`, `camera.LensCamera`): the focus sweep, where it stops and how long it takes, and the next cards read at the focus found |
| `test_refusals.py` | Refusals and Klipper's agreement (T-0195): every `E_` the twin can raise, through the service's link or met by the service (the end cap off: `E_WALL_COUNT`; a cover opened: `E_COVER_OPEN`, T-0229); the carried-card travel rule, and a planner that breaks it failing `settled` |
| `test_offsets_before_a_count.py` | T-0264: `SET_POCKET_OFFSET` and `CAL_TOUCH` past the starter before a count and past a counted wall; the replay holds Klipper to each answer's name and text |
| `test_goto_pocket_order.py` | T-0279: `GOTO_POCKET` with the head down and an id no wall has, and at the station's two positions, refused since T-0313; `HOME`, `SET_POCKET_OFFSET`, `MEASURE_WALL` in a row. The replay holds Klipper to each answer and to the count's clock |
| `test_wall_changes.py` | T-0229: at four columns, a column added mid-collection and a middle column taken off and put back; every card still found, one retrieved from every column |
| `test_thresholds.py` | `THRESHOLD_RATES` and `TOUCH_NOISE_MM` read back from `lanes/qa/thresholds.md` |
| `coverage.py`, `COVERAGE.md` | What the suite exercises of each ICD, item by item, from one watched run; CI fails if `COVERAGE.md` is stale |
| `interrupt_sweep.py` | T-0421: the list scenarios with an interruption, at as many seeds as asked, with one card or two on the cup; says how each ended. By hand, not in CI |
| `stall_study.py` | T-0420: cards set down between a stall and the `HOME` that finds it, and what a `HOME` every N cards buys and costs, on the service's own rule since T-0489 and the twin's own card since T-0493. By hand, not in CI |
| `phantom_study.py` | T-0492: how often a wall ends with a card in `missing` that never existed, at three touch noises, and with `--case` one such wall touch by touch; `--old` runs the rule before T-0492. By hand, not in CI |
| `report.py`, `REPORT.md` | Filing 200 cards, one card and a 12-card list over 10 seeds, with no faults, at the thresholds and at four times them, beside the estimate |
| `stream.py` | `Recorder`: stands between `motion.Link` and the twin and writes every command as ICD-03 G-code (T-0175) |
| `conftest.py` | The `columns` fixture; writes each test's command streams to `.streams/` |

## The wiring

ADR-0008's ports (`Motion`, `Inputs`, `Camera`, `Clock`) are a specification only (finding T-0043): `pickplace.Machine`
takes a twin and reads the photo through `twin.visible_printing()`. So `World` wires it:

- the service talks to the twin through `motion.Link`, as in lane `app`'s own tests;
- with `camera=StandIns(...)`, the twin's `visible_printing` is replaced by `CameraEye`: `TwinCamera` photographs the
  card the twin really holds (scale 0.5), `recog.Index.identify` reads it, and only a confident answer ("exact") is
  passed on. Anything else is "no match", which the service sends to the reject tray and the review queue;
- with `station_folder=` as well, the service has its own `station.Station` over `camera.LensCamera` instead, as on the Pi: it reads nothing until
  `World.calibrate_camera` has run the job (T-0608);
- `Person` clears a jam (pushes the card onto the stack; `lids`: by taking a cover off, after which the service homes, or a tray out, after which it does not), resolves a loose card (puts an uncatalogued one back on the
  feed pile, sets a catalogued one aside), clears a fault, loads the feed tray `FEED_BATCH` (50) cards at a time,
  and empties a tray. A person may look at the machine (twin ground truth); the service never does.
- filing is the simplest: to the trusted storage pocket with fewest cards, the next offered as the spare for sorting out a
  double; repair is the service's `reverify` on every suspect pocket, and a person's look at a doubted retrieved tray. If that pile is
  not what the catalog says, the person empties the tray and feeds the cards in again once no pocket is in doubt (T-0421); so too when the service asks what was taken off it (T-0404);
- **a list of cards goes through the service's own job** (T-0389): `World.ask` hands the request to `jobs.parse`, `jobs.resolve` and
  `jobs.Jobs`, as `POST /jobs` does, and steps the runner on the test's thread, the person answering whatever it waits for;
  `World.bring` asks again after a doubted pocket was checked; `World.left_alone` lets the service's own tidy-up run. HTTP and the threads are `software/service`'s own tests'.
  `World.retrieve` calls the reference `Machine.retrieve` (dig to scratch, deliver, restore) and stays for the one-card
  scenarios, which hold a fault to one leg of a dig whose moves are known beforehand.

When ADR-0008's adapters exist (`MoonrakerMotion`, `Picamera2Camera`), `World` is the one place to change.

## The verdict

`World.verdict()` compares `catalog.diff` and `catalog.lost_diff` with the twin. A scenario passes when every
difference is **detected and reported**: the pocket is marked suspect, or the difference is only a card filed with
no identity and listed in ICD-05's `review_queue`. `settled()` then runs the repair job and asks for the catalog to
equal the twin exactly with nothing suspect.

## Scenarios

| Scenario | Faults | What is asserted |
| --- | --- | --- |
| Intake 200 cards, seeds 1 to 5 | qa thresholds: missed 5 %, double 2 %, jam 0.05 % `[assumed: lanes/qa/thresholds.md]`; touch noise 0.030 mm `[assumed: TH-H2]` | Verdict; 200 cards accounted for; after repair the wall holds exactly the cards filed |
| Retrieve one card | none; qa thresholds | The wanted card, alone, in the retrieved tray; faultless: moves equal T-0019's, time equals T-0062's for the same moves within 1 % |
| A 12-card list through the job's planner | none; qa thresholds, seeds 1, 4, 9 | Exactly the list on the tray, scratch empty, the catalog equal to the twin; faultless: the estimate's moves, its seconds within 2 % |
| The same with a firmware shutdown | in a dig, in a delivery | The job goes on by itself after the person's answers; once the fallen card is found and filed, the same request brings it, and only it |
| The same with a power cut | in a dig, in a delivery; the card set down, or fallen in the corridor | The job is `restarted` and nothing moves by itself; the same request brings the rest |
| The same, cancelled (T-0404) | in a dig, in a delivery, one card or a pair in the air; with a card in scratch; while a person is needed | The card in the air is set down, the job ends `cancelled`, a pair's extra card goes back to storage and scratch is empty (while a person is needed: after the next request, or the service's own tidy-up); the same request brings the rest |
| A list with a card from every storage pocket | qa thresholds; whole, and with a power cut on the way back from scratch | As above. The only lists that need scratch: a twelve-card one always finds a pocket without a wanted card |
| The same with a double on the tray as the power goes | forced | The next request takes the extra card back first (T-0402): exactly the list |
| Double pick, forced | at intake; on a dig, the deliver, a restore; inside a re-verify; at 20 % through filing 120 cards | Verdict, then exact after repair; the wanted card delivered |
| Firmware shutdown mid-move | a carried move on a dig, the deliver, a restore; on the way to the station or to the pocket at intake | The held card falls in the corridor, `HOME` runs, the catalog lists it missing (or it goes back on the feed pile if never catalogued); exact after repair; the machine files again |
| Camera in the loop | qa thresholds, 20 stand-in cards | Verdict (a confidently wrong identification would be undetected and fail it); rejected cards are the review queue |

Every scenario takes the wall width as a parameter (`columns`) and runs at each of ADR-0027's 2, 3 and 4 columns
(T-0177). A stream's second line says its width (`; columns: 4`), and
`simulation/klipper/replay.py` replays a 2- or 4-column stream with `machine.cfg`'s `cols` and track `position_max`
set for that width and nothing else changed. Scenarios that need a pocket several cards deep file as many cards a
storage pocket as on the MVP (`as_full_as_the_mvp`).

## The defect it found, fixed (T-0174)

`Machine.retrieve` (lane `app`) used to count the cards above the wanted one once, before the dig: a double pick
confirmed on a dig made it dig the wanted card itself and deliver the one under it, and one confirmed on the deliver
left the card under it in the retrieved tray. At the qa threshold rates 5 of 10 twelve-card lists delivered a wrong
or extra card (finding T-0045). The job now chooses every move from the catalog as it stands
(`software/service/STATE_MACHINE.md`, section 8); `REPORT.md` showed 10 of 10
delivered as asked from then on (finding T-0174). Since T-0389 the lists go through `jobs._retrieve` instead.

## Does it catch a mismatch? (T-0176)

With `Machine._mark` made a no-op (no pocket is ever marked suspect), 6 of 35 tests fail [measured: T-0176 session];
before T-0176, 1 of 21 did. The six are the scenarios where the catalog really goes wrong or the service must stop
(a card moved by hand, a jam answered wrongly, a double it could not confirm, a pick that keeps missing, a blocked
mouth, a double inside a re-verify). `COVERAGE.md` lists what each ICD gets from the suite and what it does not.

## Limits

- The camera scenario uses 30 synthetic stand-in printings, not Scryfall images; recognition counts differ by
  library version (18 against 19 of 20 exact, trixie against pip, finding T-0043), so only the verdict is asserted.
- Tray-unseated faults and most Klipper errors run only in unit tests (`COVERAGE.md`). `E_REACH_LIMIT` is
  in no stream, because the service cannot ask for the move it refuses: `simulation/klipper/test_macros.py` sends the
  twin and Klipper the same lines instead (T-0367). Five refusals are sent by the harness
  through the service's link, not by the service: it never sends those wrong commands itself. The idle timeout,
  a blocked mouth and a failed cup switch have one forced scenario each (`test_paths.py`), not a rate.
- One card more on a front tray that was seen out goes unnoticed until the tray is emptied: it is less than a tray's height moves by at a
  seating (`Machine._look`), so no scenario asks for more (finding T-0404).
- A person answers at once and always truthfully; only the machine's time is counted.
