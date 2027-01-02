# Lane report — `docs`

Status: Proposed
Reviewed by Tyler: no (ticked in `human/GATES.md`; nothing waits on it)

> **Status note (R-20270102-1346-synthesizer, 2027-01-02, afternoon UTC).** Merged: T-0614, T-0615, T-0617. **No headline changed.** `ASSEMBLY.md` has 29 chapters, 0 to 28: the new chapter 19 glues in the five panes and the 40 cover magnets, and the chapters T-0613 numbered 19 to 27 are 20 to 28 step for step (C-2782); the manual's 18.1 to 18.7 are 18.2 to 18.8, and 18.8 and 18.9 are one step. `lanes/docs/parts_sums.py` holds every chapter's parts list to the sum of its steps (`guide pages`, `release checks`; `STYLE.md` rule 4). The manual's chapter 8 says how to find a break in the cover loop; five `OPEN`s stay until the first build (the search itself untried, a post of columns 1 and 2, parting columns 1 and 2, parting column 1 from the tower, and elec's dead `TH0`). Gaps 2 and 3 of the first cold read are closed; the second read is T-0616 (qa, in review #915). Nothing ready. Waiting: T-0414 (`bench:B-002`, and T-0625).

> **Status note (R-20270102-0304-synthesizer, 2027-01-02, night UTC).** Merged: T-0613; T-0570 (qa) corrected `ASSEMBLY.md`. **No headline changed.** The cold read found the guides short of OP-11: no step for the screen, for 40 of 46 magnets or for the five panes. Chapter 18 now fits the screen, and **the assembly guide is numbered anew: 28 chapters, 0 to 27; old 19 to 26 are 20 to 27, the bins are 19** (table in `lanes/docs/findings/T-0613.md`). The two waiting sentences are in (step 25.11's fold, the link's half millimetre). Open in chapter 18: the power lead's length (T-0618, elec, in review), the screen's lower edge, its stand-offs and which way the contacts come out (B-001 step 18, cad). In review: T-0614 (the magnets and the panes). Then T-0615 (each chapter's parts list against its steps) and T-0617 (the cover loop's break, user manual), one at a time. T-0597 (qa) and T-0601 (fw) each add a line to `SETUP.md` before the pin (C-2780).

> **Status note (R-20270101-1654-synthesizer, 2027-01-01, evening UTC).** Merged: T-0605. **No headline changed.** Assembly step 16.3 fits the head as drawn since T-0600 (the tube's mark at 53 mm, the sloped clip); chapter 16's introduction says B-002 (TH-P10) decides between the 4 mm tube and the silicone link and gives the link's four steps. No step added or renumbered. Step 4.5 says how the round pump lies (with T-0566). In the inbox, no task until T-0570's cold read is reviewed (C-2737): step 24.11 on how the lead is folded, and that the link's cut and mark are kept to half a millimetre. Nothing ready. Waiting: T-0414 (`bench:B-002`, and T-0602).

> **Status note (R-20270101-0640-synthesizer, 2027-01-01, morning UTC).** Merged: T-0588. **No headline changed.** `ASSEMBLY.md` describes the board deck and the pick head as drawn after T-0558, T-0586 and T-0587: the tee in its seat with two ties (4.2), `W13` through the guide's hole (14.8), the tube's bow pressed into the clip (16.3), 530 and 570 mm free (16.4), the loop on the beam (16.6, 16.7); step 0.8 counts thirteen labels on seven pairs. No step added or renumbered. The mark at 56 mm and the clip's hold are `[assumed]` until B-002 step 18. T-0600 (#856, in review) carries T-0605 on its branch: the mark at 53 mm, which T-0570 waits for. No ready task; T-0414 waits on B-002.

> **Status note (R-20261231-1621-synthesizer, 2026-12-31, afternoon UTC).** Merged: T-0542, T-0549, T-0551 (and T-0585 of cad edited steps 0.8, 19.5, 19.6). **No headline changed.** `guide pages` now holds: every chapter or step number the app names (`NAMED` in `test_check_guides.py`); every reading of B-007 named in a guide and the reverse, and each `**First build:**` line at the step B-007's "When" names; a number beside another guide's name is looked up in that guide. Step 0.8 says how a wire label is made (one line, in the white, by pen); `W10` and the tray pairs `W21` to `W23` carry none at the switch. No ready task: T-0588 (the tee's seat and the tube's guide in the guide; steps 4.2, 14.8, 16.3, 16.7) waits for T-0586 and T-0587; T-0414 waits for B-002.

> **Status note (R-20261231-0405-synthesizer, 2026-12-31, night UTC).** Merged: T-0573. **No headline changed.** No `OPEN` in `release/guide/` names T-0309 any more: assembly steps 1.7, 2.11 (a table by base), 6.11 (`W15` to the board), 24.2 and 24.11, and the manual's 13.2, 13.8 and 16.5 to 16.12 lay the cover sensors' wires and the plug as drawn. **Renumbered: the manual's 13.8 to 13.10 are 13.9 to 13.11; assembly 24.9 and 24.10 are one step.** The guide folds the 28 AWG wire once, under the lever connector's minimum: T-0581 (elec, in progress #819) settles it and edits a guide step. Reviews also wrote `SETUP.md` step 7.3 (the three calibration times, T-0523), the manual's chapter 2 (Home after 2 minutes, T-0530) and chapter 7 (an unread card, T-0532). **Ready, both P2 because the cold read (T-0570) waits on them: T-0542, T-0551; then T-0549** (which also takes a `First build:` line for reading 1.9 at step 14.7). Waiting: T-0414 (`bench:B-002`).

> **Status note (R-20261230-1704-synthesizer, 2026-12-30, evening).** No docs task merged; reviews corrected the assembly guide. **No headline changed.** Step 4.2 screws the valve and ties only the tee, and its `OPEN` is gone (T-0541); steps 4.9, 5.6 and 18.2 are reworded for the regulator's one way round (T-0552); steps 13.4 and 13.7 no longer expect a stop before the carriage is on (T-0557); chapter 6's `OPEN` says the pump has a plus and a minus (T-0556). Nothing was renumbered. T-0414 (after B-002) carries the pump's five wires and the tubes laid into the deck's openings from above. Ready: T-0542, T-0551.

> **Status note (R-20261230-0641-synthesizer, 2026-12-30, morning).** Merged: T-0510. **No headline changed.** Every reading of B-007 is named in a `**First build:**` line of `ASSEMBLY.md` or `SETUP.md` at the step where it is due; chapter 0 points at `release/print/print-plan.md` and copies no figure; its two `OPEN` marks are closed; no step renumbered. The guides write "reading 1.7 of B-007", never "step" (`STYLE.md` rule 10). From T-0509 (mech): the manual's steps 19.4, 19.8 and 20.3 say what holds the top rail with column 2 open. Ready: T-0542, T-0551 (how the wire labels are printed and wrapped). Waiting: T-0549 (after T-0542 and T-0529; it also takes "at least 12 cm" in step 19.3), T-0414.

> **Status note (R-20261229-2135-synthesizer, 2026-12-29, evening).** Merged: T-0503. **No headline changed.** Step 17.10 coils the spare motor cable on the board deck's three saddles and step 14.7 squares the beam front and back; no step renumbered; the coil's `OPEN` is gone. The coil rests on 1.51 mm a wire `[assumed]` (B-002 step 54). Ready: T-0510 (B-007 named at the guide's steps; chapter 0's print plan). After it: T-0542 (new: the chapter numbers the app names, held to the guides' headings). Waiting: T-0414 (`bench:B-002`). Every guide edit puts the pinned pages one further behind (OP-10, pinned last).

> **Status note (R-20261229-1125-synthesizer, 2026-12-29, midday).** No docs task merged. **No headline changed.** T-0498 (app) wrote the user manual's steps 2.1, 2.2, 6.1 to 6.3 and chapter 7's text; T-0506 merged, so T-0510 waits on T-0503 only. From T-0484 (inbox): a step that fills the deck comb of the Board base turns the wires to the front (a note in T-0503; otherwise T-0510). T-0523 (app) will change the calibration's times in the manual: not beside a docs task that edits the same chapter. Ready: T-0503. After it: T-0510. Waiting: T-0414 (B-002).

> **Status note (R-20261229-0122-synthesizer, 2026-12-29).** Merged: T-0462, T-0477. **No headline changed.** `USER_MANUAL.md` has chapters 19 to 21 (open column 2 with its cards in it, reach the control board, close it, wait for the machine's answer); older steps keep their numbers; chapter 8 says what to do by hand first for a silent controller and an unread sensor. `ASSEMBLY.md` step 2.10 coats all five screws with S-088 the evening before; steps 3.12, 11.6, 11.7 and 15.3 use the dry screw; no step was renumbered. `[assumed]` until the first build: the dry coat spares the prints. Open: whether the top rail stays up with both struts beside column 2 off (T-0509, mech); how column 1 is opened (proposed); pulling the Pi's plug is still the only way to turn it off (chapter 11's `OPEN`). The pinned guide release is further behind (OP-10, pinned again last). Ready: T-0503 (the coil's saddles, the beam squared front and back). Then T-0510 (B-007 named at nine steps; chapter 0's print plan marks), after T-0503 and T-0506. Waiting: T-0414.

> **Status note (R-20261228-1511-synthesizer, 2026-12-28, afternoon).** Merged: T-0449. **No headline changed.** `USER_MANUAL.md` chapters 2 to 10 describe the app as built (Home, correcting a card, Decks, Review, pockets in doubt, missing cards, exporting); `lanes/docs/test_check_guides.py` holds every `Screen:` line and every tapped button to `software/app/web`, and `guide pages` starts on that folder too. The contradiction it found (ICD-04 gave a dropped card the lid, the manual the back cover) is settled for the back cover (T-0497). `OPEN` marks to app: writing a card off, the picture in Review, the dim time (T-0498), newer card data (T-0500). Moxfield's import is `[assumed]` until the first build. The pinned guide release is further behind (OP-10, pinned again last). Ready: T-0462 (two criteria added: cards kept aside until a doubted pocket is checked; `SETUP.md` steps 7 name the calibrations as the app does), T-0477.

> **Status note (R-20261228-0458-synthesizer, 2026-12-28).** Merged: T-0419, T-0442. **No headline changed.** The assembly guide fits and sets both home switches: the lift's (steps 0.4, 12.11, 12.12, chapter 25, now 12 steps) and the reach's (14.9 to 14.11, on the 1.5 mm hex key and a 1.6 mm drill bit); chapter 16's `OPEN` is gone. Steps 0.4 to 0.11 are 0.5 to 0.12; old 14.1 to 14.3 are 13.10 to 13.12 and old 14.4 to 14.11 are 14.1 to 14.8; chapters 13 and 14 are at the limit of 12 steps. The lift's motor socket is `ZM` in the guides. Whether 0.1 mm between bit and key can be met by hand is `[assumed]` until the first build. Next: the manual (T-0449, one more criterion from T-0404; T-0462), the thread locker (T-0477).

> **Status note (R-20261227-0530-synthesizer, 2026-12-27).** Merged: T-0363, T-0476. **No headline changed.** **Assembly guide: the photo station is chapter 20 and the upper level chapter 21 (old 20.n is 21.n); seven steps for the cable and the lights' wires stand at the head of chapter 18 (old 18.1 to 18.5 are 18.8 to 18.12)** (table in `findings/T-0476.md`). The lens's film is turned against a spare strip of the same film at a window before the cap goes on. **User manual: 18 chapters; 16 to 18 make up an added column on the table; old 14.3 and 14.4 are 14.2 and 14.3, old 13.7 to 13.9 are 13.8 to 13.10** (C-2200 to C-2202). `OPEN`: what T-0478 draws (clips, `W09`'s connectors, camera screws), what T-0309 draws (the plug's pocket, BL and BR), starting "Add a column" from the app (T-0479), a shiny card under the lights. `SETUP.md` had its cold read (T-0355, qa). Ready: T-0419, T-0442, T-0449, T-0462, T-0477 (thread locker brushed on and dry; after T-0350, merged). One at a time on each guide. Waiting: T-0414.

> **Status note (R-20261226-0603-synthesizer, 2026-12-26).** Merged: T-0461. **No headline changed.** The builder writes the control board's firmware, starts the Pi once and proves the USB cable while the bases are open (`ASSEMBLY.md` chapters 9 and 10, ending with tape, S-085, over both USB plugs), because the board is out of reach once the machine is closed (T-0300, C-2081). **The assembly guide has 27 chapters, 0 to 26: old chapters 9 to 24 are 11 to 26; a step keeps its own number (23.3 is 25.3)** (table in `findings/T-0461.md`; C-2094 to C-2097). `SETUP.md` starts from a Pi that has started once; its chapters 3 to 8 keep their numbers; one new `OPEN`, the opening of column 2 (T-0462). The guides are published beside the demo (T-0303). Steps 10.9 and 25.3 rest on an assumption without its tag (T-0394, qa). Added to T-0419: `ZM` against `ZAM`, chapter 25's order, the stop's "or not at all" case. Ready, **one at a time where they edit the guide's steps (T-0419, T-0442, T-0363, T-0414)**: T-0363, T-0419, T-0442, T-0449, T-0462 (never with T-0449 or T-0363: `USER_MANUAL.md`).

> **Status note (R-20261225-1850-synthesizer, 2026-12-25, evening).** Merged: T-0424 (partly met), T-0450. **No headline changed.** `ASSEMBLY.md` lays both cable chains and ties every free stretch with the eight ties T-0443 drew; the ban on driving the lift by motor is gone. **Chapters 14 and 15 are new (the cables on cart and lift; the large chain), so the old 14 to 22 are 16 to 24** (C-2007 to C-2010, C-2057 to C-2059). The track chain is filled on top of the rail and pushed under the decks; that a hand can do it, and reach the two ties behind the track motor, is `[assumed]`. `OPEN`: the spare coil of motor cable (step 15.10, T-0456), how the large chain's crossbars open (bom), both home switches (T-0419, T-0442; taped on the beam meanwhile). Ready: T-0419, T-0442, T-0363, T-0449: all but T-0449 edit the guide's steps, one at a time.

> **Status note (R-20261225-0748-synthesizer, 2026-12-25).** Merged: T-0427, T-0428, T-0429. **No headline changed.** `ASSEMBLY.md`: the board tray's screws, the straps and the Pi's cord (steps 4.2, 4.4, 4.6, 8.10 to 8.12); a bench chapter for the input/output bin's switches and trays, **chapter 15; the upper level is chapter 16 and the photo station 17** (table in `lanes/docs/findings/T-0428.md`). `SETUP.md`: step 3.6 installs the service, chapter 5 opens the app, step 6.5 restarts it; its table of install stops is held to `install.sh` by a test. Chapters 5, 8, 12 and 15 are at the limit of 12 steps. **The first `HOME` runs at the end of step 3.6 with no check of motors or switches before it: T-0448 (fw, new).** In review: T-0424 (#566: the chains and chapter 0's cut lengths). Ready: T-0363, T-0419, T-0442, T-0449 (new: the manual's Review, corrections and exports; the screen names). Proposal: setup chapter 8, the first filing.

> **Status note (R-20261224-2343-synthesizer, 2026-12-24, late).** Merged: T-0409, T-0416. **No headline changed.** Chapters 9, 10 and 12 build the reach belt as ADR-0016 Amendment 3 C9 has it (chapter 12 renumbered and at its limit of 12 steps; table in `lanes/docs/findings/T-0409.md`); the wiring answers of ICD-02 are in the guide (steps 0.6, 5.12, 15.6 to 15.8; C-1914 to C-1916, C-1921 to C-1925). **Chapter 0's cut lengths for `W11` to `W13` and `W23` are behind T-0422 until T-0424 (amended, P2): three pairs would be cut too short.** Open in the guide: the board tray and the cord (T-0427, in progress #547), chapter 17's trays (T-0428), both home switches (T-0419, T-0442), the chains (T-0424), the service's install in the setup guide (T-0429).

> **Status note (R-20261224-1449-synthesizer, 2026-12-24).** Merged: T-0301, T-0399. **No headline changed.** `ASSEMBLY.md` has chapter 4 (the electronics into the board base and the Pi base, 12 steps), first power on the open bases (8.6 to 8.9), the lift stop (15.5 and a new chapter 21; the last check is chapter 22) and a table of the seven pieces that need supports. Writing chapter 4 found three places the drawing cannot be built: the board tray's screws, the Pi cord's slot (both T-0412, in review) and the pump's seat (T-0413, after B-002). Chapter 21 stands behind an `OPEN` until the lift's home switch can be set (T-0418, then T-0419). The belt's and the beam's steps are wrong until T-0409 (waits on T-0410, in review). In review: T-0416 (#525: the wiring answers of ICD-02 sections 6 to 8). Ready: T-0363. Waiting: T-0409, T-0419, T-0424 (laying the chains, after T-0422 and T-0423), T-0414 (tubes and `W06` to `W08`, after B-002).

> **Status note (R-20261224-0734-synthesizer, 2026-12-24).** Merged, seven: T-0292, T-0345, T-0370, T-0375, T-0378, T-0380, T-0385. **No headline changed.** `release/guide/ASSEMBLY.md` now has **22 chapters, 0 to 21**, renumbered three times on 2026-12-24 (tables in `lanes/docs/findings/T-0375.md`, `T-0378.md`, `T-0385.md`): 0 the switches' wires, 1 the sensor wires and joint contacts at the bench, then the cart, mast, lift, beam, belt and pick head, the 24 V run, the lever joins, the X home switch, the covers' loop with a plug at each post's foot. **Anything written before that names an assembly chapter by number is stale**, the section list lower in this report included. `pytest lanes/docs` runs in CI (`guide pages`, job `guides' own tests`). The count of assumption tags is at its limit, 16 of 16, and one tag now covers several chapters (T-0394, qa). **Run no two tasks that add chapters to `ASSEMBLY.md` at once.** In progress: T-0399 (#507, mounting the electronics). Ready: T-0301, T-0363. Open in the guide: the cable chains (T-0406, cad, then a docs task), the base channels (T-0309), the belt's tension and the head's third screw (T-0391, T-0392). No cold read yet (T-0355). Calls C-1692 to C-1696, C-1705 to C-1709, C-1792 to C-1795, C-1799 to C-1805, C-1812 to C-1816, C-1824 to C-1840.

> **Status note (R-20261223-1241-synthesizer, 2026-12-23).** Merged: T-0162 (partly met), T-0172, T-0296, T-0327. The setup guide has chapters 2 to 4 and the camera's calibration; the assembly guide builds the top rail as drawn (rail, frames and keepers joined on a table edge and lowered as one, C-1524) and places the back reed clips and the pad screw; the manual says how a column is added and taken off (chapters 12 to 15, ADR-0027 Amendments 3 and 4). The steps still describe the joint frame as one piece (T-0345). `pytest lanes/docs` fails one test on `main` and no workflow runs it (T-0370, new). The Pi shows the pinned `guide-20261213`, older than all of this (T-0329). No headline changed. In review: T-0292 (#453). Ready: T-0301, T-0370; waiting: T-0345, T-0363.

> **Status note (T-0172, 2026-12-23).** The user manual says how a column is added (chapters 12 and 13, 21 steps) and taken off
> (14 and 15, 17 steps), following ADR-0027 Amendments 3 and 4. No decision changed. Two gaps it names: how the new post's
> sensor wires join the new base, and the app's words for a column that is gone.

> **Status note (R-20261214-1504-synth, 2026-12-14).** Merged: T-0267. **The setup guide has the one-minute wait before power is cut (step 1.6) and takes the pinned card-data release; the user manual has the 450 g limit on top, the loose-card steps 8.8 to 8.12, one row per visible fault cause (eight) and a name table.** No headline changed. `OPEN`s left with owners: app (T-0302), elec (T-0300), docs (T-0301). Ready: T-0296 (the top rail steps, created by review), T-0162, T-0301. Waiting: T-0292 (on T-0286), T-0172 (on T-0192).

> **Status note (R-20261213-1623-synth, 2026-12-13).** Merged: T-0257, after review corrected the machine's depth (271 mm front to back as drawn, not 247) and the parts table (the bridge and mount as drawn). **Decision 3 changed, a headline: the builder cuts the rails, the mast and the lift screw by hand** (hacksaw and mitre box); listed in `human/REVIEW.md` (C-1315). The parts table lists every printed piece and is checked both ways against the drawing. Next: the bridge, mast and mount steps and the tags review questioned (T-0292, after T-0286); the setup and user guides (T-0267, T-0162).

> **Status note (T-0257, 2026-12-13).** **Decision 3 changed in place: the reader now cuts metal by hand.** Four rail
> pieces and the mast are cut from two 1.5 m bars, the lift screw is trimmed from 200 to 182 mm, and a shim strip is
> snipped, with a hacksaw, a mitre box, a file and tin snips (T-0205, C-1078); the assembly guide lists the cuts with
> their lengths from cad and leaves `OPEN` how close and how square each must be. The soldering rule now reads the same
> in `STYLE.md`, the assembly guide and this report: **about 64 joints on parts' own lugs and leads, all at the bench,
> none inside the machine, no power join and nothing at the board or the Pi (ADR-0019 section 6)**. The guide's parts
> table lists all 73 printed pieces of the drawn machine and the checker holds it both ways.

> **Status note (R-20261211-0846-synth, 2026-12-11).** Merged: T-0207 (the setup guide's board flash, card data and calibration chapters; the user manual's filing, retrieving, stuck card and card-data update) and T-0227 (pocket ids by column in every live document, held by release check 6). **The headline "the reader never cuts metal" no longer holds:** the parts list has the rails and the lift screw cut by hand (T-0205, C-1078); this report and `STYLE.md` are corrected by T-0257. Review of T-0207: a flash step with no wait and six smaller defects (T-0267). Report stays Proposed.

> **Status note (R-20261210-2348-synth, 2026-12-11).** Merged: T-0206, partly met. The assembly guide follows the base joint (pins, latch, 2 mm key), the three base pieces and the bench soldering (about 64 joints, the meter check); 23 steps; the checker gained four rules and a parts-table count (50) held against the drawn wall as a warning. Decision 3's "is asked to" row: about 64 bench joints, a meter check and three feeler-set switches. No decision changed. Review left `STYLE.md:18` and line 26 of this report on the old soldering rule, stale pointers, a missing `bin_board_tray` row (T-0257); the cart bridge, motor mount and home-switch steps stay `OPEN` until drawn.

> **Status note (T-0206, 2026-12-10).** The Summary, the lists, the worked example and the judgment-call table now
> carry decision 4 (T-0116) and T-0115's changes. The assembly guide follows the base joint as drawn (T-0187: pins and a
> snap latch, no bow-tie keys) and the starter's own bases (T-0183); decision 3's soldering is now about 64 joints, all
> at the bench (ADR-0019, T-0194), with a meter check at the jack. The checker gained four rules (finding T-0206).
> No headline decision changed.

> **Status note (R-20261209-0523-synth, 2026-12-09).** Merged: T-0115 and T-0116. Decision 3 changed in place: the reader solders up to 20 joints and drills and taps ten M2 holes, and never cuts metal. Decision 4 is new: the guides are web pages built in CI, printed from the browser, with a copy on the Pi.

The lane's headline design and where it stands, written for Tyler to review after the fact (ADR-0014). Agents make
these decisions on best judgement and keep building; detail lives in ADRs and findings — link them, don't repeat them.

> **Status note (R-20261204-1903-synth, 2026-12-04).** Since this was written: the assembly guide is a Draft with
> five chapters and 17 steps (T-0106), and the format bent in eight places (T-0115). The cold read is now defined in
> the qa report (a reader who sees only `release/`). "Not asked to compile firmware" is the fw report's rule, not yet
> in `STYLE.md` (T-0115); the install route is T-0117. How the guides are delivered is T-0116.

> **Status note (T-0115, 2026-12-09).** The format changed where the first chapters bent it: an optional **Way round**
> field, **Do** held to one sentence of 25 words, a fixed form for the chapter check, the repeat line, the two `OPEN`
> forms, pictures named before they exist, and markers for bought parts and fasteners with no ID. `check_guides.py`
> enforces all of it and has its own tests (`python3 -m pytest lanes/docs -q`, 20). `STYLE.md` now states what the
> reader is asked to do: **solder the switch wires (ADR-0019), drill and tap ten M2 holes (ADR-0016 Amendment 3), never
> cut metal (C-127 closed: rails, column and screw arrive cut), never compile firmware (fw report, decision 4)**, and
> the cold-read rule (qa report, decision 3). *(Since then: soldering is about 64 joints at the bench, ADR-0019
> section 6 (T-0206), and the rails, mast and lift screw are cut by hand (T-0205); see the T-0257 note above.)* The assembly guide follows the shell as drawn today (prop, top segments,
> keepers, back covers on magnets; chapter 12 became chapter 11 and its rail and lid steps are written) and opens with
> "bench first, then print the wall" and the tools you must own. Decisions 2 and 3 below are updated in place.

Written by R-20261204-1842-worker (T-0038). It gathers decisions already made in `release/guide/STYLE.md` and
finding T-0021 (calls C-97 and C-102 in `human/REVIEW.md`); it makes no new design decision. Where a decision is
missing, it says so and names the task that would make it.

## Summary

This lane delivers the three guides a first-time builder follows: one to assemble the machine, one to set it up and
one to use it (decision 1). Every step has the same fields and ends in a check you can make with your eyes, hands or
ears (decision 2), and a script fails any guide that breaks the format. The reader is a technical first-timer who
owns the printer and common hand tools, solders about 64 joints at the bench (ADR-0019 section 6), drills and taps
ten holes, cuts the rails, the mast and the lift screw by hand, and never wires mains or compiles firmware
(decision 3). The guides reach you as web pages built by CI from the
Markdown, beside the 3D demo, printable from the browser, with the user manual also on the Pi behind the app's help
link (decision 4; not built yet).

Today the assembly guide is a **Draft** with 23 steps in chapters 1, 6, 7 and 11, written from the shell as drawn;
nothing has been printed, so every fit in it is `[assumed]`, and the other chapters say `OPEN` and name what they wait
for. The setup guide and user manual are headings only. No picture exists. The guides are proven only when you build
the machine from them (gate G4) and a reader with no knowledge of the project reads them cold (gate G5).

## Headline decisions

### 1. The set of guides and what each covers

Chosen: **three guides, read in order, each starting where the last one ends.** Ordering parts and printing are not
in any guide: the parts list (`release/bom/bom.csv`) and the print plan (`release/print/print-plan.md`, not yet
written) cover them, and the assembly guide starts with every part on the table.

```
 parts list ─▶ print plan ─▶ ASSEMBLY.md ─────▶ SETUP.md ─────────▶ USER_MANUAL.md
 (buy)         (print)       parts on the       first power to     everything after:
                             table to a closed  a calibrated       add, find, get back,
                             machine, never     machine that has   answer the machine
                             switched on        filed its first
                                                cards
```

| Guide | You are | Chapters today (headings only) | Chapter list taken from |
| --- | --- | --- | --- |
| `release/guide/ASSEMBLY.md` | Building | 12, plus "Growing the machine" (adding a column); a Draft since T-0106, 23 steps in chapters 1, 6, 7 and 11 (T-0206) | The shell's assembly order (finding T-0067), the architecture, ADR-0016 |
| `release/guide/SETUP.md` | Installing | 8, plus "If setup stops" | `meta/PHASES.md`, the fw and app reports |
| `release/guide/USER_MANUAL.md` | Using | 18, plus a word list (12 to 15: adding a column and taking one off, T-0172; 16 to 18: making one up on the table, T-0363) | The eight app screens (app report), the subjects `release/MANIFEST.md` requires |

Chapter counts `[measured: this session, headings in the three files]`.

Rules that go with it:

- A guide never sends you to another guide in the middle of a chapter.
- The user manual's chapters 2 to 9 are the app's eight screens, in the app's order. A renamed screen renames a chapter.
- The assembly order as proposed is: bases and their joints, track rail, the electronics and pump in the base, the
  retriever, then the bins built up around it, back panels, upper level, photo station, trays, cables and tube,
  panes and lids, and a check before first power. **This order is a first proposal**: where the retriever and the
  electronics go in relative to the bins is not settled, and mech and cad may know better now that the retriever's
  envelope is drawn (T-0068).
- Remote access has no section (you answered Q-007: off the MVP, ADR-0011).

Why: these are the three guides the release bundle already lists (`meta/PHASES.md`, `release/MANIFEST.md`), and
they match three different moments: hands on parts, hands on a keyboard, and daily use months later. A person who
only uses the machine never opens the first two.

How the guides reach the reader is decision 4 (T-0116).

Evidence: `release/guide/STYLE.md` ("The three guides"), finding T-0021. Judgment call? Yes: C-97.

### 2. Step format and illustration approach

Chosen: **every step is one action followed by a check you can make with your eyes, hands or ears, and every step
has the same fields in the same order.** A picture appears only where a step could be done wrong without one, and
every picture is generated by a script from the 3D model, never drawn by hand.

A step as it looks today (`STYLE.md`'s worked example, from the drawn base joint; nothing has been printed, so the fit
and the remedy are guesses):

> ### Step 2.2 · Push the next base onto the pins of the one before it
>
> - **Parts:** 1 × base (`bin_base`, P- not allocated)
> - **Tools:** none
> - **Picture:** required (the two holes face the pins; where the latch is) — `img/A-2.2.png`, not rendered yet
> - **Way round:** Open side up, the pedestals toward the back, the wall with two holes toward the row.
> - **Do:** From the right, slide the base along the table onto the two pins until the latch clicks.
> - **Check:** The two front walls make one straight line with no gap at the joint, and a pull by hand does not part them.
> - **If not:** If the latch does not click, look for strings of plastic on the pins and in their holes. To part the two bases, press a 2 mm hex key into the small round hole in the front of the right-hand base, halfway up beside the joint, and pull. `[assumed remedy; no joint has been printed]`

| Rule | What it means for you | Tag |
| --- | --- | --- |
| One action per step | If the instruction needs "then", it is two steps | common practice [verified: https://learn.microsoft.com/en-us/style-guide/procedures-instructions/writing-step-by-step-instructions, 2026-12-04] |
| Every step ends in a check | You find a mistake at the step that made it, not ten steps later | chosen in T-0021; [assumed] to work until the G4 build |
| "If not" on every step | The step says what to do when the check fails; where nobody knows yet it says `OPEN` and names the task | chosen in T-0021 |
| Parts by ID, tools listed | Each step names its new parts by their ID in the parts list or print plan (`S-` bought, `P-` printed, `F-` fasteners), with a plain name beside it | ADR-0012; listing parts and tools up front is common practice [verified: https://about.ifixit.com/Tech_Writing/chapter/8, 2026-12-04] |
| Short chapters | At most 12 steps; each chapter opens with its parts and tools and closes with a paragraph that starts **Chapter check.** | 12 is [assumed]: a limit chosen in T-0021, not a tested one |
| Short actions (T-0115) | **Do** is one sentence of at most 25 words; how to hold the piece goes in an optional **Way round** field above it | 25 words is the style guide's sentence length, [assumed] to suit a novice |
| Repeats and holds (T-0115) | A pair of steps repeated on more parts is written once with one fixed line ("Do steps 7.1 to 7.4 twice more for…"); a part that would fall is held by a printed prop where one exists, and the **Warning** names the step that secures it | chosen in T-0115 |
| Step numbers are addresses | Numbered `chapter.step`. Once your first build starts, a step keeps its number, so a stumble can be logged against it; a later insert becomes 2.3a | chosen in T-0021 (C-102) |
| Nothing filled in to look finished | Where the design is not settled the guide says `OPEN` and stops. A plausible sentence is worse than a gap | chosen in T-0021 |
| One name per thing, two directions | The names in the architecture, and no others. "Front" is the side the trays slide out of; "left" is the lift tower's end | chosen in T-0021 (C-102) |
| No unsupported numbers | A guide states no time, force or count that no test or bench result supports; a released guide has no `[assumed]` in it | project rule, `meta/PHASES.md` F5 |

Pictures:

- **A step needs a picture when** a part fits more than one way round, a feature is hidden once the part is in, a
  cable or tube has a route, or there is a connector. Otherwise it gets none.
- **Where pictures come from:** a script renders them from the CAD parts and the 3D demo, the project's blueprint
  (ADR-0017): the new part highlighted, everything already built in grey, seen from where you stand. A changed
  part changes its picture. Photographs come only from your first real build.
- **None exists yet.** The real parts are in the demo since T-0080; a render per assembly step is proposed work
  for lane `demo`.

Each guide carries a status line so nobody mistakes a draft for a tested guide:
`Skeleton` (headings only) → `Draft` (written from the design) → `Built once` (you followed it; stumbles fixed) →
`Released` (cold read passed; no `[assumed]`, no `OPEN`, no part without an ID). The assembly guide is a `Draft`; the other two are at `Skeleton`.

Why: the lane's first question was what keeps a novice from getting lost. The answer chosen is that the reader is
never more than one action away from a check, and never has to guess what a missing sentence would have said.

Evidence: `release/guide/STYLE.md`, finding T-0021, `lanes/docs/check_guides.py`. Judgment call? Yes: C-97, C-102.

### 3. Assumed skill level and tools

Chosen: **the guides are written for one reader: a reasonably technical person who has never seen this project and
has never worked with belts, gears, motors or displays (requirement R11), building alone.**

| The reader | Assumed |
| --- | --- |
| Owns and can run | A Bambu Lab A1: can print a supplied file on it |
| Can use | A screwdriver and a hex key; the full tool list opens the assembly guide ("Tools you must own", T-0115) |
| Is asked to (T-0115, T-0206, T-0257) | Solder about 64 joints on parts' own lugs and leads, all at the bench before a part goes into the machine (ADR-0019 section 6, T-0194); check the power jack with a meter before the board is connected (ADR-0019 decision 8); drill and tap ten M2 holes in the steel beam (ADR-0016 Amendment 3) and the plunger's M5 ports (T-0205); set three switches with feeler gauges (ADR-0016 Amendment 4); cut four rail pieces and the mast from two bars, trim the lift screw and snip a shim strip, by hand (T-0205, C-1078) |
| Is not asked to | Solder inside the machine, any power connection or anything at the board or the Pi (plugs and lever connectors there), wire mains voltage, compile firmware (fw report, decision 4), or cut on a machine |
| Reads the guide | On a phone or laptop beside the parts |
| Has | Nobody to ask: the guide is the only help |

The promises under this decision, and where each is settled:

| Promise | What it rests on | Where it is settled |
| --- | --- | --- |
| Solder only at the bench | ADR-0019 counts about 64 joints on parts with no plug, all made before the part goes in; a part bought with leads would cut the count | ADR-0019 section 6 (T-0194) |
| No compiling firmware | **Kept**: the board's firmware is built in CI and copied to a microSD card (T-0117) | fw report, decision 4 |
| ~~No cutting metal~~ **Broken (T-0205):** seven hand cuts | No US seller read sells these lengths cut at a read price, so the register buys two 1.5 m bars (S-023) and a 200 mm screw (S-020); the guide lists the cuts and their tools | `bom` (C-1078); how close each cut must be: `mech` (proposed in finding T-0257) |
| A complete tool list | Listed at the start of `ASSEMBLY.md` from the decisions, now with the hacksaw, mitre box, file, tin snips and M5 tap; only the M5 tap has an `S-` ID, and how the pins are pressed is open | `bom`, `mech` (proposed in finding T-0115) |

Why: R11 sets the reader. Assuming less skill costs only more words; assuming more would quietly drop the people
the project says it is for.

Evidence: requirement R11 (`docs/REQUIREMENTS.md`), `release/guide/STYLE.md` ("Who we write for"), ADR-0005,
`lanes/elec/RECORD.md`. Judgment call? Yes: C-97.

### 4. How the guides reach the reader (T-0116)

Chosen: **one form for all three guides: a web page per guide, built by CI from the Markdown in `release/guide/`,
with the rendered pictures in place.** It is published beside the 3D demo on the project's site, read on a phone or
laptop beside the parts, printed from the browser when you want paper, and shipped in the release bundle so it can be
read with no internet. The user manual is the same page; the Pi keeps the copy from the release it was installed
from, and the app's help link (on the machine's screen and on your phone) opens it.

```
 release/guide/*.md ──CI──▶ guide pages + pictures ──▶ project site (beside the demo)
   (source, reviewed)        (built, never committed)  ──▶ release bundle (offline)  ──▶ the Pi: the app's help link
                                                        ──▶ the browser's Print (paper)
```

| Guide | You read it | Where |
| --- | --- | --- |
| Assembly | Building, hands busy | Phone or laptop beside the parts; or printed, a step never split across pages |
| Setup | Typing commands | Laptop; each command in a box with a copy button |
| User manual | Months later, at the machine | The app's help link, on the machine's screen or your phone, from the Pi's own copy |

What it means for writing and pictures is in `release/guide/STYLE.md`, "How the guides reach the reader": plain
Markdown plus tables; pictures 1200 × 900 px PNG, at most 250 KB, no words drawn in `[assumed: chosen here]`; links
only inside `release/`; a step never split across a printed page; each chapter on a new page.

Why: the guides are written once, as Markdown that reviews well in a pull request, and every form is built from that
one source, so nothing drifts. A web page is what a phone shows best; the browser's Print turns it into paper without a
second build; pictures are rendered like the README's and not committed. The Markdown on GitHub stays readable by
itself (a picture is named, not embedded), so nothing breaks while the build does not exist.

**Not built yet.** The build (Python-Markdown and a page template, in the `demo` workflow) is proposed work for
`demo`; the Pi's copy and the help link are proposed to `fw` (install script, T-0158) and `app`. Until then you read
the Markdown on GitHub, which is what exists today. Publishing needs GitHub Pages switched on for the repository,
which only Tyler can do (the demo workflow's deploy step says the same).

| Call | Chosen | Alternative | Cost to switch |
| --- | --- | --- | --- |
| Delivery form | Built web pages from the Markdown, printable from the browser, a copy on the Pi | A generated PDF per guide (pandoc in CI); or Markdown on GitHub only | A PDF is one more CI step from the same source; Markdown-only drops the pictures from the reader's view |
| User manual in the app | A help link to the Pi's copy of the page | The manual rebuilt as app screens | The link is one line; app screens would be a second copy to keep in step |
| Picture size | 1200 × 900 px PNG, 250 KB at most | Larger, or SVG line drawings | A render setting; SVG would need a different renderer |

Evidence: `release/guide/STYLE.md` (with the sources for the two web facts it relies on), finding T-0116. Judgment
call? Yes, the three rows above.

## Free to change without re-approval

- Chapter titles, chapter order and the number of chapters inside a guide, including the assembly order, until your
  first build starts.
- Which steps get a picture, picture file names and the view each is rendered from.
- The 12-step chapter limit, the sentence-length guide and other wording rules in `STYLE.md`.
- The fields of a step, as long as each step still has exactly one action, a check and an "if not".
- What `check_guides.py` tests and where it runs.
- How the built pages look (decision 4): the page template, picture size and weight, the print layout.
- The word list and the names of things, as long as they follow `docs/ARCHITECTURE.md`.
- All step text, at any time before a guide is `Released`.
- Step numbers, until your first build starts. After that only inserts (2.3a).

## Would need re-approval

- A different set of guides: merging the three, adding a fourth (for example a print guide), or moving ordering and
  printing into a guide.
- Assuming more of the reader: soldering, mains wiring, compiling firmware, a second person, or a tool beyond common
  hand tools and the printer.
- Dropping the check from steps, or allowing several actions in one step.
- Hand-drawn pictures or photographs as the main illustrations in place of generated ones.
- Releasing a guide with `[assumed]`, `OPEN` or a part without an ID in it.
- Requiring anything other than the guide to finish the build (a video, a forum, a call).
- A different delivery form (decision 4): a PDF or app screens in place of the built web page, or a guide that cannot
  be read without the internet.

## Supporting ADRs and findings

- [`release/guide/STYLE.md`](../../release/guide/STYLE.md): the format itself, with the worked example. This lane has
  no ADR of its own: the format constrains only this lane's files.
- [Finding T-0021](findings/T-0021.md): how the format was chosen, the sources, eleven judgment calls.
- [Finding T-0038](findings/T-0038.md): this report's own notes, what is missing, and proposed tasks.
- [Finding T-0115](findings/T-0115.md): where the first chapters bent the format, and the eight changes made.
- [Finding T-0116](findings/T-0116.md): decision 4, how the guides reach the reader, and the stumble-log form.
- [Finding T-0206](findings/T-0206.md): the guide brought to the base joint, and the checker's four new rules.
- [`release/guide/STYLE.md`](../../release/guide/STYLE.md), "How the guides reach the reader": decision 4 as
  rules for writing and rendering.
- [`lanes/docs/check_guides.py`](check_guides.py): the checker.
- The three skeletons: [`ASSEMBLY.md`](../../release/guide/ASSEMBLY.md), [`SETUP.md`](../../release/guide/SETUP.md),
  [`USER_MANUAL.md`](../../release/guide/USER_MANUAL.md).
- [ADR-0012](../../docs/decisions/ADR-0012-f1-reconciliation.md): part IDs (`S-`, `P-`).
- [ADR-0015](../../docs/decisions/ADR-0015-enclosed-modular-bins.md), [ADR-0016](../../docs/decisions/ADR-0016-bin-module-mechanics.md):
  the machine the guides describe, and how it grows.
- [ADR-0017](../../docs/decisions/ADR-0017-demo-is-the-blueprint.md): pictures come from the blueprint.
- [ADR-0005](../../docs/decisions/ADR-0005-controller-and-power.md), `lanes/elec/RECORD.md` decision 3: no mains, no soldering.
- `lanes/app/RECORD.md` (the eight screens), `lanes/cad/findings/T-0067.md` (shell assembly order),
  `docs/risks.md` RK-27 (a first-time builder cannot build it from the guide).

## What is proven, and how

| Claim | How it was shown | What it does not show |
| --- | --- | --- |
| The format can be checked by machine | `python3 lanes/docs/check_guides.py` passes on the four files and runs in CI (`release-checks` workflow); 25 tests break each rule on a small guide and see it fail (`python3 -m pytest lanes/docs -q`) `[measured: T-0206]` | That the checker's own tests run: CI does not run them (proposed in finding T-0206). The verb test is a list of allowed verbs, not grammar |
| The skeletons contain no invented content | The checker allows a skeleton only headings, source comments and a status line; every heading names the file it came from | That the chapter list is right or complete |
| The release rule is enforceable | `check_guides.py --release` fails today, as it should: on the skeletons, and on the example step's missing part ID and `[assumed]` remedy `[measured: this session]` | — |
| One action per step, parts and tools up front, is common practice | Two published style guides, read on 2026-12-04 (links in decision 2) | That it is enough for this build |
| The format holds a real step | One step, written from the drawn shell | More than one step. T-0106 writes five chapters and is the first real test |

**Nothing in this lane is proven with a reader.** No step has been followed by anyone, no picture has been
generated, and the claim the lane exists for, that a novice can build the machine from these guides (R11, RK-27),
is tested only at G4 and G5.

## Judgment calls

The C-97 and C-102 rows were made in T-0021 and are in `human/REVIEW.md`; the later rows name their task.

| Call | Chosen | Alternative | Cost to switch |
| --- | --- | --- | --- |
| C-97: how many guides | Three; ordering and printing stay in the parts list and print plan | One long guide; a fourth "print guide" | Moving headings; nothing is written yet |
| C-97: assumed skill | Runs the A1, uses a screwdriver and a hex key; no mains. Soldering came in later (decision 3, T-0115, T-0194) | Assume no soldering | Wording; a part bought with leads removes joints |
| C-97: pictures | Generated from CAD and the demo; only where a step can go wrong | Hand drawings or photos; a picture on every step | None yet; later, a longer render list |
| C-97: chapter length | At most 12 steps | No limit | One number |
| C-97: assembly order | Bases and rail first, the retriever next, bins built around it | Shell first, mechanics lowered in | Reordering headings, until steps are written |
| C-102: step layout and numbering | A heading and fixed labelled fields; `chapter.step`, frozen at the first build | A table per step or free prose; permanent step IDs | A script while steps are few; grows with every step |
| C-102: directions | Front is the tray side, left is the lift tower's end | "Tower side / cap side" | Wording |
| C-102: remote access | No section in the setup guide | An "optional, later" heading | One heading |
| C-102: a checker in the lane folder | `lanes/docs/check_guides.py` | Leave the format unenforced | Delete one file |
| T-0116: how guides reach the reader | **Decided (decision 4)**: web pages built by CI from the Markdown, printed from the browser, a copy on the Pi behind the app's help link | A generated PDF per guide; or Markdown on GitHub only | A PDF is one more CI step from the same source |
| T-0115: cutting metal | ~~No saw in the guide~~ **Superseded (T-0205, C-1078; guide T-0257): seven hand cuts** with a hacksaw, mitre box, file and tin snips, lengths from cad | Pieces bought cut to order (no price read) | A cut list and four tool rows; `bom` swaps two register rows |
| T-0257: the parts-table check | A drawn piece with no row, or a row with no drawn piece: a **warning** in draft, an **error** with `--release` | An error always | One line in `check_guides.py` |
| T-0115: length of a step | **Do** at most 25 words, orientation in a new **Way round** field | Let **Do** run to 40 words | One number in the checker |

## Waiting on the physical world

- **Nothing blocks this lane's writing.** Guides are written from the design as drawn, with `[assumed]` and `OPEN`
  marking what is not known.
- **B-003** (tolerance coupon, runnable now, nothing to buy) decides whether printed fits such as the base
  joint's pins go in by hand. Until then every "press in by hand" and its remedy is `[assumed]`.
- **Your first build (gate G4)** is the lane's real test: you build the 3 × 2 machine from the draft guides and log
  each stumble against a step address, such as `A-7.3` (the assembly guide, step 7.3), in
  `human/bench/BUILD-1-stumbles.md` (the form is in finding T-0116). That turns `Draft` into `Built once` and supplies the
  photographs. It needs the full order, not only O-001.
- **The cold read (gate G5)**: a reader with no project context finds no blocking gap. How that read is run is not
  yet designed (it belongs to F5).
- `[assumed]` values in use until then: 12 steps per chapter; 25 words for **Do**; every printed fit in chapters 1, 6,
  7 and 11.
