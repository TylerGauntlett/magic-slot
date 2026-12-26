# User manual

Status: Draft (T-0021, T-0207, 2026-12-11; T-0267, 2026-12-13; T-0172 and T-0370, 2026-12-23; T-0301, 2026-12-24). Chapters 3, 5 and 8 (a stuck card, a loose card, the machine stopping itself), the card-data and calibration parts of chapter 10 and chapters 12 to 15 (adding a column, taking one off) are written from the design and the app's screen sketches; no app is built and nothing has been followed on hardware, so button names may change. The other chapters are open. Chapters 2 to 9 follow the app's screens. Steps follow `STYLE.md` and pass `python3 lanes/docs/check_guides.py`.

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
- **Do:** Pull out the reject tray, the right-hand one of the three, empty it, and push it fully in again.
- **Check:** The reject tray is empty and shut. The machine looks at it for a few seconds and asks nothing. Straighten those cards and add them with your next stack.
- **If not:** If the machine says cards are still in the reject tray, take all of them, or put back any you took, and press the button that says which. If the same card is rejected twice, `OPEN`: what to do with a card the machine cannot name → `app`, `vision`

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
<!-- source: screen "Retrieve" (software/app/wireframes.html, section 4: estimate first, always); requirement R3; ADR-0016 Amendment 4 (the tray is pulled by its lip); docs/interfaces/ICD-04-service-api.md sections 2b (retrieved_tray_not_empty) and 2e (decklists); lanes/app/findings/T-0342.md -->

To get cards out, make a pull list, ask the machine what it will take, and start. The machine brings the cards to
the retrieved tray, the middle one, and tells you when they are ready.

**A pasted decklist brings any printing.** A line names a card, not a printing: the machine brings the copies of that card it can
reach soonest. You own a Lightning Bolt from Magic 2010 and one from Alpha, and paste `1 Lightning Bolt (M10) 146`: either one may come out, because the
set and number on a line are read and dropped. The number on a deck site is the printing you picked there, not the one in your
machine. If you want one certain printing, find it in Search and add that copy to the pull list.

Paste the list as the site shows it, one card a line: `4 Lightning Bolt`, `4x Lightning Bolt` or the name alone for one copy.
Sideboard, commander and companion come out with the deck; cards under `Maybeboard`, `Considering` or `Tokens` stay in. If the
machine cannot read a line or does not know the name, nothing moves, and the app shows you which lines to mend.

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
- **If not:** If you want only some of them, take them all anyway and keep the rest aside: the machine counts the tray as all or nothing. To give the rest back, add them as in chapter 3.

### Step 5.6 · Push the retrieved tray back in

- **Screen:** Home
- **Picture:** none needed
- **Warning:** Once the tray is shut the machine moves by itself: it reaches over to look whether the tray is empty. Keep your hands out.
- **Do:** Push the retrieved tray straight in until its magnet pulls it shut.
- **Check:** The machine looks at the tray and asks nothing. The cards are marked as out, in the deck you named or as "no deck", and Home no longer shows them waiting.
- **If not:** If the machine finds cards left in the tray, it asks about them. If you left some, take the rest and push the tray in: it looks again by itself. If you did take them all, answer **I took them all, check again**. Or put back every card you took and answer **I put them all back**: nothing is marked as out.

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
| The retriever did not reach home | Lift the lift tower's lid and look for anything in the retriever's way; take it out. If the retriever stands half out of the tower, do as "The retriever stands half out of the lift tower" says, below. Put the lid back and answer | Finds home again and finishes the card's move. If the same prompt comes back, a home switch or its wire may be broken: a broken wire reads as a pressed switch. `OPEN`: how to find which switch → `docs` (after the first build) |
| It tried to finish a move several times and was refused each time | Lift the lift tower's lid and look for anything out of place: a card, a loose part, a cable in the way. Put the lid back and answer | Tries to finish the card's move again. `OPEN`: how to restart the machine if the prompt keeps coming back → `app` |
| The controller is not answering, and whether its last move finished is not known | Check the USB cable between the Pi and the control board, at both ends, and that the 24 V plug is in at the left end of the lift tower. `OPEN`: where that cable is reached in the closed machine → `cad`, `elec` | Finds home and finishes the card's move from its record. A held card stays held until then |
| A sensor could not be read: it names the vacuum sensor, the camera or a tray switch | Check that sensor's cable where it plugs into the Pi. `OPEN`: where each of those plugs is reached in the closed machine → `cad`, `elec` | Finds home and finishes the card's move from its record |
| You, or someone, pressed **Stop now** | Make sure nothing and nobody is in the machine and every cover is on, and answer that it is safe to go on | Restarts the controller and finds home. A card that was being carried has dropped: the Card dropped prompt follows (above) |
| The controller stopped by itself: it lost contact with its board, or a motor driver failed | Check the USB cable and the 24 V plug, as for a controller that is not answering, and answer | Restarts the controller, waits for it, finds home and looks for the card it was carrying. A card that dropped brings the Card dropped prompt. If the controller stops again during this, the same prompt comes back and nothing restarts until you answer again |
| It could not count the columns: the prompt says why (the end cap off, a joint not pushed home, more than four columns) | Check that the end cap is on and every column is pushed up against the one before. If you took a column off while the power was off, put it back. Answer | Counts the columns again and finishes what it was doing. If the count still fails, the same prompt comes back |

