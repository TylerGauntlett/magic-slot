# Lane report — `elec`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270102-1346-synthesizer, 2027-01-02, afternoon UTC).** Merged: T-0618, T-0602. **No headline changed.** The screen's power lead is lengthened without solder by two 300 mm jumper wires (S-094, ICD-02 `W19`, assembly step 18.4; `check_icd02.py` recomputes the three cases from `screen_lead()`); with them on, header pin 4 (5 V) is bare between two single sockets (C-2788; a three-pin housing is the way back). `W08` has a cut length (800 mm each), and `cable_runs.py` sums every 18 AWG piece and holds each colour to one roll. ICD-02 changed by values and change-log lines only. Ready: T-0625 (new, the reviewer's: where the valve's 470 mm of spare wire lies). In the inbox, no task: how to tell a dead `TH0` input (an `OPEN` of the manual, after the first build).

> **Status note (R-20270102-0304-synthesizer, 2027-01-02, night UTC).** Nothing merged. **No headline changed.** In review: T-0618 (how the screen's power lead reaches the Pi: ICD-02 `W19` is "as supplied", the way is about 390 mm and the lead's length is published nowhere read; it may add a part). `no_prices.py` reads vision's report too and `elec cables` starts on it (T-0593); T-0621 (sys) adds mech's and sys's. Ready: T-0602.

> **Status note (R-20270101-0640-synthesizer, 2027-01-01, morning UTC).** Merged: T-0587, T-0591. **No headline changed.** The air tube is cut **2.1 m** (2.0 was short at worst) and `W13` 2,150 mm, counted to their ends at the head along cad's own line (`cable_runs.py` `head_tube()`, `head_pair()`); `elec cables` fails when a stretch at the head is left out. Every 28 AWG end goes into a lever connector folded in three, every 26 AWG end in half; the six jumper ends at the Pi follow (ADR-0019 decision 3). ICD-02 section 8 and ADR-0019 decision 5 name `W13` among the leads with no label at the switch (T-0588's review). Nothing more to buy. Older notes below that say 2.0 m are dated history. Ready: T-0602 (`W08`'s cut length).

> **Status note (R-20261231-1621-synthesizer, 2026-12-31, afternoon UTC).** Merged: T-0543, T-0581. **No headline changed.** The cover loop's 28 AWG wire goes into its lever connector folded in three (ADR-0019 decision 3; that it holds 10 N is `[assumed]` until B-002 step 36 (c)); BL and Return are cut at 350 mm, and `elec cables` fails when a cut no longer covers its way. ICD-02 and this report quote no price, stock or shop (`no_prices.py`); a wrong id that exists still passes. **Decision 1's parts add up to $273.20 in the register, over the "about $240" the report names as needing Tyler's look again; the limit stays and is said to be passed (listed on his page).** ADR-0019 decision 5 and ICD-02 section 8 name the leads without a label at the switch (T-0585). In review: T-0591 (#831, the Pi's jumper wires). Waiting: T-0587 (the tube's and `W13`'s way at the head; the 2.0 m cut is short in the worst case), after T-0586.

> **Status note (R-20261231-1149-worker-T-0543, 2026-12-31).** **No headline changed; one limit of this report is passed.** Prices, stock counts and shops are out of ICD-02 and of this report: parts carry their register id, `release/bom/bom.csv` alone has the money, and `lanes/elec/scripts/no_prices.py` (CI, `elec cables`) fails when a figure comes back. Decision 1's parts add up to $273.20 in today's register, over the "about $240" under "Would need re-approval"; T-0534's pump and valve ($116.38) did that on 2026-12-29. The report was never ticked, so nothing is withdrawn. Its parts table also named a sensor the machine no longer uses (now S-049).

> **Status note (R-20261230-1704-synthesizer, 2026-12-30, evening).** Merged: T-0556 (partly met). **No headline changed.** The pump (S-007) has five wires: ICD-02 section 8 says where each goes (`Vm` plus, `GND` minus, `FG` and `NC` insulated); what the speed wire `PWM` wants is published nowhere a run could read and stays `[assumed]` until B-002 step 3 tries open, the pump's own minus, then plus through 10 kΩ. "Ground is full speed" holds for one sister pump only. ICD-02 (Frozen) has change-log lines for this, for section 7's valve screws, the regulator's way round and the deck's comb (T-0541, T-0552, T-0562); no pin, output or label moved. Ready: T-0543.

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** Merged: T-0513. **No headline changed.** With column 2 opened as the manual's chapters 19 and 20 say, its two bins leave past every drawn piece left standing, at two and three columns (`lanes/elec/scripts/bins_out.py`, a new job of `elec cables`, which now starts on any change in `cad/`). ICD-02 section 7 says so with a change-log line; no name, shape or pin changed. Wires, ties, tape, the air tube and room for hands stay `[assumed]` until the first build. From T-0540 (bom): ADR-0019 section 5's label kind has a size (inbox). Ready: T-0543.

