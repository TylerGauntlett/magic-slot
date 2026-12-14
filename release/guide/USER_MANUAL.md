# User manual

Status: Draft (T-0021, T-0207, 2026-12-11; T-0267, 2026-12-13). Chapters 3, 5 and 8 (a stuck card, a loose card, the machine stopping itself) and the card-data part of chapter 10 are written from the design and the app's screen sketches; no app is built and nothing has been followed on hardware, so button names may change. The other chapters are open. Chapters 2 to 9 follow the app's screens. Steps follow `STYLE.md` and pass `python3 lanes/docs/check_guides.py`.

## 1. The machine in one page
<!-- source: docs/ARCHITECTURE.md "What it does"; lanes/sys/RECORD.md plain-words scope list -->

The machine stores your cards in pockets inside a closed wall of bins, knows which card is in which pocket, and
brings any of them back out. You give it cards and take cards from it only through three trays at the front; you
tell it what to do from the app, on your phone or laptop or on the screen on the front of the machine.

**Directions.** *Front* is the side the trays slide out of. *Left* is the lift tower's end, where the screen is.
*Top* is the lid. Columns of bins are counted from 1 at the lift tower.

### The three trays
<!-- source: ADR-0015 addendum 2 (feed, retrieved, reject; the only place cards go in or come out); docs/interfaces/ICD-01-mechanical.md section 2 (trays in pocket columns 0 to 2); ADR-0016 Amendment 4 (held by a magnet, pulled by the lip) -->

The three trays sit side by side in one bin on the top level. Each is held shut by a magnet and pulled out by the lip
along the top of its face, like a drawer; nothing pops out.

| Tray | Where | What it is for |
| --- | --- | --- |
| Feed | Left | Cards you give the machine: new cards, and a deck coming back |
| Retrieved | Middle | Cards the machine has brought out for you |
| Reject | Right | Cards the machine could not name; they were not filed |

### What you never need to do
<!-- source: ADR-0015 (the user does not reach inside in normal use); ADR-0018 (covers come off only to clear a fault; the machine is not unplugged for it) -->

You never reach inside to file or fetch a card. A cover comes off only when the machine asks you to clear a stuck or
dropped card (chapter 8), and the machine stays plugged in while you do.