A fault the machine causes itself by cancelling one of its own commands is answered by the app at once; you never
see it. Each of these has a name in the machine's record: chapter 11 lists them.

### The retriever stands half out of the lift tower
<!-- source: ADR-0020 Amendment 1 items 3 and 4 (the crossing out of the tower; the tower's seam); ICD-01 section 5, "The lift's stop in the tower" (why not with the lid off on the top level) and "Where the first raise has no ceiling"; ICD-04 section 2c, home_failed; the rod and the coupler turned by hand: SETUP.md chapter 4 (its "If not"), ASSEMBLY.md chapter 15; lanes/app/findings/T-0467.md -->

If the power went off just as the retriever was leaving the lift tower, or coming back to it, at the bottom level, the
machine cannot find home from there: its lift pushes up against the first bin and stops. You end this by sliding
the retriever into the tower. The motors are off, and they stay off while the lid is off. The **post** is the upright bar that rides
along the wall, the **arm** is the beam that reaches forward from it, and the **rod** is the threaded rod beside the
post, on the lift tower's side.

1. Lift the lift tower's lid off. Look down for a card, a loose part or a cable in the way, and take it out.
2. See how high the arm stands. If it is **about 10 cm below the rim**, with its side under the first bin, go on with 3. If it is **at
   the very top**, just under where the lid was, do not slide the post: with the lid off, that would push a small switch on the arm against
   a stop. Go to 6: from there the machine finds home by itself.
3. Turn the rod between two fingers, whichever way lifts the arm, until the arm stops against the bin above it. It may be
   there already. **Never slide the post before this:** the cup may be down in a pocket, and this lifts it out. If the arm
   goes up past the bin's edge, the retriever is in the tower already: go to 6.
4. Turn the rod back about a quarter turn, until the arm hangs free of the bin. No further, or the cup comes down on the pockets' walls.
5. Slide the post gently toward the tower's outer wall until it stops. If it does not move, do not force it: check that the
   arm hangs free, take off the first back cover, and look for a card or a cable at the post's foot. If it still does not
   move, leave it there.
6. Put the lid back, and any back cover you took off, and answer the prompt. If the lid does not lie flat, the arm stands
   too high: turn the rod, below the arm, whichever way lowers it, until the lid does.

If the retriever stands anywhere else along the wall, leave it, even with its cup down in a pocket: the machine always
lifts the cup out before it moves sideways.

If the same prompt comes back with the arm at the very top and the post just outside the tower, put the tower's lid
back **first**. Then take off the first back cover, slide the post from behind a finger's width away from the tower, put
the cover back and answer.

> OPEN: whether a hand turns the rod and slides the post as easily as this says; nobody has done it on a built machine → `docs` (after the first build)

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

### Calibrating the machine again
<!-- source: docs/interfaces/ICD-03-motion.md section 6 b ("After changing the cup, run a full calibration"; "Restore": the record wins); docs/interfaces/ICD-05-catalog-schema.md sections 3.11 and 3.12; docs/interfaces/ICD-04-service-api.md section 2.1 (calibrate, full); lanes/app/findings/T-0323.md; lanes/docs/findings/T-0370.md -->

A **full calibration** finds every pocket and tray again by touch. The machine does not ask for one after either of
these, so start it yourself:

| After you | Why |
| --- | --- |
| Changed the suction cup, even for the same model | Every pocket's place was found with the old cup. With a new one the machine may aim beside the middle of a pocket |
| Put the catalog back from a backup | The backup holds the calibration of the day it was made. At its next start the machine goes back to those older places, and does not say so |

Chapter 7 of the setup guide lists the other times. The cards in the pockets stay where they are; only the three trays
must be empty.

### Step 10.2 · Empty the three trays before a full calibration

- **Screen:** Home
- **Picture:** none needed
- **Do:** Empty each of the three trays, pulling it out by the lip along the top of its face, and leave it pushed fully in.
- **Check:** Home shows all three trays shut.
- **If not:** If a tray shows open, pull it out and push it in again until the magnet holds it.

### Step 10.3 · Start the full calibration

- **Screen:** More
- **Picture:** none needed
- **Warning:** From here the machine moves by itself. Keep every cover on and hands out until it says it has finished.
- **Do:** Open **More** › **Calibrate** and start the calibration of the whole machine, not of one bin or the camera.
- **Check:** Home says the machine is calibrating, and the retriever starts to move.
- **If not:** The app says what is in the way: a tray open, a cover off, a job running, or a question waiting under **Needs attention**. Put that right and start it again. `OPEN`: the button's name on the built screen → `app`

### Step 10.4 · Wait for the full calibration to finish

- **Screen:** Home
- **Picture:** none needed
- **Do:** Leave the machine alone until Home says the calibration has finished.
- **Check:** Home says the machine is idle.
- **If not:** If it stops and names a pocket, take that column's lid off and look for a card or a tool across the mouth of that pocket. Put the lid back and start again from step 10.3. If the app now asks for the camera to be calibrated, follow chapter 7 of the setup guide from "Pull out the feed tray".

### Changing the suction cup
<!-- source: lanes/app/findings/T-0323.md (Impacts → docs); ICD-03 section 6 b; release/bom/bom.csv S-005 -->

Use the same cup as the one that came off (S-005 in the parts list). Then **run a full calibration, steps 10.2 to
10.4, before the machine moves another card.**

> OPEN: how the cup is reached, unscrewed and replaced in the built machine, and how to tell that it is worn → `docs` (after the first build)

### Putting the catalog back from a backup
<!-- source: ICD-03 section 6 b, "Restore"; ICD-05 sections 3.11 and 3.12 (a copy of the database without its folder has no camera calibration); lanes/docs/findings/T-0370.md -->

Once the catalog is back and the machine has started, **run a full calibration, steps 10.2 to 10.4, before anything
else.** The catalog also lists the cards as they lay on the day of the backup: a card added, brought out or moved since
then is not where it says.

> OPEN: how a backup of the catalog is made and put back, and how the machine finds the cards moved since → `app` (proposed in finding T-0370)

**Chapter check.** The setup screen shows the card data's date, and a card from the newest set you own is identified
when you add it.

> OPEN: going back to the card data kept one step back, if a new one names cards worse → `app`, `vision` (proposed in finding T-0207)

## 11. Troubleshooting
<!-- source: release/MANIFEST.md row "User manual"; docs/interfaces/ICD-03-motion.md (error strings) -->

> OPEN: a table of symptoms and what to do, from the first build → `docs` (after the first build)

### What the app says, and what to do
<!-- source: docs/interfaces/ICD-04-service-api.md section 1 (no_card_data, guide_not_installed, wrong_address; "Whose requests"); docs/interfaces/ICD-03-motion.md section 3 (c) (a damaged settings file is moved aside at the next start); findings T-0324, T-0340, T-0348, T-0352 -->

| What you see | What it means | What to do |
| --- | --- | --- |
| "No card data on this machine" | The file the machine compares cards with is missing. Cards can be brought out, but no new card can be read | Connect the Pi to the internet, run the install again (step 3.5 of the setup guide), and restart the machine |
| "The guide pages are not installed on this machine" | The pages behind the help link are missing. Everything else works | The same: run the install again with the internet connected |
| "Open the app at the machine's own address" | The name you typed is not one of the machine's own. It answers only to those, so that no strange web page can give it orders | Type `http://card-catalog.local`, or `http://card-catalog`, or the machine's number, such as `http://192.168.1.20`. If you gave the Pi another name in the setup guide, use that one in place of `card-catalog` |
| The controller stopped, and clearing the message does not help, after the power went off during a calibration | A file with the machine's settings was cut short. The machine puts it aside at its next start and uses its own record | Turn the machine off and on, and clear the message if it still shows. You do not need to calibrate again |

To turn the machine off and on, pull both plugs, the 24 V one and the Pi's, wait until all lights are out, and plug both in again.
`OPEN`: how to shut the Pi down from the app first, so that pulling its plug cannot damage its card → `app` (proposed in finding T-0301)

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

## 12. Adding a column: the base and the bins
<!-- source: requirement R10; docs/decisions/ADR-0027-wall-grows-by-columns.md section 6, Amendment 3 as Amendment 4 leaves it (the order), and demo/grow.json (the same order as poses, swept in CI); cad/assembly.py ADDON_KIT and lanes/bom/build_bom.py ADDON_BOUGHT (what is in a column); docs/interfaces/ICD-04-service-api.md section 2.1 (add_column) and 2b -->

The wall grows one column at a time, always at the right-hand end. A column is two bins, one above the other, and
brings 12 more pockets `[derived from CAD: ADR-0027 section 7]`. No card already filed moves, nothing on the wall is
replaced or cut, and nothing is set by hand afterwards. The machine you
started with is the starter: the lift tower and columns 1 and 2. It takes two more columns and no fifth, because its
cables reach no further `[derived: ADR-0027 section 4]`.

**Leave the power on.** Both plugs stay in the whole time. The machine parks its retriever in the lift tower first,
and it can start no move from the moment the end cap comes off until the wall is closed again. If you take longer than
ten minutes its motors may let go `[derived: the 600 s of ICD-03 section 4]`: that is normal, but do not slide the
retriever out of the lift tower.

**The machine moves again by itself** as soon as the end cap and every cover are on. So the end cap goes on last, with
your hands out of the machine.

### What is in the column
<!-- source: cad/assembly.py ADDON_KIT; lanes/bom/build_bom.py ADDON_PRINTED, ADDON_BOUGHT, ADDON_NOT_PRICED; docs/interfaces/ICD-02-electrical.md section 6 (cover loop) -->

Make the column up on a table before you start: every piece in the second table is one thing in your hand. Nothing in
a column is powered; its only wires belong to the sensors that tell the machine whether its two covers are on.

| Part | ID or file name | How many |
| --- | --- | --- |
| Base | `bin_base`, P- not allocated | 1 |
| Bin, with its window pane | `bin_shell` and `bin_window`, P- not allocated | 2 of each |
| Clip | `bin_clip`, P- not allocated | 3 |
| Joint frame (the post, with a rib on top that holds the top guide rail) | `bin_frame`, P- not allocated | 1 |
| Strut (the flat bar that joins the top of the post to the bin fronts) | `bin_strut`, P- not allocated | 1 |
| Rail keeper | `bin_keeper`, P- not allocated | 4 |
| Reed clip | `bin_reed_holder`, P- not allocated | 1 |
| Lid | `bin_lid`, P- not allocated | 1 |
| Back cover | `bin_back`, P- not allocated | 1 |
| Track rail and top guide rail, one 216 mm piece of each | cut from S-023 | 2 |
| Magnet, 6 × 3 mm | S-041 | 10 |
| Cover sensor | S-042 | 2 |
| Joint contact, a pair of magnetic halves | S-051 | 1 pair |
| Sensor wire, 28 AWG | S-077 | `OPEN`: the lengths to cut, once the wires' way through the base is drawn → T-0309 |
| Socket head screw M2 × 5 | F-007 | 2 |

Glue (S-073) and heat-shrink (S-080) are used up in making it. From the machine's own first build you also need the
assembly prop (`bin_prop`, P-011), a 1.5 mm hex key and a 2 mm hex key.

> OPEN: every fit below (pins and latch, clips, the post's snap, the screws in plastic) is as drawn; nothing has been printed, so no step here has been tried → B-005, B-006

**Every piece of a column is placed by hand.** Only the track rail and the toothed strip the retriever drives along
meet the ones before them by themselves, because they ride in on the base.

| In your hand | Made up beforehand | Goes on in |
| --- | --- | --- |
| The base | With its track rail piece lying in it and a joint contact half in each side wall | Step 12.3 |
| The bottom bin | With its window pane | Step 12.6 |
| The upper bin | With its window pane | Step 12.8 |
| Three clips | — | Step 12.9 |
| The post with the top guide rail piece | The rail pressed onto the post's rib, with its four keepers, and the reed clip with the back cover's sensor in it | Steps 13.1 and 13.2 |
| The strut and its two screws | Tied to the post by the two thin wires of the lid's sensor | Steps 13.3 and 13.4 |
| The lid's sensor | Hanging on its wires from the front of the strut | Step 13.5 |
| The lid | With its magnets | Step 13.6 |
| The back cover | With its magnets | Step 13.7 |

Two things come off the machine and go back on: the end cap, in one piece, and the strut at the right-hand end of the
wall, with its two screws. No lid or back cover of a standing column comes off.

> OPEN: the steps that make a column up. The base with its track rail and the post with its rail and sensors are made up as in the assembly guide, chapters 8 and 23, and those steps are not all written; how a joint contact half is held in the base is not drawn → `docs` (after T-0345), `cad`

> OPEN: how the sensors' wires at the foot of the new post are joined to the joint contacts in the new base. The base goes on first and the post last, nothing is soldered inside the machine, and no plug between them is named → `elec` (proposed in finding T-0172), T-0309

### Room for it
<!-- source: ADR-0027 section 7 (outside widths); demo/grow.json (how far the cap and base travel) -->

| Columns | Width of the machine | Pockets for your cards |
| --- | --- | --- |
| 2 (the starter) | 634 mm | 17 |
| 3 | 850 mm | 29 |
| 4 (the most) | 1,066 mm | 41 |

`[derived from CAD: ADR-0027 section 7]`. `OPEN`: how many cards a pocket holds → B-002

Clear the table to the right of the machine for two columns' width, about 430 mm `[derived from CAD: 2 × 216 mm]`: the new
base is pushed on from there.
Pull the machine forward, or turn it, until you can also reach the back of its right-hand end.

### Step 12.1 · Start "Add a column" in the app

- **Screen:** Export and setup
- **Picture:** none needed
- **Do:** On the Export and setup screen, tap **Add a column**.
- **Check:** The retriever drives into the lift tower and stops, and the screen says the machine is waiting for you and lists what to put on.
- **If not:** If the button is greyed or refused, the screen says why: a job still running, a tray open, a cover off, or a question waiting under **Needs attention**. Clear that first.

### Step 12.2 · Slide the end cap off to the right in one piece

- **Tools:** 2 mm hex key
- **Screen:** Export and setup
- **Picture:** required (the small round hole at the front of the end cap's base, halfway up beside the joint; the way the cap slides) — `img/U-12.2.png`, not rendered yet
- **Way round:** Hold the end cap low, by its base: its upper parts only stand on it.
- **Warning:** Slide it straight right for at least 50 mm `[derived from CAD: demo/grow.json, step cap_off]` before you lift or turn it: until then parts of the joint and the last post can still catch it.
- **Do:** Press the hex key into the small round hole at the front of the end cap's base and slide the whole cap right.
- **Check:** The cap is off with its lid still on, two tapered pins stand out of the last base, and the screen shows the wall open.
- **If not:** If it does not part, press the key in further and pull at the same time: the key pushes a small hooked arm free. `OPEN`: whether that is enough on a printed joint → B-006

### Step 12.3 · Push the new base onto the pins of the last base

- **Parts:** 1 × base with its track rail piece in it (`bin_base`, P- not allocated)
- **Tools:** none
- **Screen:** Export and setup
- **Picture:** required (the wall with two holes toward the machine; the rail's end toward the rail before it) — `img/U-12.3.png`, not rendered yet
- **Way round:** Open side up, the pedestals toward the back, the wall with two holes toward the machine.
- **Do:** From the right, slide the new base along the table onto the two pins until the latch clicks.
- **Check:** The front is one straight line with no gap at the joint, a pull by hand does not part it, and the two track rail ends touch.
- **If not:** If the latch does not click, look for strings of plastic on the pins and in their holes. To part the bases again, use the hex key as in step 12.2.

### Step 12.4 · Turn out the two screws of the last strut

- **Tools:** 1.5 mm hex key
- **Screen:** Export and setup
- **Picture:** required (the strut at the wall's right-hand end; its two screws on top, near the back) — `img/U-12.4.png`, not rendered yet
- **Do:** On top of the machine, at the right-hand edge of the last lid, turn out the two small screws of the strut.
- **Check:** Both screws are in your hand, and the strut lifts a little when you push it up from its front end.
- **If not:** If the strut does not move, look for a screw that is still in its thread.

### Step 12.5 · Lay that strut on the lid beside it

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** required (up, left, and down on the lid; its two wires still on; the post left standing) — `img/U-12.5.png`, not rendered yet
- **Warning:** Two thin wires stay on the strut. Move it no further than the lid beside it, and do not pull on them.
- **Do:** Lift the strut straight up about 12 mm, move it left about 24 mm, and set it down on the lid.
- **Check:** The strut lies on the lid by itself. The post behind it still stands, and the top guide rail does not move when you touch it `[derived from CAD: ADR-0027 Amendment 4; demo/grow.json]`.
- **If not:** If the post comes up with the strut, a screw is still in: put the strut back and do step 12.4 again.

### Step 12.6 · Lower the bottom bin onto the new base

- **Parts:** 1 × bin with its window pane (`bin_shell` and `bin_window`, P- not allocated)
- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Way round:** Pockets up, window to the front.
- **Do:** On the new base, lower the bin so the two short grooves under its front wall drop over the base's two tongues.
- **Check:** The bin's front is flush with its neighbour's. It does not slide left or right, and does not rock when you press on its middle.
- **If not:** If it slides, lift it and set it down again a little further back or forward. If it rocks, the base below is not pushed fully home (step 12.3).

### Step 12.7 · Stand the prop on the new bin

- **Parts:** 1 × assembly prop (`bin_prop`, P-011)
- **Tools:** none
- **Screen:** Export and setup
- **Picture:** required (where the prop stands; which way up) — `img/U-12.7.png`, not rendered yet
- **Way round:** Wide foot down, running left to right, the tall web upright.
- **Do:** On the new bin, stand the prop on the walls of the rear row of pockets, in the middle.
- **Check:** The prop stands by itself and does not rock. Its foot rests on pocket walls, not down inside a pocket.
- **If not:** Move it along until the foot spans the walls between two pockets.

### Step 12.8 · Set the upper bin on the prop and the bin below

- **Parts:** 1 × bin with its window pane (`bin_shell` and `bin_window`, P- not allocated)
- **Tools:** none
- **Screen:** Export and setup
- **Picture:** required (grooves over the tongues on the bin below; the prop under its back) — `img/U-12.8.png`, not rendered yet
- **Way round:** Pockets up, window to the front.
- **Warning:** The prop holds the bin from below only. A knock from the front tips it backward. Keep a hand near it until step 12.9 is done.
- **Do:** On the bin with the prop, lower the second bin so the grooves under its front wall drop over the two tongues below.
- **Check:** The two fronts are flush, the upper bin does not slide left or right, and it rests on the prop without rocking.
- **If not:** Lift it and set it down again until the grooves find the tongues. If something stops it at its left edge, the strut is not off yet (step 12.5).

### Step 12.9 · Push three clips into the joint between the two bins

- **Parts:** 3 × clip (`bin_clip`, P- not allocated)
- **Tools:** none
- **Screen:** Export and setup
- **Picture:** required (three small bow-tie slots across the joint; narrow end goes in first) — `img/U-12.9.png`, not rendered yet
- **Way round:** Narrow end first.
- **Do:** Where the two new bins meet at the front, push a clip by thumb into each of the three slots until it stops.
- **Check:** Each clip stops a little inside the front face.
- **If not:** A clip that stands proud is in narrow end last. Pull it out with a fingernail and turn it round.

### Step 12.10 · Pull the prop out through the back

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Do:** From behind the machine, slide the prop backward off the pocket walls and out.
- **Check:** The upper bin stays level with nothing under its back. Keep the prop: the next column needs it.
- **If not:** If the prop is held tight, a clip is not fully in: push all three again (step 12.9).

### Step 12.11 · Put the strut back over both columns

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** required (one tab in each column's slot; the rear end on the post's plate) — `img/U-12.11.png`, not rendered yet
- **Way round:** The way it came off: tabs down at the front, the two screw holes at the back.
- **Do:** From the lid, lift the strut, move it right over the seam, and lower it until both tabs drop into their slots.
- **Check:** The strut lies flat, level with the lid beside it, and one tab sits in the old column's bin and one in the new one's.
- **If not:** If it stands high at the front, a tab is beside its slot: check that the two upper bins' fronts are in line. If it stands high at the back, look for a wire under it.

### Step 12.12 · Tighten the strut's two screws

- **Parts:** 2 × socket head screw M2 × 5 (F-007) from step 12.4
- **Tools:** 1.5 mm hex key
- **Screen:** Export and setup
- **Picture:** none needed
- **Warning:** Do not leave the screws out, even though the strut looks held. A loose strut lets the top guide rail shift, and the machine misreads its pockets.
- **Do:** At the back of the strut, turn both screws in until their heads touch it.
- **Check:** Both heads are down, and the strut does not lift or rattle when you push it from below.
- **If not:** The thread is cut in plastic: if a screw turns without tightening, `OPEN`: what to do with a worn thread → B-006

**Chapter check.** From the front, the new column stands in one flat line with the wall, two windows one above the
other. Its top and back are open, and its right-hand side is open too. The old column still has its lid and back cover.

## 13. Adding a column: the rail, the covers and the end cap
<!-- source: ADR-0027 Amendment 3 steps 7 and 8 as Amendment 4 leaves them; demo/grow.json steps frame_on, covers_on, cap_on; software/service/STATE_MACHINE.md section 11 (what the machine does once the wall is closed) -->

The new post brings its own piece of top guide rail. Its left end goes in first, under the post you left standing. The
machine is still waiting: do not close the wall until step 13.8.

### Step 13.1 · Press the rail's left end up under the standing post

- **Parts:** 1 × joint frame with the top guide rail piece on it (`bin_frame`, P- not allocated; the rail is 216 mm of S-023)
- **Tools:** none
- **Screen:** Export and setup
- **Picture:** required (right end raised a little; the left end going in under the standing post's plate, against the rail before it) — `img/U-13.1.png`, not rendered yet
- **Way round:** The post hangs down at the right, behind the bins. The rail's row of magnets faces up. Hold the right end a little higher than the left.
- **Warning:** The new strut hangs from the post by two thin wires. Hold it in the same hand as the post, and do not let it drop.
- **Do:** From above, behind the new bins, slide the rail's left end under the standing post's plate and press it up until it clicks.
- **Check:** The left end touches the end of the rail before it, and does not fall when you hold only the right end.
- **If not:** If it does not click, look for strings of plastic on the standing post's rib and in the rail's slot. If it will not go under, raise the right end a little more.

### Step 13.2 · Lower the right end until the post stands on the base

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** required (the post's foot on the base's back wall, at the column's right-hand edge) — `img/U-13.2.png`, not rendered yet
- **Do:** At the right-hand end, lower the rail and its post until the post stands on the back wall of the new base.
- **Check:** The rail runs on level. A fingernail drawn along its underside, across the joint, does not catch.
- **If not:** If the nail catches, press the rail up at the joint once more. If the post stands high, look for a wire under its foot.

### Step 13.3 · Lower the new strut into place

- **Parts:** 1 × strut (`bin_strut`, P- not allocated)
- **Tools:** none
- **Screen:** Export and setup
- **Picture:** required (front tab in the new upper bin's slot; rear end on the post's plate; the sensor and its wires in front) — `img/U-13.3.png`, not rendered yet
- **Way round:** Tabs down at the front, the two screw holes at the back, the lid's sensor hanging free at the front.
- **Do:** At the new column's right-hand edge, lower the strut straight down onto the post's plate and the bin's front.
- **Check:** The strut lies flat front and back, its left-hand tab is in the slot of the new upper bin, and no wire is pinched under it.
- **If not:** Lift it, lay the two wires in the groove underneath, and lower it again.

### Step 13.4 · Tighten the new strut's two screws

- **Parts:** 2 × socket head screw M2 × 5 (F-007)
- **Tools:** 1.5 mm hex key
- **Screen:** Export and setup
- **Picture:** none needed
- **Warning:** As in step 12.12: the strut must be screwed down, not only laid in.
- **Do:** At the back of the new strut, turn both screws in until their heads touch it.
- **Check:** The screws cut their own thread, so they turn stiffly. The strut does not lift or rattle when you push it from below.
- **If not:** If a screw will not start, the strut is not down on the plate: do step 13.3 again.

### Step 13.5 · Press the lid's sensor into its pocket

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** required (the small pocket on top of the upper bin's front wall, near its right-hand end; the wires in the groove beside it) — `img/U-13.5.png`, not rendered yet
- **Way round:** Lying flat, its wires toward the strut.
- **Do:** On top of the new upper bin's front wall, lay the sensor in the small pocket near the right-hand end.
- **Check:** The sensor and its two wires lie below the top of the wall: a finger drawn across feels nothing standing out `[derived from CAD: lid_reed_cuts() in cad/parts/bin_shell.py]`.
- **If not:** If a wire stands out, lay it in the groove that runs from the pocket to the strut. Do not press on the sensor with a tool: it has glass inside.

### Step 13.6 · Lower the lid onto the new column

- **Parts:** 1 × lid (`bin_lid`, P- not allocated)
- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Way round:** Rib underneath, at the back.
- **Do:** Between the two struts, lower the lid straight down so its rib drops into the slot on top of the rail.
- **Check:** The lid lies flat, level with its neighbour, and the magnets pull it down over the last few millimetres.
- **If not:** A lid that rocks has its rib outside the slot, or the sensor from step 13.5 under it. Lift it straight up and look.

### Step 13.7 · Stand the back cover behind the new column

- **Parts:** 1 × back cover (`bin_back`, P- not allocated)
- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Way round:** Bosses at the top, facing the machine.
- **Do:** Behind the new column, set the cover's foot on the base's two rear tongues and tip its top in against the rail.
- **Check:** The magnets pull the cover's head onto the rail, and its top edge sits under the lid's rear lip.
- **If not:** A cover that will not close has its foot off the tongues: tip it back, reseat the foot and close it again.

### Step 13.8 · Push the end cap onto the new end

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Way round:** Hold it low, by its base, its open side toward the machine.
- **Warning:** The machine starts to move by itself once the end cap is on. Take tools, the prop and your hands out first.
- **Do:** From the right, slide the end cap along the table onto the new base's two pins until the latch clicks.
- **Check:** The front is one straight line to the end, and the screen shows the wall closed.
- **If not:** If the screen says **Still open**, check that every lid and back cover is down, the end cap is on, and every column is pushed up against the one before.

### Step 13.9 · Wait until the machine has checked the new column

- **Screen:** Export and setup
- **Picture:** none needed
- **Do:** Leave the machine alone until the screen says the new column is ready.
- **Check:** The screen shows one column more than before, and room for 12 more pockets of cards.
- **If not:** See "If the new column is not ready" below.

**Chapter check.** The wall is one flat front from the lift tower to the end cap and is closed on every side, the
screen counts one column more, and nothing waits under **Needs attention**.

### What the machine does by itself
<!-- source: software/service/STATE_MACHINE.md section 11; simulation/twin/TIMES.md (MEASURE_WALL); ADR-0027 section 6 and Amendment 1; findings T-0226, T-0229, T-0265 -->

1. It finds home in the lift tower.
2. It counts the columns: it drives right until it meets the end cap, and the distance tells it how many there are.
   The wider the wall, the longer it takes. `OPEN`: how long on a real machine → `docs` (after the first build)
3. It measures the new column's 12 pockets, and four pockets of the column before it, and checks that each new pocket
   is empty.
4. It adds the new pockets to its list and files cards there from now on. Every card you already had keeps its place.

You may stop it, or lose power, during any of this: the machine takes up the check of a new column again by itself the
next time it starts and counts the wall. While the check runs it starts no other job, and until the
check is done it files nothing in the new column.

### If the new column is not ready
<!-- source: docs/interfaces/ICD-04-service-api.md section 2.1 (check_columns, CHECK_TRIES), 2b (suspect_pocket), 2c (wall_count); software/service/jobs.py _add_column -->

| What the screen says | What to do |
| --- | --- |
| It could not count the columns | Follow that row in chapter 8: the end cap, and every joint pushed home |
| No column was added | The count came out as before. Check the joint of step 12.3 and the end cap, and start **Add a column** again |
| The check of the column stopped | The machine has tried twice. Look into the new column from above, with its lid off, for a card, a tool or a string of plastic; put the lid back and tap **Check the column again** |
| A pocket of the new column is not trusted | The machine felt something in it. Take the lid off (top level) or the back cover off (bottom level), empty the pocket, close it, and have the machine check that pocket again from **Needs attention** |

## 14. Taking a column off: the covers, the rail and the bins
<!-- source: ADR-0027 section 6 ("Empty a column") and Amendment 3 ("Taking a column off is the same list backward"); docs/interfaces/ICD-04-service-api.md section 2.1 (empty_column) and 2b (column_missing); finding T-0172 (the parking step, run in the twin) -->

Only a column you added comes off: columns 1 and 2, with the lift tower, are the machine. Take the right-hand one.
Its cards go to other pockets first, by themselves. **Leave the power on**, as when you added it.

If you take a column off with cards still in it, those cards stay in the machine's list as "not connected" until the
column is back. Carried by hand they can slide out of their pockets, so empty it first whenever there is room.

The sensors' wires that run from the column's post into its base are the `OPEN` of chapter 12.

### Step 14.1 · Empty the right-hand column from the app

- **Screen:** Export and setup
- **Picture:** none needed
- **Do:** On the Export and setup screen, tap **Empty a column** and choose the column with the highest number.
- **Check:** The machine moves the column's cards elsewhere, and the screen says that column is empty and can come off.
- **If not:** If the screen says the machine is full, the cards do not fit in the other columns: bring some out first (chapter 5). If it says a pocket needs a check, do that from **Needs attention** and start again.

### Step 14.2 · Start "Add a column" to park the retriever

- **Screen:** Export and setup
- **Picture:** none needed
- **Warning:** Do not skip this step. After emptying a column the retriever stops where it put down the last card, and part of it can still reach into the column you are about to take off.
- **Do:** On the Export and setup screen, tap **Add a column**, although you are taking one off.
- **Check:** The retriever drives into the lift tower and stops, and the screen says the machine is waiting for you.
- **If not:** As in step 12.1.

### Step 14.3 · Slide the end cap off to the right in one piece

- **Tools:** 2 mm hex key
- **Screen:** Export and setup
- **Picture:** none needed
- **Warning:** As in step 12.2: straight right for at least 50 mm before you lift or turn it.
- **Do:** Press the hex key into the small round hole at the front of the end cap's base and slide the whole cap right.
- **Check:** The cap is off with its lid still on, and the screen shows the wall open.
- **If not:** As in step 12.2.

### Step 14.4 · Lift the lid and the back cover off the last column

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Do:** At the right-hand column, lift the lid straight up and tip the back cover off by its top.
- **Check:** You see the column's pockets from above and its rail from behind. Its neighbour still has both covers.
- **If not:** If the back cover does not come, lift it a little first: its top edge sits under the lid's lip.

### Step 14.5 · Lift the lid's sensor out of its pocket

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Do:** On top of the last column's front wall, near its right-hand end, lift the sensor out by its two wires.
- **Check:** The sensor hangs free from the front of the right-hand strut.
- **If not:** If it is stuck, push it up from its bare end with a fingernail. Do not use a tool: it has glass inside.

### Step 14.6 · Turn out the four screws of the last two struts

- **Tools:** 1.5 mm hex key
- **Screen:** Export and setup
- **Picture:** none needed
- **Do:** On top of the machine, turn out the two screws of each strut beside the last column, left and right.
- **Check:** Four screws are in your hand. Keep two for step 15.2.
- **If not:** As in step 12.4.

### Step 14.7 · Lift the right-hand strut out

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Warning:** Two thin wires tie it to the post behind it. Hold it beside the post until step 14.8 is done.
- **Do:** At the machine's right-hand end, lift the strut straight up out of its slot.
- **Check:** The strut is in your hand, and the post still stands.
- **If not:** If it does not come up, a screw is still in.

### Step 14.8 · Pull the rail piece out to the right with its post

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** required (right end raised a little, the piece drawn right, out from under the standing post) — `img/U-14.8.png`, not rendered yet
- **Do:** Behind the last column, raise the post and the rail's right end a little and pull the rail right until it lets go.
- **Check:** The rail piece, its post and the strut are out together. The rail before it did not move, and its post still stands.
- **If not:** A small snap holds the left end: press the left end down with a thumb while you pull. `OPEN`: how hard the printed snap holds → B-006

### Step 14.9 · Lay the next strut on the lid beside it

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Warning:** As in step 12.5: its two wires stay on.
- **Do:** Lift the strut left of the last column about 12 mm, move it left about 24 mm, and set it on the lid.
- **Check:** The strut lies on the lid by itself, and nothing hooks into the last column's upper bin any more.
- **If not:** As in step 12.5.

### Step 14.10 · Slide the prop in under the upper bin

- **Parts:** 1 × assembly prop (`bin_prop`, P-011)
- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Way round:** Wide foot down, running left to right.
- **Do:** From behind the machine, slide the prop onto the pocket walls of the bottom bin's rear row, in the middle.
- **Check:** The prop stands under the back of the upper bin with almost no room above it.
- **If not:** If it will not go in, press the upper bin's back edge up a little with the other hand.

### Step 14.11 · Pull the three clips out of the front

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Warning:** Without its clips the upper bin only stands. Keep a hand near it until step 14.12 is done.
- **Do:** At the joint between the two bins, pull each of the three clips out toward you.
- **Check:** Three clips are out, and the upper bin rests on the prop.
- **If not:** `OPEN`: how a clip that a fingernail does not move is pulled out without marking the front → B-005 (its step 22 uses pliers)

### Step 14.12 · Lift off the upper bin, the prop and the bottom bin

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Do:** From the last base, lift the upper bin, the prop and the bottom bin straight up, one after the other.
- **Check:** The last base stands empty, open to the top.
- **If not:** If the upper bin catches at its left edge, the strut of step 14.9 is still in its slot.

**Chapter check.** Only an empty base is left of the column. The column beside it still has its lid and back cover, with
one strut lying on the lid.

## 15. Taking a column off: the base and the end cap
<!-- source: as chapter 14; software/service/wall.py (column_taken, column_gone); lanes/docs/findings/T-0172.md (the two answers, run in the twin) -->

### Step 15.1 · Put the strut back at the wall's new end

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Way round:** Tabs down at the front, the two screw holes at the back.
- **Do:** From the lid, lift the strut, move it right about 24 mm, and lower it onto its post and the bin's front.
- **Check:** The strut lies flat, level with the lid beside it. Its left-hand tab is in its slot, and the other hangs free until the end cap is on.
- **If not:** As in step 12.11.

### Step 15.2 · Tighten its two screws

- **Parts:** 2 × socket head screw M2 × 5 (F-007) from step 14.6
- **Tools:** 1.5 mm hex key
- **Screen:** Export and setup
- **Picture:** none needed
- **Warning:** As in step 12.12: do not leave them out.
- **Do:** At the back of the strut, turn both screws in until their heads touch it.
- **Check:** The strut does not lift or rattle when you push it from below.
- **If not:** As in step 12.12.

### Step 15.3 · Slide the empty base off to the right

- **Tools:** 2 mm hex key
- **Screen:** Export and setup
- **Picture:** none needed
- **Do:** Press the hex key into the small round hole at the front of the empty base and slide the base right.
- **Check:** The base is off with its track rail piece in it, and two tapered pins stand out of the base before it.
- **If not:** As in step 12.2.

### Step 15.4 · Push the end cap onto the wall's new end

- **Tools:** none
- **Screen:** Export and setup
- **Picture:** none needed
- **Warning:** As in step 13.8: the machine starts to move by itself once the end cap is on.
- **Do:** From the right, slide the end cap along the table onto the last base's two pins until the latch clicks.
- **Check:** The screen shows the wall closed, and the machine finds home and counts one column fewer.
- **If not:** As in step 13.8.

### Step 15.5 · Answer that the column is gone

- **Screen:** Needs attention
- **Picture:** none needed
- **Do:** On the prompt about the missing column, answer that you took the right-hand column and that it will not come back.
- **Check:** The prompt closes, and the screen counts one column fewer, with no card listed as missing from it.
- **If not:** From four columns the machine asks two things: which column you took, because it cannot tell, and whether it is gone for good. From three it asks only the second. `OPEN`: the prompt's wording and buttons → `app`

**Chapter check.** The wall is closed, the screen counts one column fewer, and nothing waits under **Needs attention**.

If you mean to put the column back later with its cards still in it, answer nothing: the prompt waits, and closes when
the count finds the column again. Put it back at the right-hand end, as in chapters 12 and 13, and the machine checks its
cards by touch before it trusts them.

## Words used in this manual
<!-- source: STYLE.md "Words"; docs/ARCHITECTURE.md section 1 -->

> OPEN: the word list, gathered once the chapters are written → `docs`
