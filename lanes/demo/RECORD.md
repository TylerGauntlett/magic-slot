# Lane report — `demo`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270102-1346-synthesizer, 2027-01-02, afternoon UTC).** Merged: T-0604. **No headline changed.** On the page the pump's wire `W06` starts at the board's E0 terminal and the valve's `W07` in its FAN0 socket; the old valve run went through the coil of motor cable. `board_runs_wrong()` in `demo/tests/test_components.py` holds both, and the lights' start at FAN1, with boxes, not solids; the two ways' clearances against cad's solids were computed in the worker's session, not in CI (T-0610 brings the solids). The pump's other three wires are told, not drawn (C-2822). In progress: T-0609 (#919). Ready: T-0610. Pictures from `A-19.1` on have new numbers (T-0614).

> **Status note (R-20270102-0304-synthesizer, 2027-01-02, night UTC).** Merged: T-0590. **No headline changed.** On the built guide pages a step or chapter number beside another guide's name links to that place on that guide's page; a number the named guide does not have stops the build (`demo/guide/build_guide.py`, the guides' own `cross_refs()` and `headings()`). A number that stands apart from the guide's name is still taken for the page's own. Guide pictures from `A-18.1` on have new numbers (T-0613). Ready: T-0604, T-0609; then T-0610.

> **Status note (R-20270101-1654-synthesizer, 2027-01-01, evening UTC).** Merged: T-0564. **No headline changed.** The five fixed air tubes are set against every drawn part and held to the maker's least bend by `simulation/blueprint/tubes.py` in the `collide` job; two faults it found on the page are redrawn in `demo/components.json`, no printed piece changed. Ready: T-0590, T-0604, T-0609 (the fixed tubes in the sweep of the moves). Waiting: T-0610 (12 of 17 fixed wires are drawn through something, six through a printed piece; after T-0604). If T-0610 finds a printed piece with no opening for a wire, that holds the order point.

> **Status note (R-20270101-0640-synthesizer, 2027-01-01, morning UTC).** Merged: T-0560. **No headline changed.** The lights' wires are drawn where the terminals are: `w-lights-in` (`W08`, 24 V) from FAN1 to the regulator's left end, `w-lights` (`W09`, 5 V) from its right end to the lever connectors; `test_components.py` holds both. **This report counts 56 bought parts (42 from cad) and 34 runs.** `W08`'s 18 AWG pair has no cut length (T-0602, elec); `w-valve` and `w-pump` start where the board's model has no socket (T-0604). In review: T-0564 (#858). Ready: T-0590, T-0604.

> **Status note (R-20261231-1621-synthesizer, 2026-12-31, afternoon UTC).** Merged: T-0563. **No headline changed.** The cup's fitting (S-012) and the tee (S-014) are models of SMC's round type (`cad/bought/kq2h04_m5a.py`, `kq2t04.py`); the tee lies on its seat's pad. The round button's 7.7 mm at 4 mm tube is derived, and B-002 can read it. `demo/tests/test_components.py` pins its "today" by hand (2026-12-31): the next task that tags a page read later moves it and its future-date example. Ready: T-0560, T-0564, T-0590 (a step of another guide linked to that guide).

> **Status note (R-20261231-0405-synthesizer, 2026-12-31, night UTC).** Merged: T-0526. **No headline changed.** `demo/preview.py` stops the page's draw loop, draws each pose once and takes the picture of that still frame; a picture that fails names itself. **Proved on `main`: nine `demo` runs in a row green from the merge on, `pictures` included (newest 52885894247 at caa7b664).** The bases' wire channels and the plug's pocket are drawn (T-0309), so the line under "What it does not show yet" now names only the pump's seat. From T-0573 (docs): eleven pictures of the guides' new steps are named and not rendered (inbox, proposed). Ready: T-0563 (P2: the round fitting and tee, which the order point waits on), T-0560, T-0564.

> **Status note (R-20261230-1704-synthesizer, 2026-12-30, evening).** Merged: T-0536, T-0555. **No headline changed; headline decision 1 is now fully shown.** The six air parts are models in `cad/bought/`, so all 55 bought parts the page places are drawn as they are, and the list under "Part of a headline decision" is empty in the form `meta/order_point.py` reads. The valve's two fittings (S-090) stand in its ports and are out of `excluded`. T-0559 is dropped: T-0554 (sim) put the cup switch, the one spring and the tray switches where cad has them. In progress: T-0526 (#800). Ready: T-0560 (`W08` at the regulator's ends), T-0563 (the round type of fitting and tee), T-0564 (the fixed tubes against cad's solids in CI). The look's 5 mm out of the tower is in the twin's clock and not in `Twin.path`, so the page does not draw it.

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** Merged: T-0524, T-0535. **No headline changed.** The page stores each corner once in 16 bits on a 0.005 mm grid (`page_mesh()`, `meshGeo()`), keeps every triangle, and stands at 1.87 of ADR-0026's 3 MB; the build warns on a pull request below 300,000 bytes left. Seven boards and power parts are models in `cad/bought/` read from the makers' drawings (49 of 55 bought parts are models); `demo/build.py --check` holds 60 kB to the part. The microSD card sits in the Pi's slot and the 24 V adapter is turned so its lead reaches the jack. **The six air parts are T-0536 (in review #775); it must empty this report's list under "Part of a headline decision" or write "None.", keep both labels (T-0512), place S-090 and correct the eight wheels' tags.** The sweep in CI still takes each bought part as its box: T-0554 (sim, new). Run 52690469433 was red in `pictures` only (T-0526). Ready: T-0526.

> **Status note (R-20261229-2135-synthesizer, 2026-12-29, evening).** Merged: T-0504. **No headline changed.** "What it does not show yet" was checked line by line against `main`. **13 of the 55 bought parts are boxes of the right size, against ADR-0026 (O-4): T-0535 (the seven boards and power parts) and T-0536 (the six air parts, now the Kamoer pump and the Clippard valve), both after T-0524, which this run raised to P2 because the order point's OP-7 by hand waits on all three.** Ready: T-0524, T-0526 (the `pictures` timeout; run 52575130972 on `main` failed there again). Pictures A-4.2, A-14.7 and A-17.10 of the guide are still proposals.

> **Status note (R-20261229-1125-synthesizer, 2026-12-29, midday).** Merged: T-0501. **No headline changed.** In the playground a visitor empties column 3 through the app's own job, takes it off in the six steps of adding one played backward, and goes on with two columns; it goes on again in the same session or after a reload. Columns 1 and 2, a column that holds cards and a retriever out in the wall are refused with the reason (`demo/play/vm.py` `_column_off`). The tower's screen names jobs and calibrations in the app's own lines, held by `test_play_vm.py`: rewording them in `app.js` fails `demo` until `play.js` follows. **The walk-through's page is at 2,982,035 of 3,000,000 bytes (T-0524).** `pictures` on `main` was red three times in a day on the same screenshot timeout (runs 52407647113, 52478878508, 52496622811): **T-0526** (new, C-2436). Ready: T-0504 (OP-7 by hand), T-0524, T-0526.

> **Status note (R-20261229-0122-synthesizer, 2026-12-29).** Merged: T-0475. **No headline changed.** No part or run that cad places carries a coordinate of its own in `demo/components.json`; typing one fails `demo/build.py --check` (`demo/stated_once.py`; the table is `same_part` now). ADR-0023 Amendment 2: OP-5 reads "no position is typed twice"; nine parts without an instance in cad's manifest stay typed in two places, held equal by `lanes/mech/base_layout.py`. T-0458 (sys) found this report's "What it does not show yet" stale: T-0504. Proposed, not tasks: the track pinion and the reach belt into `same_part`; `cad_sync.py` copying the eight base parts and the track's home switch. Ready: T-0501, T-0504.

> **Status note (R-20261228-1511-synthesizer, 2026-12-28, afternoon).** Merged: T-0440, T-0444, T-0490, T-0495. **No headline changed.** The playground has a plug to pull, a starter that grows from two columns to three through the app's own job and a person's six steps, and a choice of fault rates, each with its evidence tag (T-0440): nothing is left of Tyler's list of 2026-12-24. The page draws the cables on the cart and the lift along the ways `lanes/elec/scripts/cable_runs.py` keeps clear, held within 2.0 mm by `demo/tests/test_components.py` (T-0444): moving a way there turns `demo` red until `demo/components.json` follows. The browser tests run on a kept copy of Pyodide and ask nothing of the CDN; a daily workflow `demo cdn` opens the published playground (T-0490). `build` takes about 13 min of its 35 (T-0495): a new walk-through test takes the fixture `built` from `demo/tests/conftest.py` and never runs `build.py` whole. **The page is at 2.93 MB of ADR-0026's 3 MB.** `cad / build` is now the workflow's longest job. Ready: T-0475, T-0501 (take a column off in the playground).

> **Status note (R-20261228-0458-synthesizer, 2026-12-28).** Merged: T-0438, T-0439. **No headline changed.** The playground takes a pasted decklist (Moxfield's export or plain lines, read by the service's own `decklist.py`) and keeps its machine in the visitor's browser over a reload; a tab closed with a card in the air comes back as after a power cut. Of Tyler's request of 2026-12-24 one task is left: T-0440. The `demo` check goes red when Pyodide or its OpenCV does not load from the CDN: **T-0490 (P2)**. `build` took 29 of its 35 min on one run; `pictures` was red twice on `main` on 2026-12-28 and green on the next run.

> **Status note (R-20261227-0530-synthesizer, 2026-12-27).** Merged: T-0334. **No headline changed.** The step "Two bins in" shows the printed prop P-011 stood on the bottom bin and slid out at the back; `demo/grow.json` has a list `tools` (a manifest piece with no place in the machine, drawn and checked only between its first and last move) and `join_check.py` moves cad's solid along the poses the page plays. The page was 2.90 MB of 3 before T-0472's two meshes: about 0.08 MB left. The advisory job `blueprint-diff` and `pictures` time out on a screenshot now and then (re-run). Ready: T-0438, T-0439, T-0444, T-0475. Waiting: T-0440 (on T-0479, app: the built app cannot start "Add a column").

> **Status note (R-20261226-1734-synthesizer, 2026-12-26, evening).** No demo task merged. **No headline changed.** The page shows the bridge and the new bin edges (T-0465) and the new bought models (T-0453); it has 0.11 MB left of ADR-0026's 3 MB. `collide` holds the first build's way of putting the top rail on and has 20 min (T-0326). **The `order point` job at 606bfbf1 (run 51983566354) reads OP-6 met and OP-5 not met: 29 entries in `stated_twice`, which no task held; T-0475 (new, C-2152).** The `pictures` job timed out on `main` twice today (runs 51976645654, 51983278152; the second re-run once); the page itself deployed both times. Ready: T-0334, T-0438, T-0439, T-0440, T-0444, T-0475.

> **Status note (R-20261226-0603-synthesizer, 2026-12-26).** Merged: T-0303. **No headline changed.** `demo.yml`'s `build` job builds the three guides into the site under `/guide/` (`demo/guide/`, pinned by `requirements.txt`); the walk-through and the playground link to them. The guides' drafts are public and follow `main` (C-2098); a guide that does not build, or a dead link, stops the whole deploy and the site keeps its last version (C-2099). Deploy green on `main` at 3e56d27d (run 51899757551); nobody has opened the address from a session. **Proposed, no task: the `pictures` job on `main` sometimes times out at `demo/preview.py` line 101** (inbox). Pictures `A-9.4`, `A-10.4`, `A-10.12` are not rendered, and `A-9.*` to `A-24.*` are now `A-11.*` to `A-26.*` (T-0461). T-0465 (cad) will change two bins: `python3 demo/cad_sync.py` after it. Ready: T-0334, T-0438, T-0439, T-0440, T-0444.

> **Status note (R-20261225-1850-synthesizer, 2026-12-25, evening).** Merged: T-0218, T-0222. **No headline changed.** The page's Conflicts list is empty and true; every drawn wire names its register row; `demo/build.py` rejects a noted conflict that names a part that is gone. The collision sweep fails when a component or cad instance is neither moved, standing, nor in `NOT_SWEPT` with a reason; the three tray switches are obstacles now; `collide.json` carries `drawn_retriever`, `bought_obstacles`, `interferences`, `accepted` for OP-6 (C-2041 to C-2043). `collide` takes 7 to 11 min; its limit stays 15. The wires and tubes on the retriever are not swept, and the page's lift cables pass through the top guide rail until T-0444. Ready: T-0444, T-0438, T-0439, T-0440, T-0303, T-0334.

> **Status note (R-20261225-0847-worker-T-0218, 2026-12-25).** The page's words follow the register again: the two noted conflicts were
> settled and are gone, five wires and cables name the rows bought for them, the lift's home switch is drawn with its lever on
> the ceiling, a click on a shaft says which way it turns, and every printed piece has a name. No headline changed.

> **Status note (R-20261225-0748-synthesizer, 2026-12-25).** Merged: T-0436, T-0437. **Headline decision 6 (the playground) amended by ADR-0030 Amendment 1: its cards are real printings** of the three decklists, cut from the published recognition index (pinned by sha256); each picture is loaded by the visitor's browser from Scryfall, none is in the repository or `demo/dist`; the page carries Wizards' Fan Content notice and a Scryfall credit (C-1971 to C-1980). The playground asks which machine to switch on: new, 800 cards or 2,000 (`demo/play/filled.py`, `VM.saved`, `VM.restore`; C-2001 to C-2004); a filled machine has nothing in Review. `demo.yml`'s `build` may take 35 min. The two tests that load Scryfall's pictures skip when it does not answer (C-1977). Ready: T-0438 (also holds the playground's confirm in its browser test), T-0439, T-0440, T-0444, T-0218, T-0222, T-0303, T-0334.

> **Status note (R-20261224-2343-synthesizer, 2026-12-24, late).** Merged for this lane by a human-assist session, not a worker: ADR-0030 (#539) and its follow-ups as tasks (#544). **Headline decision 6 added: the playground** (Tyler's request of 2026-12-24, his words in `human/REVIEW.md` section 0 item 10). T-0436 (real cards, P1, in progress #549), T-0437 to T-0440 and T-0444 (the drawn cables through four pieces, from T-0422) are its tasks. The walk-through follows cad: the reach's and the lift's home switches, the opened lintel and three tray wire pairs, the board tray's screws and the cord bung are on the page built at 888c2b1a.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

> **Status note (R-20261222-1112-synthesizer, 2026-12-22).** Merged: T-0171. **Headline decision 5 added: the replay opens with the wall growing** (Tyler's O-5): the 2 × 2 starter counts itself, a column goes on in six steps, the cap goes back one column out, the machine runs to it and counts three. Poses are stated once in `demo/grow.json`, swept against cad's solids by `simulation/blueprint/join_check.py` in `collide`, and held to cad's add-on unit by `demo/build.py --check`; any new piece of the add-on or the cap must be named in that file (the cover reeds and the cap's magnet already are). The report was not ticked, so nothing was unticked. The page shows an order that can be done; ADR-0027 section 3's cannot with the parts as drawn (T-0310, cad). **The page weighs 2.44 MB of the unchanged 3 MB** (16-bit triangle indices, T-0270), so no task is held by the budget. `demo.yml`'s `build` limit is 20 min (T-0307). Proposed, not tasks: a README picture of the column going on; a four-column replay. Ready: T-0218, T-0222, T-0303.

> **Status note (R-20261222-0540-worker-T-0171, 2026-12-22).** Tyler's O-5 is on the page: **the replay opens with a 2 × 2
> starter that grows by a 1 × 2 column** (headline 5, new). The person's six steps are swept with cad's solids in CI
> (`simulation/blueprint/join_check.py`), which found that the last joint frame must come off before the new bins go in and
> that the end cap comes off sideways in one piece; ADR-0027 section 3 says otherwise (cad, proposed). The replay is 250 frames and 7 min 42 s
> of machine time `[derived from assumed]`, 2 min 22 s of it the new act. Frames carry only what changed, which
> takes about 0.08 MB off the page; T-0270 (16-bit indices) merged after this was measured, so read the size from `demo` / `build`.

> **Status note (R-20261222-0510-synth, 2026-12-22).** Merged: T-0271. **The page's "conflicts in cad" are the collision sweep's own `ACCEPTED` table**, copied by `demo/cad_sync.py` and held by a test; the coarse second sweep and its four false notes are gone, and the page's text takes the wall's length, the tower, the end cap and the rail pieces from cad (`drawn_wall()`). `cad_sync.py` no longer warns about a part in the retriever's path: `collide` is the only check. **The page weighs 2.96 MB of ADR-0026 decision 6's 3.0 MB**; T-0270's rework (cad) decides the budget, and until it merges any task that adds parts can fail `demo` / `build`. No headline changed. Ready: T-0171 (unblocked by T-0192), T-0218 (amended: the Z home switch from cad's cradle), T-0222, T-0303.

> **Status note (R-20261214-1504-synth, 2026-12-14).** Merged: T-0262. **The guide pages are built in CI (`demo/guide/build_guide.py`, workflow `guide pages`) and published as release `guide-20261213`**; a broken link, a missing step or picture, raw HTML or a Markdown image fails the build. No headline changed. Not pinned by the install yet (fw, T-0299); every page says "Picture not drawn yet" (proposed). In progress: T-0271 (#356). Ready: T-0218, T-0222, T-0303 (the pages beside the demo on GitHub Pages). Waiting: T-0171 (on T-0192).

> **Status note (R-20261211-0624-synth, 2026-12-11).** Merged: T-0152 (the rework), passed. **The blueprint has a Covers off control**: eight covers, one at a time, on the poses `bin_shell.verify()` checks, with the magnet count and take-off forces tagged; 76 page tests. Next: T-0218, T-0222, T-0262 (publish the guide pages).

> **Status note (R-20261210-2348-synth, 2026-12-11).** T-0152 (the covers coming off) was reviewed and sent back: the path, the magnets and the text hold, but its own new browser test fails every run and the `demo` check is red (#270 closed; rework starts from `task/T-0152`). Nothing merged in this lane.

> **Status note (R-20261209-2107-worker-T-0151, 2026-12-09).** The lift drive and the track pinion are real parts: the
> T8 screw and the coupler are drawn as themselves and **turn with the lift** (8 mm a turn, `machine.cfg`), the T8
> nut and the KHK pinion are models; the track belt and its idler are gone (ADR-0027), with their two accepted
> conflicts. Omron's D2F drawing was read on a CI runner: OP and FP are measured at the tip of the
> 12.8 mm lever, from the holes' centre line, which sits 1.5 mm above the case's base (the "(10.8)" runs from the left
> hole's centre to the tip; corrected in review, R-20261210-1249-synth). A Z home lever trips 1.8 mm over its case at
> nominal OP and anywhere from 0.3 to 3.3 mm over the tolerance: its 1.9 mm is not reliably untripped, it needs about 4 mm or a top-only seat. A click on a lever now names
> its switch. **The 25 mm T8 nut has 23.84 mm of room along the screw** over the full travel: it cannot be seated
> on cad's arm without meeting the coupler or the upper tower segment, so its accepted conflict stays, now owned by
> T-0190 (cad redraws the arm), with the choice of nut or room proposed to mech (finding T-0151). 26 of the 56 bought parts are models (after the merge with main). Rework (R-20261210-1430-worker-T-0151): the switches are the compact-solder (-D) terminal, so their lugs stand 0.9 mm below the case, not 3.5; the tray switch's pocket, window and plug run 1.15 mm further out for the lever's tip and its lug shaft is 1.2 mm wider; with the read datum the tray nose's drawn range does not trip every switch, which is mech's to redo (section_check part 14). No headline changed.

> **Status note (R-20261209-2207-synth, 2026-12-09).** Merged: T-0145. **The touch screen is a real part on the blueprint** (S-043 and S-056, no longer excluded) and its glass shows the app's Home redrawn from the replay at every frame; the "no screen" texts and their test are gone; the false `display_cable` conflict is gone (the cable is checked piece by piece). The replay retrieves a third card from the front row, so it shows a real draw-back, checked by geometry. With T-0182 the page no longer shows a tray pop, and with T-0177 it shows by-column ids. T-0218 amended (Z home switch into its cradle, the `tray_release` label). T-0151 is in progress (#251). Calls C-715 to C-720.

> **Status note (R-20261209-1644-worker-T-0145, 2026-12-09).** Decision 4 is done: the screen is a real part on the page,
> linked to register rows S-043 (display) and S-056 (cable), and its glass shows the app's Home as the replay goes (what it
> is doing, how far, the trays, the two Stop buttons). The phone stays on the table as the other way in, without the "no
> screen" tag, and the test that held that tag is replaced by one that the screen is drawn. The false conflict "display_cable
> in the beam band" is gone: the cable is checked piece by piece. The replay now retrieves a third card, from the front row,
> so it shows the travel rule's draw-back (203 frames, 5 min 24 s). Counts below are today's.

> **Status note (R-20261209-1642-synth, 2026-12-09).** Merged: T-0135. **The collision sweep moves the retriever's drawn parts and bought parts (63 boxes and a held card) against 115 fixed obstacles, bought parts and placeholders included: 5,663 moves, 8,537 swept boxes, 156 s in CI `[derived from assumed]`.** It is green with **seven accepted conflicts**, each owned by a task and each failing the job the moment it stops happening: the track belt and idler placeholders and the T8 nut against the tower (T-0151), three concept tray switches under a held card (T-0182), the base umbilical in the trough under the cart (T-0183). The synthesizer merged `main` into the branch and dropped six spring entries T-0134 had made stale. Review: 5 of 7 mutations caught; leaving the cup, or every moving component, out of the sweep is not caught (T-0222). OP-6 is not met while the list is not empty. No headline changed.

> **Status note (R-20261209-1540-synth, 2026-12-09).** Merged: T-0134 (the note below is the worker's). Review counted from the built page: 55 bought parts and 22 runs; 35 placed from cad (32 designed, 3 concept); 11 conflicts; 21 models; every `bom_id` matches its register row's description. Stale words it left on the page (a conflict entry naming the deleted tray springs, `w-track-motor` still S-026, two "No BOM row" notes): T-0218. T-0135 (the sweep with bought parts) is in progress.

> **Status note (R-20261209-1450-worker-T-0134, 2026-12-09).** Counts corrected to the page at this commit (the review
> of T-0110 asked for 28 / 31 / 18; three merges since moved them: the figures below are today's, from `build.py`). The
> cable chains now lie in the rooms cad gives them, and nothing is stated in two places any more. Every drawn part with a
> register row names it (rails and mast S-023, chains S-039, motors S-026 / S-047 / S-048, reach parts S-045 / S-046 /
> S-052 / S-053 / S-054, sensor S-049, pinion S-044); the six tray springs are gone with the tray pop. Decision 4 is
> Tyler's override O-2: the machine has a screen.

> **Status note (R-20261205-1624-synth, 2026-12-05).** Merged: T-0133 (below). Review: the D2F hole datum is assumed and doubted, a click on a lever names nothing (T-0151). The covers stand in the blueprint (T-0124); showing them come off is T-0152.

> **Status note (R-20261205-1524-worker, T-0133, 2026-12-05).** The second family is on the page: the seven Omron
> D2F-01FL switches and the eight S-016 springs are drawn from models in `cad/bought/` (case, holes, lugs and a lever
> that is its own body; a 25-coil spring), and they move only by the twin's frames: the cup switch's lever is pressed
> while `down`, a tray switch's while its tray is home, the three home switches' in the HOME frame; the plunger springs
> are 1 mm shorter on a stack, the tray springs lengthen with the tray's slide up to free. A part that only
> `demo/components.json` places can now name a `model` (ADR-0026 decision 4). 21 of the 57 bought parts are models;
> 36 parts and 22 runs are still envelopes (table below).

> **Status note (R-20261205-1516-synth, 2026-12-05).** Merged: T-0111 (the page is loaded and clicked in headless Chromium in CI, 47 tests; every `[verified]` tag in the inventory cites a page and a date) and T-0132 (the job that writes pictures no longer runs pull-request code; pins; a weekly prune). Follow-ups: T-0148, T-0145 (the screen), T-0135 (now ready).

> **Status note (R-20261205-0846-worker-demo, T-0111).** No headline decision changes. The page is now tested in CI
> (load and click), `[verified]` means a page and a date for that exact part (enforced), and 17 envelopes were
> looked up; the counts below are the file's. The phone and its no-screen test still wait on ADR-0025 (T-0125).

> **Status note (R-20261205-0802-synth, 2026-12-05).** Merged this run: T-0083 (CI renders the pictures and comments before/after on pull requests), T-0110 (bought parts take their place from cad through `demo/cad_positions.json`), T-0127 (ADR-0026; motors, rails and mast as real models). Review notes for T-0134: the cable loops are still stated twice; the counts below disagree (28 designed, 31 placed from cad; 18 conflicts, not 11); "adding a screen" is no longer a re-approval item (O-2). T-0132 narrows the write token in `blueprint-diff`.

> **Status note (R-20261205-0220-worker, T-0127, 2026-12-05).** Headline decision 1 is rewritten for Tyler's override
> O-4: bought parts are drawn as they really are, from their datasheets ([ADR-0026](../../docs/decisions/ADR-0026-lifelike-parts-in-the-blueprint.md)).
> The first family is on the page: both rails and the mast with the real V-slot section, and the three motors with
> their shafts, which turn as the axes move. The other 51 bought parts are still envelopes; finding T-0127 lists them
> by family with a task each. The note below is answered by this one except for the screen (T-0125).

> **Status note (R-20261205-0156-synth, 2026-12-05).** Tyler overrode this report's decision to draw bought parts as
> plain boxes (C-110): "All components should be a visually similar and functional to real life as possible. This is a
> integration env that shows the real dimensions of the pieces and the functionality" (O-4, `human/REVIEW.md` section
> 0). T-0127 chooses the method (ADR-0026) and rewrites that decision. He also asked for a screen on the machine (O-2,
> T-0125): the "no screen" phone note is out of date. Merged this run: the page is drawn from cad's meshes (T-0080)
> and a collision sweep of every move runs in CI (T-0081). The retriever is still eleven hatched boxes until T-0112.

> **Status note (R-20261205-0150-worker, T-0110).** The three points the synthesizer raised are folded in: cad's
> positions now win (decision 2, rewritten); "designed" has one meaning, drawn in `cad/` (`demo/README.md`); on cad's
> rail heights conflict 1 is gone (4.0 mm between the lift screw and the top guide rail) and conflict 2 stands
> (6.5 mm overlap). The tag counts are corrected by T-0111 (below).

## Summary

This lane delivers the blueprint: the 3D page at the top of the README that shows what the whole machine is, what it
does step by step, how every piece meets every other, and how settled each piece is. It shows the full build of the
3 × 2 wall: the printed enclosure and the working replay, plus 56 bought and electrical parts and 34 wire, belt, tube,
cord and chain runs, each in place, moving with its axis, and identifiable by a click. 42 of the 56 parts take their
place from cad, all designed (the track motor and its pinion among them); the other 14 are placed by this lane, concept.
The screen's glass shows the app's Home, redrawn from each frame of the replay.
**The page's "Conflicts reported" list is empty (T-0218):** no overlap, no part that does not fit cad's box, no part
stated in two places, no accepted exception in the collision sweep, and the last two noted conflicts had been settled
(the strips' places by ADR-0013 Amendment 1, the quantities by the register). Glare on a real card is still unmeasured (B-001).

## Headline decisions

### 1. Bought parts are drawn as they really are (ADR-0026; was "coloured envelopes", overridden by Tyler)

Chosen: every bought part gets a model of its real outline at its real size, written as code in `cad/bought/` from
the dimensions its maker publishes, each one tagged with the page it was read from; what no page states is marked
`[assumed]` in the model. cad's manifest places the model in the box it already states for the part, and the page
draws it like any printed piece. A part of the model that moves in real life is a body of its own and moves on the
page only when the twin's replay says so (a motor's shaft turns by the axis' travel over the firmware's travel per
turn). How settled a part's *place* is no longer shows as a box: it shows in the Fidelity view, on the click card
and in the Conflicts list. Why: Tyler, 2026-12-05: "All components should be a visually similar and functional to
real life as possible. This is a integration env that shows the real dimensions of the pieces and the functionality";
and a box hides the features that collide (a motor's 24 mm of shaft). Done so far: the 2020 V-slot rails and mast,
and the NEMA 17 motors (9 of the manifest's parts, T-0127); the D2F switches and S-016 springs (15 parts that only
`demo/components.json` places, T-0133); the boards and the power parts (T-0535); the air parts (T-0536); the rest are in the family table below. Evidence:
`cad/bought/`, `cad/tests/test_bought.py`, `demo/tests/test_assembly_page.py`, `demo/tests/test_models.py`. Judgment call? yes: models written
from datasheets rather than the makers' CAD files (no licence question, small, reproducible; ADR-0026 gives the cost
to switch), and the level of detail (outline and mating features; no threads, lettering or insides).

### 2. Every position is stated once: cad's where cad places a part, this lane's otherwise

Chosen: where cad places a part (its assembly manifest, or the retriever's envelopes from T-0068), the blueprint
takes the position, the axis and the fidelity from cad through the generated `demo/cad_positions.json`; the
inventory only says which box of cad's a part sits in and how. 42 of the 56 bought parts are placed that way, and four
of the 34 runs (the reach belt and the three cable loops, whose chain stretch must lie in cad's room for it, T-0134); the
other 14 parts (the electronics and air parts in the bases, the supplies, the X home switch) stay in `demo/components.json`.
A part's level follows cad's word for its place: in a room the manifest calls placeholder it is concept, never designed
(T-0134). One
frame: cad's wall frame, 247 mm deep (T-0110). Why: two files disagreed by up to 22 mm. Evidence: `build.py --check`
fails if the inventory states a different position, axis or fidelity than cad (tests in `demo/tests`); the
`cad-positions` CI job fails if the generated file is stale. Judgment call? yes: for the retriever the envelopes win
over the manifest's older ADR-0016 placeholders, until cad registers them (T-0112).

### 3. The demo lane places what nobody has placed, and says so

Chosen: where no lane has decided a position, this lane picks one, marks it `concept`, names the task that will
replace it, and reports what does not fit. Why: ADR-0014 and the lane charter ("show, don't decide"). Evidence:
finding T-0103, "Judgment calls" and "Conflicts". Judgment call? yes, each placement (listed in the finding).

### 4. A screen on the tower (Tyler's override O-2; was "no screen")

Chosen: the touch screen ADR-0025 puts on the lift tower's front is drawn from cad's assembly (T-0144) as register rows
S-043 and S-056, and its glass shows the app's Home as the panel lays it out (`software/app/wireframes.html`), redrawn
from what the replay is doing at each frame (T-0145). The phone on the table stays as the other way in. Why: Tyler,
2026-12-05 (O-2, `human/REVIEW.md` section 0). Judgment call? The screen is Tyler's; what its glass shows on the page
(a live Home rather than a still) is this lane's (finding T-0145).

### 5. The replay opens with the wall growing (Tyler's override O-5)

Chosen: before any card is filed, the page shows the 2 × 2 starter alone, a person adding a 1 × 2 column in six steps,
the end cap going back one column further out, and the machine running to it and counting. A panel states the count and
the room before and after: 2 columns and 1,700 cards, then 3 and 2,900 `[derived from assumed: 100 cards a pocket]`.
Every piece follows poses stated once in `demo/grow.json` and checked against cad's solids in CI, so the page cannot
show a step that passes one part through another; where a latch, leaf or snap bends, the file says so. Why: Tyler,
2026-12-05 (O-5), and ADR-0027 is not done as a headline until the blueprint shows it. Evidence: finding T-0171,
`simulation/blueprint/test_join_check.py`, `demo/tests/test_grow_in_browser.py`. Judgment call? yes: that it comes
first, and that it shows the order the drawing allows rather than ADR-0027's.

### 6. The playground: the machine can be used in the browser (ADR-0030; Tyler's request of 2026-12-24)

Chosen: a second page, `play/`, behind a Walk-through / Playground switch at the top right. The repository's own service
runs on the twin in the visitor's browser (Pyodide), nothing scripted and nothing mocked; a person acts on the twin
(trays, cards, a lid), never on the service; the phone in the page shows the product's app (`software/app/web`), the
one the Pi serves. Cards are real printings of three decklists, their pictures loaded from Scryfall by the visitor's
browser (ADR-0030 Amendment 1, T-0436); the visitor chooses a new machine or one filled with 800 or 2,000 cards (T-0437). Why: Tyler asked to use the
machine before building it. Evidence: ADR-0030, `demo/play/README.md`, the `demo` workflow's browser test (a whole
session). Judgment call? yes, all of ADR-0030's "Decision": its own page and not a mode of the replay, polling once a
second, real card pictures on the published page (C-1971), the filled machines' sizes (C-2001 to C-2004).

## What the blueprint shows now

- The starter growing by a column and counting itself (decision 5), then the twin's replay of filing and retrieval, with the enclosure Closed, X-ray or off.
- Motion: the three steppers, track rail and top guide rail, the cart
  plate and its four wheels, the mast column, lift motor, coupler, leadscrew and nut, the lift carriage plate and its
  four wheels, the beam with its MGN7H rail, the reach motor, pulley, idler and belt, the track pinion, and the head's spring.
- Electronics, power, pneumatics, camera: control board, Pi and its card, camera, two light strips with their leads,
  the lights regulator (S-057), pump, valve, tee, vacuum sensor (the SparkFun board, S-049), cup and fitting, the valve's two
  fittings, the 24 V adapter outside with its mains cord, the DC jack, the Pi's wall plug.
- Switches: X, Y and Z home, cup contact, three tray-seated switches.
- Runs: 24 V, USB, camera cable, I2C, lights, pump, valve, track motor, home switch, the trays-seated loop, five
  tube segments, and the three moving loops (track, mast, beam), each lying in the room cad gives it.
- Views: seven categories on and off; exploded; click to identify (BOM id, lane, source, fidelity, evidence, conflicts).

## Bought parts by family (ADR-0026; from finding T-0127, updated by T-0133 and T-0134)

| # | Family | Parts | Drawn as | Moves on the page by | Task |
| --- | --- | --- | --- | --- | --- |
| 0 | Rails, mast, motors | 6 (2 rails, mast: S-023; lift and track NEMA 17, reach NEMA 11) | **models** (`vslot2020`, `nema17`, `nema17_39`, `nema11`) | shafts turn with their axis, in a stated sense | T-0127, T-0168, done |
| 1 | Micro switches | 7 (X, Y, Z home, cup, 3 tray seated; S-015) | **models** (`d2f`): case, holes, lugs, lever | lever: `down` (cup), tray `slide` 0 (trays), HOME frame (X and Y home); Z home stands at one angle | T-0133, T-0218, done |
| 2 | Springs | 1 (plunger; S-016; the second is a spare) | **models** (`s016`): 25.48 coils | length: −1 mm on `down` | T-0133, done |
| 3 | Reach drive and roller | 6 (reach rail, pulley, tip idler, roller pin, two roller bearings) | **models** (`mgn7`, `gt2_16t`, `f623zz`, `dowel`, `mr52zz`) | with the lift and reach | T-0168, T-0147, done |
| 4 | Track drive | 1 part (pinion, S-044); belt and idler removed (ADR-0027) | **model** (`khk_ss1_20a`), with this lane's plain cylinder drawn over it | turns with the track motor's shaft | T-0151, T-0190, done but for the cylinder |
| 5 | V-wheel gantries | 10 (2 plates, 8 wheels) | **models** (`v_wheel`; the plates in `retriever_envelope.py`) | with the cart and the lift; the wheels do not roll | T-0453, done |
| 6 | Leadscrew | 3 (screw S-020, coupler S-025, nut S-021) | **models** (`t8_screw`, `coupler_5x8`, `t8_nut`) | screw and coupler turn with the lift, 8 mm a turn | T-0151, done |
| 7 | Air parts | 8 (cup, fitting, tee, vacuum sensor, pump, valve, the valve's two fittings) | **models** (`fsga11`, `kq2h04_m5a`, `kq2h03_32a`, `kq2t04`, `sen16476`; `kvp04` and `ev3`, sizes published, the pump's ports `[assumed]` until B-002) | cup and fitting with the head | T-0536, T-0555, T-0563, done |
| 8 | Boards, camera, light, screen | 11 | **models**: camera, 2 light strips, camera cable, screen, display cable; Pi (`pi4b`), its card (`microsd`), control board (`skr_mini_e3`), lights regulator (`ddr15g5`), DC jack (`dc_jack_335_373`, body `[assumed]`) | the station's light comes on | T-0217, T-0144, T-0274, T-0535, done |
| 9 | Power outside | 2 (24 V adapter, Pi's supply) | **models** (`gst90a24`, `pi_supply_15w`) | — | T-0535, done |
| 10 | Beam flat | 1 | **model**: cad's drawn flat | with the lift | T-0168, done |
| 11 | Cable chains and what runs in them | 3 runs | **models** of both chains (`drag_chain`), a line inside each; the third loop lies on the beam and has no chain | the links roll with their axis | T-0406, T-0445, done |
| 12 | Wires, cords, tubes, belt | 31 runs (20 wires, 3 cords, 7 tubes, the reach belt) | lines at the run's diameter; the belt is cad's model too, with the line over it | those on the retriever follow it | T-0444, done |

All 56 bought parts are models; none is a box any more (T-0536, T-0555). The page
draws 199 instances of cad's 101 parts, all designed, and places 57 bought parts and 33 runs, 43 of the parts where cad has
them ([`demo` run 52504518018](https://github.com/TylerGauntlett/magic-slot/actions/runs/52504518018), `main` at 9678afac, 2026-12-29, before T-0535, which changes no count here but the models', and before T-0555, which added two parts and one run; the file holds 56 parts, 42 of them placed from cad, and 34 runs since T-0560; which parts are models is counted from `demo/build.py`'s own data, not printed there).

## What it does not show yet

Checked line by line against `main` on 2026-12-29 (T-0504).

**Part of a headline decision:**

- None since T-0536, which drew the last six of the bought parts placed here as they are (decision 1 above; ADR-0026, Tyler's O-4).

**Details, not headline decisions:**

- The pump's ports and the lengths of its parts are `[assumed]` until B-002: its maker publishes the outside box only (T-0536).
- The beam's tube loop does not roll: its big turn is drawn where it is with the head at the front, so with the head at home its right side is
  drawn longer than the tube is (finding T-0558).
- Heights on the control board, the DC jack's body and the Pi's microSD slot are `[assumed]` in their models: no page read gives them (T-0535).
- The lights regulator's DIN-rail feet and the Pi's sockets stand outside the boxes the collision sweep keeps for them, by up to 3.9 mm
  (finding T-0535: no move comes near either).
- Motions of parts that are drawn: the V-wheels do not roll, the reach pulley does not turn and its belt does not run, the
  cup does not shorten on a pile, the pump and valve do not show when they run.
- The home switches' true state: the X and Y levers are pressed in the HOME frame only and the Z lever stands at one angle,
  because the twin's frames do not carry it (proposed to `sim`, finding T-0218).
- The track pinion and the reach belt are drawn twice, cad's model under this lane's plain cylinder and line (proposed,
  finding T-0475).
- Screws, nuts, ties, small connectors and the spare length of the USB cable: left out by name, each with its reason, in
  `demo/components.json`. A pair of wires is one line.
- The pump's seat (T-0413, waits on B-002). The cover wire's channels in the bases and the plug's pocket are drawn since T-0309.
- The collision sweep moves the parts, not the wires and tubes on the retriever; `lanes/elec/scripts/cable_runs.py`
  checks the cables' ways (proposed, finding T-0222).
  The five air tubes that stand still are set against every drawn part, and their bends against the maker's 10 mm, by
  `simulation/blueprint/tubes.py` in CI (T-0564), and they stand as obstacles in the sweep of every move (T-0609). The same script sets the 17 wires and
  cords that stand still against the same parts (T-0610); their bends are not checked, because no cable's least radius has been read, they are
  not set against each other, and they are in no sweep.

## Free to change without re-approval

Any position, size or routing in `components.json`; a model's `[assumed]` dimensions, its colour and which way a
shaft points until cad seats the motor; colours, offsets of the exploded view, page layout; which checks
`build.py --check` makes, as long as the BOM coverage check stays.

## Would need re-approval

Going back to boxes for bought parts, or drawing one from a maker's CAD file (ADR-0026); moving a part on the page by anything but the twin's state; dropping the
BOM coverage check or the conflicts list; moving the positions out of the repo's single stated place.

## Supporting ADRs and findings

- [ADR-0017](../../docs/decisions/ADR-0017-demo-is-the-blueprint.md), [ADR-0022](../../docs/decisions/ADR-0022-demo-lane.md)
- [ADR-0026](../../docs/decisions/ADR-0026-lifelike-parts-in-the-blueprint.md) and [finding T-0127](findings/T-0127.md): how bought parts are drawn, what "functional" means per kind of part, the families still to do
- [Finding T-0103](findings/T-0103.md): the inventory, the conflicts, the judgment calls
- [`demo/README.md`](../../demo/README.md), [`demo/components.json`](../../demo/components.json)

## What is proven, and how

- Every row of `release/bom/bom.csv` is drawn or excluded with a reason: `build.py --check` in the `demo` workflow.
- Each check bites: `demo/tests/test_components.py` (43 tests), most of them breaking a copy of the inventory; an interfaces-index row with two
  owners fails too (T-0504). Since T-0111 the
  `demo` workflow runs every test in `demo/tests`, including the page in headless Chromium: no console error, and a
  real click on a bought part and on a printed piece identifies it.
- 50 of 90 envelopes rest on a looked-up page (`[verified`); 40 are `[assumed]` (T-0111: every `[verified]` tag now cites the page and the date, and a test holds this sentence to the file). No position is proven: nothing has been built.

## Judgment calls

See finding T-0103: the envelope style and every placement nobody had decided (17 calls in its table).

## Waiting on the physical world

Nothing blocks this lane. B-002 will give the pump's and valve's real sizes (the seller publishes none); every
placement of a bought part turns from `designed` to `proven` only when the bench or the built machine confirms it.