### What may stand on top
<!-- source: ADR-0018 Amendment 2 (the lid stays 5 mm; the figure is 0.45 kg anywhere on top, left there for months; over it the lid sags onto the beam's path, the lift stalls or a touch reads wrong; the wording "Do not stand anything heavier than about 450 g on top") -->

Do not stand anything heavier than about 450 g on top: a deck box or a phone, not a full box of cards or a screen.
The lids are covers held by magnets, not a shelf. Nothing breaks at once under more, but a lid sags into the
retriever's path, and the machine stalls or misreads a pocket.

## 2. Home: what the machine is doing
<!-- source: lanes/app/RECORD.md, screen "Home"; lanes/app/findings/T-0076.md (two stops) -->

> OPEN: the Home screen's parts (what the machine is doing, how full it is, the trays, the prompts), written once the app shell is built → `app`

### Stopping the machine
<!-- source: ADR-0025 decision 4 (the on-screen Stop is a software stop, not an emergency stop); docs/interfaces/ICD-04-service-api.md section 2 (POST /stop, cancel); ADR-0019 section 7 (the ways to stop, fastest first) -->

There are three ways to stop, and only one of them cuts power.

| Way | What it does | Use it when |
| --- | --- | --- |
| **Stop after this card** (any screen with a job) | The card being moved is finished, then the job ends | You want the machine to stop working |
| **Stop now** (press and hold, so a brush of the screen does nothing; always on the machine's Home, in the ⋯ menu on the phone; `OPEN`: how long it must be held → `app`) | A software stop: every motor, the pump and the valve stop at once, so **a card being carried drops** and has to be found afterwards | Something is about to go wrong and the machine must not make one more move |
| **Pull the 24 V plug** at the left end of the lift tower | Cuts the power to every motor, the pump, the valve and the lights; the Pi keeps running and keeps the catalog | You need everything to stop for certain |

**Stop now is not an emergency stop.** It is a command the software sends; it works only while the Pi, the app and
the control board are working. The machine has no emergency stop button.

## 3. Add cards
<!-- source: screen "Add cards" (software/app/wireframes.html, section 2); docs/ARCHITECTURE.md "Filing (intake)" (a face-down stack on the feed tray); ADR-0016 Amendment 4 (trays pulled by the lip, held by a magnet) -->

To add cards, put them on the feed tray and start the job. The machine photographs each card, names it, and files it
in a pocket; you can leave it to work. A deck coming back goes in the same way: each card is matched to the copy that
went out.

### Step 3.1 · Pull out the feed tray

- **Screen:** Add cards
- **Picture:** required (which of the three trays is the feed tray; the lip along the top of its face) — `img/U-3.1.png`, not rendered yet
- **Do:** At the left of the three trays, pull the feed tray out by the lip along the top of its face.
- **Check:** The tray slides out toward you, and the Add cards screen shows the feed tray open.
- **If not:** If it does not come, pull straight toward you by the lip: a magnet holds it shut, and nothing else does.

### Step 3.2 · Lay the stack of cards face down on the feed tray

- **Screen:** Add cards
- **Picture:** required (a stack lying face down, square in the tray) — `img/U-3.2.png`, not rendered yet
- **Way round:** Face down: you see the cards' backs. `OPEN`: whether every card's top must point the same way → `vision` (proposed in finding T-0207)
- **Do:** Lay the stack face down and square in the tray, no higher than the tray's sides.
- **Check:** The stack lies flat and square, and no card sticks out over the tray's edges.
- **If not:** Straighten bent cards before they go in. `OPEN`: how many cards the tray takes, from the bench → B-002

### Step 3.3 · Push the feed tray back in

- **Screen:** Add cards
- **Picture:** none needed
- **Do:** Push the feed tray straight in until its magnet pulls it shut.
- **Check:** The tray's face is flush with the bin front, and the screen shows the feed tray shut.
- **If not:** If the screen still shows it open, pull it out a little and push it in again.

### Step 3.4 · Start adding

- **Screen:** Add cards
- **Picture:** none needed
- **Do:** On the Add cards screen, tap **Start adding**.
- **Check:** The screen shows how many cards it expects and how long it will take, and the machine starts to move. It stops by itself when the tray is empty.
- **If not:** If the button is greyed, the screen says why: a tray open, a cover off, or a question waiting under **Needs attention**. Answer that first.

### Step 3.5 · Wait for the job to finish

- **Screen:** Add cards
- **Picture:** none needed
- **Do:** Leave the machine alone until the Add cards screen says **Done**.
- **Check:** The screen counts the cards identified exactly, those filed with a printing to pick (listed under **Review**), and those put in the reject tray.
- **If not:** If the machine asks for you, the prompt says what to do (chapter 8).

### Step 3.6 · Empty the reject tray

- **Screen:** Add cards
- **Picture:** none needed
- **Do:** Take every card out of the reject tray, the right-hand one of the three, leaving the tray pushed fully in.
- **Check:** The reject tray is empty and shut. Straighten those cards and add them with your next stack.
- **If not:** If the same card is rejected twice, `OPEN`: what to do with a card the machine cannot name → `app`, `vision`

**Chapter check.** The counts on the Done screen add up to the number of cards you put on the feed tray, and the
feed tray is empty.

### Cards that come back on the reject tray
<!-- source: docs/architecture "Filing (intake)"; docs/interfaces/ICD-06-vision.md section 5 (a card newer than the card data is never filed as the wrong printing) -->

A card goes to the reject tray when the machine cannot name it with confidence. A card printed after your card data
was made is never filed as the wrong printing: it is filed by name with its printing left to pick, or rejected.
Updating the card data (chapter 10) lets the machine name it.

## 4. Search
<!-- source: screen "Search"; requirement R4 -->

> OPEN: searching by name, what "in", "out" and "missing" mean, and correcting a card, written once the app shell is built → `app`

## 5. Retrieve a card or a deck
<!-- source: screen "Retrieve" (software/app/wireframes.html, section 4: estimate first, always); requirement R3; ADR-0016 Amendment 4 (the tray is pulled by its lip); docs/interfaces/ICD-04-service-api.md section 2b (retrieved_tray_not_empty) -->

To get cards out, make a pull list, ask the machine what it will take, and start. The machine brings the cards to
the retrieved tray, the middle one, and tells you when they are ready.

### Step 5.1 · Make a pull list on the Retrieve screen

- **Screen:** Retrieve
- **Picture:** none needed
- **Do:** On the phone, paste a decklist into **Paste a decklist**, or add cards from Search with **Add to pull list**.
- **Check:** Each card you want is on the Retrieve screen's list.
- **If not:** The machine's own screen has no decklist box: paste decklists on the phone (More › Phone shows a code to open it).

### Step 5.2 · Ask for an estimate

- **Screen:** Retrieve
- **Picture:** none needed
- **Do:** On the Retrieve screen, tap **Estimate**.
- **Check:** The screen shows the cards it will bring out, the card moves, the time, and the cards it cannot bring: out in a deck, or not owned. Nothing moves yet.
- **If not:** If a card you own shows as "waiting for a check", its pocket is not trusted until the machine checks it; the estimate includes that time.

### Step 5.3 · Start the retrieval

- **Screen:** Retrieve
- **Picture:** none needed
- **Do:** On the Retrieve screen, tap **Start: bring out** and the number of cards.
- **Check:** Home shows the job and its progress, and the machine starts to move.
- **If not:** If the button is greyed, the screen says why: a tray open, a cover off, the retrieved tray full, or a question waiting under **Needs attention**.

### Step 5.4 · Wait until the cards are ready

- **Screen:** Home
- **Picture:** none needed
- **Do:** Leave the machine alone until Home says the cards are ready in the retrieved tray.
- **Check:** Home shows **Ready** and the number of cards in the retrieved tray.
- **If not:** A new deck can take a long time: the estimate said how long. If the machine asks for you, the prompt says what to do (chapter 8).

### Step 5.5 · Take every card from the retrieved tray

- **Screen:** Home
- **Picture:** none needed
- **Do:** Pull out the retrieved tray, the middle one of the three, by its lip, and take every card from it.
- **Check:** The tray is empty.
- **If not:** If you want only some of them, take them all anyway and keep the rest aside: the machine counts the tray as all or nothing.

### Step 5.6 · Push the retrieved tray back in

- **Screen:** Home
- **Picture:** none needed
- **Do:** Push the retrieved tray straight in until its magnet pulls it shut.
- **Check:** The cards are marked as out, in the deck you named or as "no deck", and Home no longer shows them waiting.
- **If not:** If the machine finds cards left in the tray, it asks whether you took them all or put them all back: take the rest and answer **Took them all**, or answer **Put them all back**.

**Chapter check.** Every card you asked for is in your hand, and Decks lists them as out.

### How long it takes
<!-- source: lanes/app/findings/T-0019.md (a new deck is a long job; returning a deck together makes the next pull fast); lanes/qa/thresholds.md -->

> OPEN: how long a card and a deck take on a real machine; the estimate screen gives the machine's own figure → B-002

## 6. Decks: what is out, and returning it
<!-- source: screen "Decks"; requirements, Want: checked out to a deck and checked back in -->

> OPEN: the Decks screen, missing cards and writing one off, written once the app shell is built → `app`

## 7. Review: choosing the right version of a card
<!-- source: screen "Review"; lanes/vision/findings/T-0073.md (the machine knows the card but often asks which version) -->

> OPEN: the Review screen and confirming a page of best guesses, written once the app shell is built → `app`

## 8. When the machine asks for you
<!-- source: screen "Needs attention"; software/service/STATE_MACHINE.md; docs/interfaces/ICD-04-service-api.md sections 2b and 2c -->

When the machine needs a hand it stops, says so on Home and on the phone, and shows a prompt. The prompt names what
happened, where, and which cover to take off. Answer it from the phone or the machine's screen.

### A card is stuck in a pocket
<!-- source: ADR-0018 (top level through the lid, bottom level through the back cover; magnets; nothing moves with a cover off; not unplugged); docs/interfaces/ICD-04-service-api.md section 2b (jam: pushed_in, taken_out; one touch to check; the cover named by column); software/app/wireframes.html "Prompt: a card is stuck (jam)"; ADR-0025 decision 4 -->

A card has lodged in a pocket's mouth. The machine has parked its retriever in the lift tower and holds it there.
A card on the **top level** is reached from above, with that column's lid off. A card on the **bottom level** is
reached from behind, with that column's back cover off. The machine stays plugged in.

### Step 8.1 · Read where the card is stuck

- **Screen:** Card stuck
- **Picture:** none needed
- **Do:** On the Card stuck prompt, read the level, the column and the cover it names.
- **Check:** The prompt names the top or the bottom level, a column counted from 1 at the lift tower, and either "the lid over column" or "the back cover behind column" with that number.
- **If not:** `OPEN`: what the prompt says when the service cannot name a cover → `app`

### Step 8.2 · Lift the named lid straight up, for a top-level card

- **Screen:** Card stuck
- **Picture:** required (which lid is over which column, counted from the lift tower) — `img/U-8.2.png`, not rendered yet
- **Warning:** **Stop now** on the screen is not an emergency stop: it drops a card being carried. The machine starts no move while a cover is off, and a move already running finishes first. To cut all power to the motors at once, pull the 24 V plug at the left end of the lift tower.
- **Do:** Over the column the prompt names, lift that lid straight up off its magnets and set it aside.
- **Check:** The pockets of that column's top bin are in view, and the prompt's answer buttons wait for the lid to go back.
- **If not:** If the prompt names a back cover, skip this step and do steps 8.3 and 8.4 instead.

### Step 8.3 · Turn the machine so you can reach behind it, for a bottom-level card

- **Screen:** Card stuck
- **Picture:** none needed
- **Do:** Turn the machine or pull it forward on its table until you can reach its back.
- **Check:** You can see the back covers, one behind each column.
- **If not:** If a cable stops it moving, move it less and reach round the end instead.

### Step 8.4 · Lift off the named back cover

- **Screen:** Card stuck
- **Picture:** required (which back cover is behind which column) — `img/U-8.4.png`, not rendered yet
- **Warning:** As in step 8.2: Stop now is not an emergency stop; the 24 V plug is.
- **Do:** Behind the column the prompt names, lift that back cover off its magnets and set it aside.
- **Check:** You see into the bottom bin over its pocket walls, and the prompt's answer buttons wait for the cover to go back.
- **If not:** If it does not come away, lift it a little first: its top edge sits under the lid's lip.

### Step 8.5 · Push the stuck card flat onto its pile, or take it out

- **Screen:** Card stuck
- **Picture:** none needed
- **Do:** In the pocket the prompt names, push the stuck card down flat onto the pile, or take it out of the machine.
- **Check:** The pocket's mouth is clear, and the card lies flat on its pile or is in your hand.
- **If not:** If it will not lie flat, take it out: the machine files it again when you next add cards.

### Step 8.6 · Put the cover back

- **Screen:** Card stuck
- **Picture:** none needed
- **Do:** Set the cover you took off back in its place until its magnets pull it home.
- **Check:** The prompt's answer buttons come alive: the machine sees every cover on.
- **If not:** If the prompt says **Still open**, check that every lid and back cover is down, the end cap is on, and every column is pushed up against the one before.

### Step 8.7 · Answer what you did with the card

- **Screen:** Card stuck
- **Picture:** none needed
- **Do:** On the prompt, tap **Pushed it onto the pile** or **Took it out**, whichever you did.
- **Check:** The prompt says it is checking the pocket with one touch, then that the pocket is right, and the job carries on.
- **If not:** If the touch disagrees, your answer is kept, the pocket is marked not trusted and the job carries on around it; check it later from **Needs attention**. A card you took out goes on the feed tray with your next stack.

### A card is loose inside
<!-- source: docs/interfaces/ICD-04-service-api.md section 2b (loose_card: one answer, looked; motors released; where names only the column the head was over, "near"; no touch checks the answer; HOME after it; a found card comes back through the feed tray) and section 2c (after Stop now or a controller shutdown the loose card comes once the fault is answered); ADR-0018 "Reaching a dropped card" (on the pocket walls, in the trough, or at the foot of the tower well; back cover off; the retriever slides by hand); software/app/wireframes.html "Prompt: a card dropped inside" -->

The machine lost its grip on a card where no pocket could catch it. The card is now listed as missing. The machine
has released the retriever's motors, so it slides along by hand, and the prompt names the column the card fell near.
It lies on top of the pocket walls, in the trough along the bottom behind the bases, or at the foot of the lift
tower. After **Stop now**, or when the machine stopped itself, this prompt comes once you have answered that one.

### Step 8.8 · Lift off the back cover the prompt names

- **Screen:** Card dropped
- **Picture:** none needed
- **Warning:** As in step 8.2: Stop now is not an emergency stop; the 24 V plug is. The machine starts no move while a cover is off.
- **Do:** Behind the column the prompt names, lift that back cover off its magnets and set it aside.
- **Check:** You see over the bottom bin's pocket walls, and over the base's rear wall into the trough below.
- **If not:** To reach the back, turn the machine as in step 8.3. If the prompt names a lid, lift that lid as in step 8.2 instead.

### Step 8.9 · Look for the card along the pocket walls and the trough

- **Screen:** Card dropped
- **Picture:** none needed
- **Do:** Through the opening, look along the pocket walls and the trough, sliding the retriever aside by hand where it hides the floor.
- **Check:** You have found the card, or you have looked along all of the trough you can see.
- **If not:** It may lie at the foot of the lift tower: look there from behind column 1, with that column's back cover off too.

### Step 8.10 · Take out the card you found

- **Screen:** Card dropped
- **Picture:** none needed
- **Do:** Over the base's rear wall, lift the card out of the machine.
- **Check:** The card is in your hand and nothing else lies in the trough.
- **If not:** If you did not find it, go on to step 8.11: the card stays listed as missing under **Decks**, and comes back to its record if it turns up later through the feed tray.

### Step 8.11 · Put the back cover back

- **Screen:** Card dropped
- **Picture:** none needed
- **Do:** Set each cover you took off back in its place until its magnets pull it home.
- **Check:** The prompt's **I've looked** button comes alive: the machine sees every cover on.
- **If not:** If the prompt says **Still open**, check that every lid and back cover is down, the end cap is on, and every column is pushed up against the one before.

### Step 8.12 · Answer that you have looked

- **Screen:** Card dropped
- **Picture:** none needed
- **Do:** On the prompt, tap **I've looked**.
- **Check:** The prompt says the machine is finding home, the retriever goes back to the lift tower, and the job carries on.
- **If not:** A card you found goes on the feed tray with your next stack: it goes back to its own record. If the machine stops again, its prompt says why (below).

**Chapter check.** Every cover is on, Home shows the job running again or finished, and nothing waits under **Needs
attention** for the card that was stuck or dropped.

### The machine stopped itself
<!-- source: docs/interfaces/ICD-04-service-api.md section 2c (the nine fault causes and what each asks a person to look at; one answer, fault_cleared, which runs recovery from the machine's record) and section 2b (a card on the cup stays held with the pump on); software/service/STATE_MACHINE.md sections 4, 7 and 8 (what recovery does; a cancelled call is answered by the app itself); software/app/openapi.yaml FaultCause; software/app/wireframes.html "More states" (the prompts drawn for three causes) -->

When something goes wrong that the machine cannot sort out alone, it stops, says on Home that it stopped itself,
and shows a prompt naming what happened and what to look at. Nothing moves until you answer. A card that was on
the cup stays held there: leave it, it is set down once the machine carries on. Put back any cover you lift before
you answer: the answer button waits until every cover is on. When you answer, the machine picks up from its own
record of the card it was moving: it finishes that card's move, or stops again and says why.

| What the prompt says happened | What to do | What the machine does when you answer |
| --- | --- | --- |
| The cup's touch switch did not work: it touched down and never felt anything, or felt something before it moved | Lift the lift tower's lid. Check that the cup moves up and down freely on its spring and that its wire is plugged in. Put the lid back and answer | Finds home and finishes the card's move. If the switch still does not work, the same prompt comes back |
| The retriever did not reach home | Lift the lift tower's lid and look for anything in the retriever's way; take it out. Put the lid back and answer | Finds home again and finishes the card's move. If the same prompt comes back, a home switch or its wire may be broken: a broken wire reads as a pressed switch. `OPEN`: how to find which switch → `docs` (after the first build) |
| It tried to finish a move several times and was refused each time | Lift the lift tower's lid and look for anything out of place: a card, a loose part, a cable in the way. Put the lid back and answer | Tries to finish the card's move again. `OPEN`: how to restart the machine if the prompt keeps coming back → `app` |
| The controller is not answering, and whether its last move finished is not known | Check the USB cable between the Pi and the control board, at both ends, and that the 24 V plug is in at the left end of the lift tower. `OPEN`: where that cable is reached in the closed machine → `cad`, `elec` | Finds home and finishes the card's move from its record. A held card stays held until then |
| A sensor could not be read: it names the vacuum sensor, the camera or a tray switch | Check that sensor's cable where it plugs into the Pi. `OPEN`: where each of those plugs is reached in the closed machine → `cad`, `elec` | Finds home and finishes the card's move from its record |
| You, or someone, pressed **Stop now** | Make sure nothing and nobody is in the machine and every cover is on, and answer that it is safe to go on | Restarts the controller and finds home. A card that was being carried has dropped: the Card dropped prompt follows (above) |
| The controller stopped by itself: it lost contact with its board, or a motor driver failed | Check the USB cable and the 24 V plug, as for a controller that is not answering, and answer | Restarts the controller, waits for it, finds home and looks for the card it was carrying. A card that dropped brings the Card dropped prompt. If the controller stops again during this, the same prompt comes back and nothing restarts until you answer again |
| It could not count the columns: the prompt says why (the end cap off, a joint not pushed home, more than four columns) | Check that the end cap is on and every column is pushed up against the one before. If you took a column off while the power was off, put it back. Answer | Counts the columns again and finishes what it was doing. If the count still fails, the same prompt comes back |

A fault the machine causes itself by cancelling one of its own commands is answered by the app at once; you never
see it. Each of these has a name in the machine's record: chapter 11 lists them.

### A cover was lifted during a job
<!-- source: docs/interfaces/ICD-04-service-api.md section 2b (cover_open: nothing_moved, cards_touched; every storage pocket holding cards is touched before it is trusted); ADR-0018 (a move in progress finishes, then everything holds); software/app/wireframes.html "Prompt: a cover was lifted without being asked" -->

If a cover comes off while the machine works and no prompt asked for it, the machine finishes the move it is making
and stops. Put the cover back. The prompt then asks whether you moved, added or took out any card: answer
**No, nothing** or **Yes, I touched some cards**. Either way the machine touches every pocket that holds cards before
it trusts them again, because it cannot tell which cover came off; **Yes** also marks them for a check.

### A tray was opened while the machine held a card over it
<!-- source: docs/interfaces/ICD-04-service-api.md section 2b (tray_open: closing the tray answers it; the card is set down once the tray is seated); software/app/wireframes.html "Prompt: a tray is open" -->

The machine holds the card above the tray and waits as long as it takes. Push the tray back in until its magnet pulls
it shut: that is the answer, and the machine sets the card down.

### A pocket the machine no longer trusts
<!-- source: docs/interfaces/ICD-05-catalog-schema.md (suspect pocket); screen "Needs attention" -->

> OPEN: the two answers ("the pocket is right", "check it again") and when to choose each → `app`

### A missing card
<!-- source: docs/interfaces/ICD-05-catalog-schema.md section 3.7; INBOX line from T-0075 -->

> OPEN: where a missing card is listed and how a found one comes back through the feed tray → `app`

## 9. Export for Moxfield
<!-- source: screen "Export and setup"; ADR-0011 decision 4; requirement R4 -->

> OPEN: exporting the collection or a deck as a file and importing it on Moxfield, written once the app shell is built → `app`

## 10. Maintenance
<!-- source: release/MANIFEST.md row "User manual" (must cover maintenance); contents unknown until the first build -->

> OPEN: what wears, what to clean and how often, from the first build → `docs` (after the first build)

### Keeping the card data current
<!-- source: docs/interfaces/ICD-06-vision.md section 5 (updated on the Pi only when the user asks; the previous file kept; the swap between two cards); lanes/vision/findings/T-0108.md (Setup → Check for an update); release/firmware/README.md step 4 (a newer index from the app, or from incoming/ and the install run again) -->

The card data is what the machine compares each card with. The project publishes new card data when new sets come
out. The machine never fetches it by itself: you ask for it. The new data is checked before it is used, it is
swapped in between two cards, the card data it replaces is kept one step back, and no card already filed changes.

### Step 10.1 · Check for new card data on the setup screen

- **Screen:** Export and setup
- **Picture:** none needed
- **Do:** On the Export and setup screen, beside the card data's date, tap **Check for an update**.
- **Check:** The card data's date is now the newest the project has published, or the screen says it already is.
- **If not:** `OPEN`: the app's request for this, and the screen's wording when there is no internet → `app` (proposed in finding T-0207)

**Chapter check.** The setup screen shows the card data's date, and a card from the newest set you own is identified
when you add it.

> OPEN: going back to the card data kept one step back, if a new one names cards worse → `app`, `vision` (proposed in finding T-0207)

## 11. Troubleshooting
<!-- source: release/MANIFEST.md row "User manual"; docs/interfaces/ICD-03-motion.md (error strings) -->

> OPEN: a table of symptoms and what to do, from the first build → `docs` (after the first build)

### Names in the machine's record
<!-- source: software/app/openapi.yaml FaultCause (nine names); docs/interfaces/ICD-04-service-api.md section 2c; docs/interfaces/ICD-03-motion.md section 3 (the controller's own error names, which the service turns into these) -->

The screens never show these names; the machine's record does. Each is one row of "The machine stopped itself" in
chapter 8. The controller's own error names (those starting `E_`, and Klipper's messages) never reach a screen: the
service turns each into one of these.

| Name | Chapter 8 row |
| --- | --- |
| `switch_failed` | The cup's touch switch did not work |
| `home_failed` | The retriever did not reach home |
| `recovery_failed` | It tried to finish a move several times and was refused each time |
| `link_lost` | The controller is not answering |
| `sensor_failed` | A sensor could not be read |
| `stopped` | Someone pressed **Stop now** |
| `shutdown` | The controller stopped by itself |
| `wall_count` | It could not count the columns |
| `cancelled` | Never shown: the app answers it by itself |

### Opening the machine to clear a fault
<!-- source: ADR-0018 (eight covers on magnets: five lids on top, three back covers; nothing else comes off; not unplugged; nothing moves with a cover off) -->

Only the covers come off: the lids on top (one over each column, one over the lift tower, one over the end cap) and
the back covers (one behind each column). Each is held by magnets and comes off by hand, with no tool. Everything
else carries the machine and stays on. While any cover is off the machine starts no move. Take a cover off only when
a prompt asks for it; a cover lifted during a job pauses the job and, once it is back, the machine asks whether any
card was moved and touches the pockets before it trusts them again.

## 12. Adding storage
<!-- source: requirement R10; ADR-0027 (the wall grows one column at a time); lanes/app/findings/T-0170.md (add_column and column_missing prompts) -->

> OPEN: adding a column and taking one off, following the app's "Add a column" prompt → T-0172

## Words used in this manual
<!-- source: STYLE.md "Words"; docs/ARCHITECTURE.md section 1 -->

> OPEN: the word list, gathered once the chapters are written → `docs`