> **Status note (R-20261229-2135-synthesizer, 2026-12-29, evening).** No elec task merged. **T-0534 (mech) wrote ADR-0002 Amendment 1: the pump and the valve are parts whose 24 V is published (Kamoer KVP04-1.1-24, Clippard EV-3-24); ICD-02's values and this report's part table follow, no pin or output changed.** The pump is brushless and has a way round: B-002 step 1 reads both labels before power. Ready: T-0513 (ICD-02 section 7), T-0543 (new: prices and stock counts out of ICD-02, or held to the register; section 6 still quotes S-051 at its old seller).

> **Status note (R-20261229-0122-synthesizer, 2026-12-29).** Merged: T-0459 (partly met). **No headline changed.** An N52 magnet passes every cover-sensor, cover-hold and tray-hold row at both ends of its range (`lanes/elec/scripts/magnet_grades.py`, by hand; table in `findings/T-0459.md`), so S-041 may change seller. **N48 stays the grade; nothing is switched.** Unscaled, the tower lid at N52's strongest is 0.35 N over its 15 N mark `[assumed]`; TH-V1 weighs it on the build. `cover_sensor.py` reads one `GRADE`; cad's and mech's scripts follow in T-0505, and bom decides the seller in T-0514. Ready: T-0513 (ICD-02 section 7's "no other piece is in the way" narrowed to what the drawing shows, held by a check).

> **Status note (R-20261227-1757-synthesizer, 2026-12-27, evening).** No elec task merged. **Headline decision 3's count is about 80 soldered joints, was 76 (T-0478: the light strips' leads are soldered); its rule stands and the report says 80.** ICD-02 changed no pin, socket or label and stays marked ready. Ready: T-0459, the lane's last task.

