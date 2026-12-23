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
python3 -m pytest simulation/e2e -q            # about 15 s; needs numpy, opencv, Pillow and tesseract for the camera scenario
python3 simulation/e2e/report.py > simulation/e2e/REPORT.md    # about 6 s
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
python3 simulation/klipper/replay.py simulation/e2e/.streams/*.gcode                                  # about 5 min
python3 simulation/klipper/replay.py --self-test       # bad-stream.gcode and a planted unknown command must be failed
```

Batch mode has no switches, mains or clock, so after a `TOUCH` the head is put where the twin's switch tripped, and
after a power cut, a shutdown, a failed probe or home, or the idle timeout the firmware's variables are set as
machine.cfg's own code leaves them (`simulation/klipper/config/sim-replay.cfg`; replay.py checks the two agree). A
command the twin answered without checking (a `fail_next` failure, anything while shut down) is written as a comment.
What this proves and what it does not: `simulation/klipper/README.md`, "The end-to-end replay".

| File | What |
| --- | --- |
| `harness.py` | `World` (twin + service + person), `Person`, `Verdict`, `CameraEye` (camera and recognition standing where `Twin.visible_printing` stands), `shutdown_in_transit`, `THRESHOLD_RATES` |
| `predict.py` | `Snapshot`: what T-0019's ordering model and T-0062's priced clock predict for the same request on the same wall |
| `test_e2e.py` | The scenarios |
| `test_paths.py` | Paths the first scenarios never took (T-0176): a real suspect pocket three ways and the repair, two more suspect causes, an `E_` refusal, `FAULT` and recovery three ways, `PARK`, the idle timeout, `SET_POCKET_OFFSET` |
| `test_refusals.py` | Refusals and Klipper's agreement (T-0195): every `E_` the twin can raise, through the service's link or met by the service (the end cap off: `E_WALL_COUNT`; a cover opened: `E_COVER_OPEN`, T-0229); the carried-card travel rule, and a planner that breaks it failing `settled` |
| `test_offsets_before_a_count.py` | T-0264: `SET_POCKET_OFFSET` and `CAL_TOUCH` past the starter before a count and past a counted wall; the replay holds Klipper to each answer's name and text |
| `test_goto_pocket_order.py` | T-0279: `GOTO_POCKET` with the head down and an id no wall has, and at the station's two positions, refused since T-0313; `HOME`, `SET_POCKET_OFFSET`, `MEASURE_WALL` in a row. The replay holds Klipper to each answer and to the count's clock |
| `test_wall_changes.py` | T-0229: at four columns, a column added mid-collection and a middle column taken off and put back; every card still found, one retrieved from every column |
| `test_thresholds.py` | `THRESHOLD_RATES` and `TOUCH_NOISE_MM` read back from `lanes/qa/thresholds.md` |
| `coverage.py`, `COVERAGE.md` | What the suite exercises of each ICD, item by item, from one watched run; CI fails if `COVERAGE.md` is stale |
| `report.py`, `REPORT.md` | Filing 200 cards, one card and a 12-card list over 10 seeds, with and without faults, beside the predictions |
| `stream.py` | `Recorder`: stands between `motion.Link` and the twin and writes every command as ICD-03 G-code (T-0175) |
| `conftest.py` | The `columns` fixture; writes each test's command streams to `.streams/` |

## The wiring

ADR-0008's ports (`Motion`, `Inputs`, `Camera`, `Clock`) are a specification only (finding T-0043): `pickplace.Machine`
takes a twin and reads the photo through `twin.visible_printing()`. So `World` wires it:

- the service talks to the twin through `motion.Link`, as in lane `app`'s own tests;
- with `camera=StandIns(...)`, the twin's `visible_printing` is replaced by `CameraEye`: `TwinCamera` photographs the
  card the twin really holds (scale 0.5), `recog.Index.identify` reads it, and only a confident answer ("exact") is
  passed on. Anything else is "no match", which the service sends to the reject tray and the review queue;
- `Person` clears a jam (pushes the card onto the stack), resolves a loose card (puts an uncatalogued one back on the
  feed pile, sets a catalogued one aside), clears a fault, loads the feed tray `FEED_BATCH` (50) cards at a time,
  and empties a tray. A person may look at the machine (twin ground truth); the service never does.
- the planner is the simplest one: file to the trusted storage pocket with fewest cards, offer the next as the spare
  for sorting out a double; retrieve with the service's reference job (dig to scratch, deliver, restore); repair
  with the service's `reverify` on every suspect pocket.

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
| Retrieve a 12-card list | none; qa thresholds | The tray holds the list; moves at least T-0019's (which groups a pocket's cards); catalog right |
| Double pick, forced | at intake; on a dig, the deliver, a restore; inside a re-verify; at 20 % through filing 120 cards | Verdict, then exact after repair; the wanted card delivered |
| Firmware shutdown mid-move | a carried move on a dig, the deliver, a restore; on the way to the station or to the pocket at intake | The held card falls in the corridor, `HOME` runs, the catalog lists it missing (or it goes back on the feed pile if never catalogued); exact after repair; the machine files again |
| Camera in the loop | qa thresholds, 20 stand-in cards | Verdict (a confidently wrong identification would be undetected and fail it); rejected cards are the review queue |

Every scenario takes the wall width as a parameter (`columns`) and runs at each of ADR-0027's 2, 3 and 4 columns
(T-0177): 97 tests, 93 command streams. A stream's second line says its width (`; columns: 4`), and
`simulation/klipper/replay.py` replays a 2- or 4-column stream with `machine.cfg`'s `cols` and track `position_max`
set for that width and nothing else changed. Scenarios that need a pocket several cards deep file as many cards a
storage pocket as on the MVP (`as_full_as_the_mvp`).

## The defect it found, fixed (T-0174)

`Machine.retrieve` (lane `app`) used to count the cards above the wanted one once, before the dig: a double pick
confirmed on a dig made it dig the wanted card itself and deliver the one under it, and one confirmed on the deliver
left the card under it in the retrieved tray. At the qa threshold rates 5 of 10 twelve-card lists delivered a wrong
or extra card (finding T-0045). The job now chooses every move from the catalog as it stands
(`software/service/STATE_MACHINE.md`, section 8); the suite has no expected failures and `REPORT.md` shows 10 of 10
delivered as asked (finding T-0174).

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
- The planner is a stand-in. Lane `app`'s real planner (copy choice, relocate digs, T-0062) is not written as a job
  the service runs; `REPORT.md`'s "T-0019's plan" column prices what it would do.