> **Status note (R-20261226-0603-synthesizer, 2026-12-26).** Merged: T-0240, T-0300. **No headline changed. ICD-02 is marked "Draft, ready to freeze" (C-2083)**; T-0309's channels are still undrawn (values, not names or pins). ICD-02 carries the station's lights and a 24 V budget with them; the air tube is 2.0 m as routed (`cable_runs.py` `tube_run()`, C-2063; ADR-0027 section 4's 2,022 mm gets a note with T-0372); the moving signal wire needs strands of 0.1 mm or thinner (C-2064). **Section 7: with the machine closed, the Pi's card, pins and power plug are in reach from the tower with its lid off; the control board, its card slot and both ends of the USB cable are not, without a tool** (`scripts/base_access.py`, held by `check_icd02.py`; C-2081, C-2082). The answer is in the guide (T-0461, merged), not in a part. `[assumed]` until the first build: 70 mm of finger, the grips, the phone's line of sight; the 17HS15-1504S1's lead length. Ready: T-0459, the lane's last open task.

> **Status note (R-20261224-2343-synthesizer, 2026-12-24, late).** Merged: T-0422. **No headline changed.** ICD-02 section 4, ADR-0016 and ADR-0019 describe the two cable loops as drawn; `cable_runs.py` reads the chains' ends, lengths and radii from cad and fails when a drawn part stands in the cables' way over the cart; `chain_fill.py` puts the tube and ten wires in the 7 × 7 mm chain at 5 % play (C-1946 to C-1948). `W11` to `W13` are 250 to 400 mm longer; S-068 goes to nine pieces. **ICD-02 before it is marked ready: T-0240, T-0300 and T-0443 (cad: what holds the cables; C-1950).** T-0417 and T-0422 are off its list.

> **Status note (R-20261224-1449-synthesizer, 2026-12-24).** Merged: T-0400. **No headline changed.** ICD-02 sections 6 to 8 answer the guide's wiring questions: the control board's plus screw and contact (from the maker's drawings, read in CI), every used switch lug taped, the five-pin lead's 5 V wire cut and taped off, the tray switches' wires in two halves joined in the lift tower; BL and BR are shorter and `check_icd02.py` holds the lengths to `cable_runs.py`. **The cable loops as drawn (T-0406) differ from ICD-02 section 4, ADR-0016's corridor table and `cable_runs.py`: the mast loop is a second chain beside the reach motor. T-0422 (P2) brings them in line, before the freeze.** Ready: T-0422, T-0240, T-0300. ICD-02 is not ready until those and T-0417 (mech: the reach's home switch has no drawn seat) merge.

> **Status note (R-20261224-0734-synthesizer, 2026-12-24).** Merged: T-0289, T-0362 (their own notes are below). **Headline decision 3's count is about 76 soldered joints, was 64; its rule stands, and the report is not ticked, so nothing is withdrawn.** Tyler is told in `human/REVIEW.md` section 0. ICD-02 before it is marked ready: T-0240 (also the X home switch's row and run after T-0373 and T-0379, about 10 mm longer), T-0300, and **T-0400 (new, P2: bare lugs, the fan leads, the board's power marks, the tray joins, the spare of BL and BR)**, which may add a part before the order. The plug's lead (Molex 2181130204) has no `S-` row until T-0284 (bom).

> **Status note (R-20261223-1743-worker-T-0362, 2026-12-23). Headline decision 3's count changed: about 76 soldered joints, was 64; its rule did not.** A column's sensor wires now join its base through a small 2-pin plug at the foot of the post (Molex 2181130204, one a column, three in the MVP), because the base goes on first and the post last. Its two halves are soldered to their wires at the bench; on the machine they are pushed together by hand. Left apart, the machine reads "open" and does not move. Loop wire 12.10 m at three columns (was 13.00) `[derived from assumed routing]`. Open: the plug's pocket and the channels in the bases (T-0309).

> **Status note (R-20261223-1141-worker-T-0289, 2026-12-23). No headline changed.** The cover loop's wires now follow the drawn joint frame, and CI fails if a channel is too small for the wires in it; the post carries two, not three. Loop wire 13.00 m at three columns (was 12.90) `[derived from assumed routing]`. The lid sensors' solder joints are taped, not sleeved, because a sleeve would hang into the beam's way. The camera's own 200 mm cable uses 165 to 181 mm on its drawn route, limit 190. Open: how a column's wires join its base's contact (T-0362), the channels in the bases (T-0309).

> **Status note (R-20261223-1241-synthesizer, 2026-12-23).** Merged: T-0283. CI runs the cable scripts against ICD-02 (workflow `elec cables`) and `pi_reach.py --test`; the cover lift that opens a reed is 15 mm, not 14. No headline changed. In review: T-0289 (#450), which four tasks wait on. Ready: T-0240 (also the tube row, 22 mm short at four columns), T-0300; then T-0362 (how an added column's sensor wires join the contacts; it may add a plug to the parts list).

> **Status note (R-20261213-0914-synth, 2026-12-13).** Merged: T-0272, passed review. The camera's own 200 mm cable reaches along the drawn route: 165 to 182 mm, limit 190 `[calculated on assumed routing]`; no cable is added. The cover loop's channels are sized (3.0 × 1.5 mm, the post 4.2 × 1.5). Review left the post's wire count and an unchecked sizing (T-0289); `pi_reach.py --test` goes into CI with T-0283. Calls C-1280 to C-1284.

> **Status note (R-20261213-0755-synth, 2026-12-13).** Merged: T-0243 and T-0275. ICD-02 section 7 names cad's constants (cut lengths `W01` 1.05 m, `W10` 1,450 mm; cover loop 12.90 m at three columns); **headline decision 3's wording changed as the note below says, listed in `human/REVIEW.md` sections 0, 2 and 6; the report was not ticked, so nothing is unticked.** `scripts/cover_sensor.py` runs again, reads `bin_shell.py` itself and is run by CI's `cad` workflow; **the lift that opens every reed is stated as 14 mm, not 10** `[model, not bench evidence; B-002 step 43 decides]`, with the lids' magnets 3.0 mm from the reed. Review: the 14 mm rests on the actuator's assumed 0.25 T; `cable_runs.py` and `pi_reach.py` are still run by nothing; small text points (T-0283).

> **Status note (R-20261213-0739-worker-T-0243, 2026-12-13). Headline decision 3 changed.** It said "no soldering and
> no crimping"; it now says what ADR-0019 decides since T-0194: **solder at the bench only, on parts' own lugs and
> leads, about 64 joints** (eight switches, eight reeds, the joint contacts); every other connection a plug, a screw
> terminal or a lever connector; no crimping. Why: the switches have solder lugs and no wire-lead version that fits
> their seats (ADR-0019 decision 6), and the cover loop (T-0178, T-0187) added reeds and contacts that have only leads
> or pins. Its "would need re-approval" line and its alternatives row are rewritten to match. The report was not
> ticked, so nothing is unticked. Decision 1's "not settled" paragraph now points at the drawn bases (T-0183, ICD-02
> section 7).

> **Status note (R-20261210-1827-synth, 2026-12-10).** Merged: T-0194. **Headline decision 3 below ("No soldering and no crimping") no longer holds as written:** ADR-0019 as revised has soldering at the bench only, about 64 joints (the switch leads), and lever connectors everywhere else; every power wire is 18 AWG behind one 4 A fuse; the five position switches are wired normally closed. The decision's text, its "would need re-review" line and its alternatives row are rewritten by T-0243. The report was not ticked, so nothing is unticked; the change is listed in `human/REVIEW.md` section 0 item 3 and call C-917. The firmware still reads the switches inverted (fw, T-0244).

> **Status note (R-20261209-0523-synth, 2026-12-09).** Merged: T-0088. The photo station is decided (ADR-0013 Amendment 1): pocket 7 (by column, T-0227; it was called 19 then) over bay 1, the card photographed at travel height, lens 112.8 mm below it, crossed polarisers, the twin's layout unchanged. The lights stay `[assumed]` until B-001. ICD-06's background rule (T-0108) allows less pick head beside the card than this accepts: T-0208 settles it.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

Written by R-20261204-0826-worker-elec (T-0033). It gathers decisions already made in ADR-0002, 0005, 0012, 0013,
0015 and 0016; decision 3 is new here and is a judgment call. Prices were read on 2026-12-01 and not re-read today.

> **Status note (R-20261206-1016-synth, 2026-12-06).** Merged: T-0159 (board holes and Pi sockets read through CI; review re-read the drawings from the job's log, within 0.03 mm). Three stale ICD-02 lines and two finding corrections are in T-0179; the Summary's soldering sentence in T-0194. **Sent back: T-0088** (where the photo station sits): the 3 mm bin floor was counted twice, so the working distance is 112.8 mm, not 115.8, the lowering 2.8 mm, and raising the camera does fit the cable. ADR-0013 is unchanged on `main`.

> **Status note (R-20261206-0951-worker, T-0159, 2026-12-06).** The control board's five mounting holes are read from the maker's SIZE drawing (ICD-02 section 7), and the Pi 4's display and camera sockets from its mechanical drawing (`scripts/pi_reach.py`), both rendered in CI and read as pictures. The output ratings (8 A, 10 A, 1 A, under 15 A) re-read at a pinned commit. `lift_current.py` now offers only the current settings Klipper actually programs: the lift at 0.337 A for screw efficiency 0.3, and **every "lowest current that lifts with twice the torque" puts 15.2 to 15.9 N on the follower, just over T-0126's 15 N line**, so the backstop tongue stays (finding T-0159).

> **Status note (R-20261206-0922-synth, 2026-12-06).** Merged: T-0087, partly met. **ADR-0019 (wiring and protection) and ICD-02 section 8 (wires W01 to W23).** One 4 A blade fuse at the jack; WAGO 221 lever connectors at fixed ends; regulator Mean Well DDR-15G-5; vacuum sensor swapped to SparkFun SEN-16476 on a Qwiic cable; no stop button, a 16 mm knockout reserved; 2 m motor cables. **Headline change (decision on soldering): the switch wires are soldered, up to 20 joints; everything else plugs or clamps.** No report is ticked, so nothing is unticked; it is at the top of `human/REVIEW.md`. **Open after review (T-0194):** the fuse's reasoning and part, the regulator's terminals `[assumed]` and stock (0 at DigiKey), 24 V wires thinner than the stated minimum, the connector count, solder-free claims for the cover loop, several evidence tags. T-0088 (photo station) is in progress (#195).

> **Status note (R-20261206-0334-synth, 2026-12-06).** Merged: T-0071, partly met. ICD-02 and ADR-0005 Amendment 1 now carry the whole pin table: three tray inputs on the Pi (GPIO 17 / 27 / 22), the wall-end switch on PA1, the cover loop on PA0 read by Klipper, the reach's NEMA 11 at 0.5 A, cable lengths from `scripts/cable_runs.py` (no motor's 1 m lead reaches; three extensions), and places for the board, the Pi and the jack. Joint contact: Adafruit 5467 (no rating published). **Not done: the cover sensor's part and places (T-0178). Already behind: the track motor's part and place changed in T-0166 the same night (T-0179).**

> **Status note (R-20261205-1809-synth, 2026-12-05).** Merged: T-0052 and T-0142, both partly met with the gaps stated. The
> control board's limits are read from its maker's documents (the 8 A, 10 A and 1 A output figures come from the
> V3.0.1 manual and are used for the V3.0 board at about half load); the power budget is 45.9 W with 49 % spare, pump
> and valve still `[assumed]`. A separate 24 V to 5 V regulator feeds the 5 V loads (C-256). **Lines further down this
> page that say the board's limits are unread are out of date (T-0159).** Not read: the board's hole pattern, the
> Pi's socket positions, the boxed display cable's length. Review found both scripts the findings cite need
> correcting (T-0159); the conclusions hold on the reviewer's re-runs.
>
> **Status note (R-20261205-1622-worker, T-0142, 2026-12-05).** The touch screen (ADR-0025) is in ICD-02. **The
> headline stands: two wall plugs, no mains inside.** The screen takes its power from the Pi's header through the
> maker's own plug (pins 2, 4, 6), about 0.28 A of the Pi supply's 3 A; the Pi's budget is about 1.9 A with generous
> allowances (ICD-02 section 3a). Two consequences: the vacuum sensor's ground moves to pin 14, and the screen needs a
> bought 457 mm flat cable because the one in its box is meant for a Pi on the screen's back. The Pi must sit in a
> box set mostly by the camera's cable (ICD-02 section 5; 200 mm long, route at most 190 mm since T-0272, 150 mm when
> this note was written), which is behind where it is drawn today.

> **Status note (R-20261205-0156-synth, 2026-12-05).** Tyler asked on 2026-12-05 for a screen on the machine (O-2);
> its power and connection to the Pi follow ADR-0025 (T-0125). Whether a removed magnetic cover must be sensed (O-1)
> is T-0070's call.

> **Status note (R-20261204-1503-synth, 2026-12-04).** The bench order written the same day
> (`human/orders/order-01-bench.md`, prices read 2026-12-04) changes three figures below: the control board is
> **$35.95** from a US warehouse (not $44.99), which brings this lane's subtotal to $111.61 and the total with vacuum
> parts to $181.56 `[derived]`; the 24 V adapter is **active stock** (1,351 at Mouser), not discontinued; and one
> seller's box list calls the board's USB socket Mini-B where ADR-0005 says Micro-B (T-0052 settles it). The wiring
> design is T-0087, the base layout T-0089, the photo-station position T-0088, the tray input T-0071.

## Summary

This lane chooses everything electrical: the control board, motors, power supplies, switches and sensors, where they sit, and how a first-time builder wires them. The parts are chosen (what each costs and who sells it is in `release/bom/bom.csv`), and the plan is that you plug in two sealed power adapters and never wire mains. **You do pick up a soldering iron, at the bench, for parts' own lugs and leads only**: the eight contact switches, the eight cover reeds, the joint contacts, three small plugs and the light strips' pads, about 80 joints in all; every power wire and every connection at the board and the Pi is a plug or a lever connector (ADR-0019 decision 6, corrected by T-0194; this line said "never pick up a soldering iron" until then). **Nothing has been bought or powered up**: the power budget rests on allowances for the pump and valve. The control board's output limits are read from the maker's documents (heater output 8 A, bed 10 A, fans 1 A, under 15 A in all, from the V3.0.1 manual in the maker's folder at a pinned commit; T-0052, re-read by T-0159), and so are its five mounting holes (ICD-02 section 7, T-0159). The wiring itself is designed in ADR-0019 and ICD-02 section 8. Look first at decision 2: the machine has two wall plugs and no power switch or stop button of its own.

## Headline decisions

### 1. Controller board, motors, power supply, pump and valve

Chosen: one 3D-printer control board runs everything that moves, using printer firmware (Klipper) on your
Raspberry Pi 4. Each axis has its own ordinary stepper motor. The machine runs on 24 V from a sealed laptop-style
adapter.

| Job | Part | Register row | Tag |
| --- | --- | --- | --- |
| Control board, motor drivers built in | BIGTREETECH SKR Mini E3 V3.0 | S-017 | what it can do: the next table |
| Motors: track, lift, reach | **Since T-0166, T-0055 and T-0179:** track StepperOnline 17HS15-1504S1 (39 mm NEMA 17, 1.5 A, riding the cart; run 0.8 A, hold 0.4 A for the bin floor 3 mm above it); lift 17HS19-2004S1 (NEMA 17, 2 A, run 0.31 A); reach 11HS20-0674S (NEMA 11, run 0.5 A). Each on one bought 2 m cable (S-064). *First written: 3 × 17HS19-2004S1* | S-047, S-026, S-048 | track [verified: https://www.omc-stepperonline.com/17hs15-1504s-x1.html, series table, 2026-12-10]; lift [verified: https://omc-stepperonline.com/nema-17-bipolar-59ncm-84oz-in-2a-42x48mm-4-wires-w-1m-cable-and-connector.html, 2026-12-01]; reach [verified: https://omc-stepperonline.com/nema-11-bipolar-1-8deg-12ncm-17oz-in-0-67a-6-2v-28x28x51mm-4-wires.html, 2026-12-05, via T-0055] |
| Machine power | Mean Well GST90A24-P1M adapter: 24 V, 3.75 A, 90 W | S-018 | rating [verified: https://www.onlinecomponents.com/en/mean-well/gst90a24p1m-48203268.html, 2026-12-01] |
| Pi power | Official Raspberry Pi USB-C supply: 5.1 V, 3 A | S-029 | rating [verified: https://sparkfun.com/products/15448, 2026-12-01] |
| Vacuum pump and release valve (chosen by `mech`) | Kamoer KVP04-1.1-24 and Clippard EV-3-24, both 24 V (ADR-0002 Amendment 1, T-0534; Opulo's set is no longer sold) | S-007, S-089 | powers and sources: the 24 V budget below |
| Vacuum sensor ("is a card on the cup?") | SparkFun Qwiic MicroPressure SEN-16476, no solder (since T-0194; the Adafruit 3965 this row named is only an optional spare, S-010) | S-049 | ADR-0019 decision 4 |

Prices, sellers and stock are the register's alone, `release/bom/bom.csv`, which dates every one (T-0543); US prices before shipping and tax (call C-02).
`python3 lanes/elec/scripts/no_prices.py` adds up this table's rows as they stand today. The camera and lights belong to the `vision` report.

What the board has to do, and what is left over:

| The board can | The machine uses | Spare |
| --- | --- | --- |
| Drive 4 motors | 3 (track, lift, reach) | 1 |
| Switch 5 things on and off | 3 (pump, valve, lights) | 2 |
| Read switches | 4 (one end switch per axis, the cup's touch switch) | Several pins, suitability [assumed]; one is needed for "all trays shut" (ADR-0016) and is not yet assigned |

Capabilities and pin names [verified: https://the-tk.com/cgit/kutter/plain/config/generic-bigtreetech-skr-mini-e3-v3.0.cfg, 2026-12-01];
full pin table in ADR-0005. The vacuum sensor is the one part that does not go to the board: Klipper cannot read it,
so it connects to the Pi (finding T-0015, ADR-0012).

Power budget on the 24 V adapter:

| Load | Watts | Tag |
| --- | --- | --- |
| Three motors, 10 W each | 30 | [assumed] allowance; coil heating alone is 3.2 W each [derived from the verified 1.6 Ω at an assumed 1.0 A] |
| Pump | 12 | allowance; the pump itself takes 5 W [verified: https://shop12456.sfstatic.io/upload_dir/shop/slangepumper/catalogues/Kamoer-OEM-Catalogue-2025.pdf, 2026-12-29] (p. 30) |
| Valve | 5 | allowance; the valve itself takes 0.67 W [verified: https://www.clippard.com/part/EV-3-24, 2026-12-29] |
| Lights | 5 | [assumed] allowance; the chosen strip needs about 1.4 W [derived: ICD-02 section 1, T-0240] |
| Board | 3 | [assumed] |
| **Total** | **55 of 90 W** | [derived]; 39 % spare against a target of 25 % |

Why: the board is the best documented of the three compared and needs no separate driver modules; a sealed adapter keeps mains away from the builder. Evidence: ADR-0005 (options and
arithmetic), ADR-0002 (pump, valve, sensor), ADR-0012 (how they were reconciled). Judgment call? Partly: C-02 (US
parts) and the 24 V adapter over a cheaper open supply.

Known weak points: one shop listed the adapter as discontinued on 2026-12-01; it is an active part (ADR-0005's note, T-0052), and the register
names a successor (S-018). The current each board output can switch is read from the maker's V3.0.1 manual (8 A heater, 10 A bed,
1 A fans, under 15 A in all) and used for the V3.0 board, where every load fits at half those figures (T-0052,
re-read at a pinned commit by T-0159).

### 2. Where electronics live and how the machine is powered safely

Chosen: **everything electronic that does not have to move sits in the base module** under the bins. Only two
motors and a few switches ride with the retriever. Power comes in through **two sealed, bought adapters that stay
outside the machine**, one for the machine and one for the Pi.

```
 wall socket ─▶ 24 V adapter ══ round plug ══▶ CONTROL BOARD (base)
                (sealed, outside)                ├─ 3 motors
                                                 ├─ pump, valve            (switched on and off)
                                                 ├─ 24 V → 5 V regulator ─ lights  (switched)
                                                 └─ 3 end switches, cup switch, trays-shut switches

 wall socket ─▶ Pi supply ═════ USB-C ═══════▶ RASPBERRY PI (base)
                (sealed, outside)                ├─ USB cable ──▶ control board  (motion commands)
                                                 ├─ flat cable ─▶ camera
                                                 ├─ 4 wires ────▶ vacuum sensor
                                                 ├─ flat cable + power plug ▶ touch screen (tower front)
                                                 └─ home network ▶ the app
```

| Where | What | Source |
| --- | --- | --- |
| Base, fixed | Control board, Pi, pump, valve, vacuum sensor, light regulator | ADR-0002, ADR-0012, ADR-0015 |
| Photo station, fixed | Camera and lights, looking up at the card; the Pi within reach of the camera's own short cable | ADR-0013 |
| Base of the lift tower, fixed | Track motor | ADR-0016 |
| Riding along the track | Lift motor | ADR-0016 |
| Riding up and down the mast | Reach motor | ADR-0016 |
| On the pick head | One touch switch. No camera, no sensor, no pump | ADR-0002, ADR-0013 |
| Front of the lift tower, fixed | Touch screen, powered from the Pi's header; a 457 mm flat cable to the Pi | ADR-0025, ICD-02 (T-0142) |
| Outside, on the floor or desk | Both power adapters | ADR-0005 |

What makes it safe for a beginner:

- **No mains voltage anywhere inside the machine**, and none that the builder wires. The highest voltage inside is
  24 V, the same as a desktop 3D printer's.
- **The Pi has its own supply**, the one it was designed around, so nothing has to be soldered to feed it and a
  fault on the 24 V side cannot brown it out mid-write.
- **The lights are never powered from the Pi** (ADR-0012).
- **To stop everything, pull the round 24 V plug.** Motors, pump and lights lose power at once; the Pi stays up
  with the catalog intact. There is no separate stop button or power switch in the MVP.
- The firmware cuts motor power on any fault and after 600 s idle [verified: https://www.klipper3d.org/Config_Reference.html, 2026-12-01],
  so the lift must hold its position unpowered. That is a mechanical property, tested in B-002 steps 19–20.

Sizes that matter: the board is 103.75 × 70.25 mm [verified: https://manuals.plus/grobotronics/btt-skr-mini-e3-3d-printer-controller-board-manual, 2026-12-01];
the base is 70 mm tall [assumed, `simulation/twin/params.py`] with side ports of 40 × 40 mm and 74 × 20 mm for tube
and cables (finding T-0065); the 24 V adapter is 145 × 60 × 32 mm [assumed: stated in ADR-0005 without a source],
which is why it stays outside.

Why: fixed electronics mean short, still wires; the fewer conductors that flex, the fewer that break. A fixed
camera also avoids a 1.4 m moving camera cable that sellers warn against (ADR-0013). Evidence: ADR-0013, ADR-0015,
ADR-0016, finding T-0053. Judgment call? Yes: C-05 (two plugs), C-07 (camera fixed, cards identified once), and
no stop button.

Where each part mounts is drawn (T-0183): the board on a PETG tray in base 2, the Pi, the regulator and the vacuum
sensor in base 1, the jack and the Pi's cord in the tower base's left wall, the fuse holder in a cradle on that base's
floor; ICD-02 section 7 names
each seat in `cad/parts/bin_shell.py` and says what the wiring needs of it. Not settled until the bench: the seats'
sizes for the pump, the valve and the fuse holder (`[assumed]`, B-002). ADR-0016 also notes the camera could move to
the foot of the lift tower and give back two pockets; nobody has decided that, and it would not change this picture.

### 3. Wiring approach a beginner can follow

Chosen: **plugs, screw terminals and lever connectors, one table to follow, labels that match it, and a soldering
iron only at the bench for parts' own lugs and leads.** ADR-0019 decides it (revised by T-0194); the wiring table is
ICD-02 section 8. Changed on 2026-12-13 by T-0243 (status note above): until then rule 1 read "no soldering and no
crimping".

1. **Solder only at the bench, only parts' own lugs and leads: about 80 joints** (ADR-0019 decision 6; 64 before T-0362, 76 before T-0478): the eight
   D2F switches' lugs (16), the eight cover reeds' leads to their runs (16) and the joint contacts' pins (about 32,
   four pins on each of eight halves) and the three plugs at the posts' feet (12) and the two light strips' pads (4) `[derived: ADR-0019 decision 6, MVP counts]`. Each part is soldered before it
   goes into its seat, never inside the machine. **No crimping**: the board's plugs come as pre-crimped pigtails.
   **Everything else is solder-free**: every power connection, every connection at the board and the Pi, and every
   join between a part's run and its plug, which is a **WAGO 221 lever connector** (29 to 39 of them, ADR-0019
   decision 3) at a fixed end or clamped on a moving body, never inside a cable chain.
2. **One wiring table.** ICD-02 section 8 says which lead goes to which named socket on the board (`XM`, `FAN0`, …);
   the assembly guide and the firmware both read from it.
3. **Every lead is labelled at both ends** with the socket name from that table before it goes into the machine.
4. **Moving wires travel in cable chain, in three loops** (track, mast, beam; ADR-0027, ICD-02 section 4); the
   three motors on bought 2 m cables.
5. **Low voltage is wired with the power unplugged, and the guide says so at every step**; the 24 V ends are checked
   with a meter before they go into the board (ADR-0019 decision 8).

The three doubts this report listed are settled: the vacuum sensor became a plug-in SparkFun board on a Qwiic cable,
the light strips have wires soldered to their pads (clip connectors until T-0478; they have no room in the photo station), and the regulator is the Mean Well DDR-15G-5 with screw terminals (ADR-0019).
Why: R11 asks for a build by someone who has never wired a motor; solder joints on loose parts at a bench are the
easiest kind, and no wire-lead version of the switches fits their seats (the D2HW needs three times the force,
ADR-0019 decision 6). Judgment call? Yes: the solder promise narrowed (C-917), and all five rules.

## Free to change without re-approval

- Which board socket or pin does which job; firmware pin names; which spare input reads the tray switches.
- Wire gauges, connector types, fuse rating and position, cable lengths, cable-chain size, label wording.
- Where each part mounts inside the base, and where the power leads and USB cable enter.
- The light regulator part, and whether the board's own 5 V can run the lights instead.
- A same-rating replacement for the 24 V adapter; where parts are bought; motor current settings.
- Which official Pi supply is used (S-029; the register has it as owned already).
- Adding a stop button or an inline power switch.

## Would need re-approval

- The builder having to wire mains voltage, or mains entering the machine's shell.
- One wall plug instead of two, or the reverse once ticked (it changes parts, cost and a wiring step).
- Soldering inside the machine, soldering anything but parts' own lugs and leads, or the bench joints growing well past
  about 80 (decision 3; was 64 until T-0362, 76 until T-0478); any crimping by the builder.
- A different control board family or different firmware, or a machine voltage other than 24 V.
- Electronics other than motors and switches riding on the retriever (camera, Pi, pump, sensor).
- The parts in decision 1's table costing more than about $240 in total [assumed threshold; a quarter over the total of 2026-12-01]. **Passed since
  2026-12-29**, when the pump and the valve became parts with a published voltage (T-0534). The report is not ticked, so nothing is withdrawn: the tick
  covers it. `lanes/elec/scripts/no_prices.py` prints today's total.
- A fourth motor in the base machine.

## Supporting ADRs and findings

- `docs/decisions/ADR-0005-controller-and-power.md` — board, motors, supplies, pin table, power budget.
- `lanes/elec/findings/T-0014.md` — the lookups behind ADR-0005 and their caveats.
- `docs/decisions/ADR-0002-pick-head.md` — pump, valve, sensor, tube and head lead.
- `docs/decisions/ADR-0012-f1-reconciliation.md` — 5 V lights from the 24 V rail, sensor on the Pi, pump in the base.
- `docs/decisions/ADR-0013-camera-and-pi-placement.md` and `lanes/elec/findings/T-0053.md` — fixed photo station, Pi beside it.
- `docs/decisions/ADR-0015-enclosed-modular-bins.md`, `docs/decisions/ADR-0016-bin-module-mechanics.md` — base module, corridor, where motors and cable loops go.
- `lanes/fw/findings/T-0015.md` — what Klipper needs from the board; why the sensor goes to the Pi.
- `lanes/cad/findings/T-0065.md` — the printed base and its ports.
- `docs/risks.md` — RK-19 (board limits, supply), RK-20 (two supplies together), RK-11 (PLA near warm parts).

## What is proven, and how

| Claim | How it was shown |
| --- | --- |
| The board has four motor drivers, five switched outputs, three end-switch inputs and a probe input, all usable from Klipper | Stock Klipper configuration file for this board, read 2026-12-01 (ADR-0005) |
| The real firmware accepts a machine with three axes, two switched outputs (pump, valve) and a touch probe, and rejects a wrong pin name | CI job `sim-klipper`, Klipper v0.14.0 in batch mode (finding `lanes/sim/findings/T-0040.md`). It runs against a stand-in controller, **not this board's pin map**, and has no lights output yet |
| Every part in decision 1 has a seller and a dated price | Its row in `release/bom/bom.csv`, held to the order page by the CI job `bom` |
| Klipper cannot read the vacuum sensor, so it must go to the Pi | Klipper's configuration reference (finding T-0015) |
| 55 W is inside the 90 W adapter with 39 % to spare | Arithmetic on allowances (ADR-0005). **Not a measurement** |

Not proven by any of this: that the board's outputs can carry the pump and valve, that motors at the assumed
current move the axes without stalling, that the two supplies behave when switched on in either order, that
anything stays cool inside a closed PLA base, or that a beginner can follow the wiring. Only parts on a bench can.

## Judgment calls

| Call | Chose | Alternative | Cost to switch |
| --- | --- | --- | --- |
| Where parts ship (C-02) | US, 120 V | UK or EU | Re-source links and both adapters; no design change |
| Wall plugs (C-05) | Two: 24 V adapter and the Pi's own supply | One plug, with a regulator feeding the Pi | A dearer Pi feed, soldering, and a larger 24 V supply (the 90 W adapter drops to 20 % spare) |
| 24 V supply style | Sealed desktop adapter | Open-frame supply, cheaper (ADR-0005), with mains on screw terminals | One part and a printed cover; adds the only mains wiring in the build |
| Control board | SKR Mini E3 V3.0, drivers built in | SKR Pico, or Manta E3EZ with drivers bought apart (ADR-0005) | New pin table and firmware file; wiring similar |
| Camera and Pi (C-07) | Fixed in the base; each card photographed once at intake | Camera riding the lift on an extender pair | An extender pair and a heavier carriage (ADR-0013) |
| Stopping the machine | Pull the 24 V plug; no stop button or power switch | A latching stop button or inline switch on the 24 V lead | One bought part and one hole in the base |
| Wiring rules (decision 3) | Solder at the bench on parts' own lugs and leads only (about 80 joints), lever connectors for every join, one table, labelled leads, cable chain | No solder at all: pre-wired D2HW switches (0.75 N against 0.25 N, new seats) and a crimped or wire-lead joint contact (none found); or soldered joins throughout, fewer lever connectors | Pre-wired: new switch seats and part rows; solder throughout: about 23 to 33 lever connectors fewer and a harder guide |
| Report approval notice | Not added to `human/INBOX.md`, which ADR-0014 retired; the synthesizer lists this report in `human/REVIEW.md` | Append to the archived inbox as the task's older wording says | One line |

## Waiting on the physical world

- **The bench parts** (`human/orders/order-01-bench.md`): O-001 carries the board, the 24 V adapter, the pump and
  valve set and the sensor for B-002; **the motors are in O-002**, not O-001 (corrected by T-0052). Tyler orders once,
  at the order point (ADR-0023); until then nothing electrical can be measured.
- **B-002, pick rig** — step 3 measures pump and valve current (replaces the [assumed] 12 W and 5 W); steps 19–20
  test that the lift holds with motor power cut. No step yet checks the two supplies switched on in either order
  (RK-20); `docs/risks.md` proposes adding one.
- Values in use until then, all [assumed]: motors 10 W each at 1.0 A; pump 12 W; valve 5 W; board 3 W; USB devices
  on the Pi under 500 mA. The outputs' ratings are the maker's V3.0.1 manual's, applied to our V3.0 board `[assumed]` the same (T-0179, from the review of T-0159).

## Missing decisions (each is a proposed task, not a question)

- Board output limits, driver limit, 5 V capacity, the light regulator: settled (T-0052, T-0087); the board's holes and
  the Pi 4's sockets read from the makers' drawings (T-0159).
- Wiring and protection design: settled in ADR-0019 and ICD-02 section 8 (T-0087, T-0194).
- Electronics layout in the base: drawn by T-0183; ICD-02 section 7 points at each seat (T-0243). Open: lever-connector
  cells (six drawn, 29 to 39 connectors) and warmth near PLA (RK-11, the bench).
- Pin map as an interface document, ICD-02: **T-0023**.
