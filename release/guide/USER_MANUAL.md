# User manual

Status: Draft (T-0021, T-0207, 2026-12-11). Chapters 3, 5 and 8 (a stuck card) and the card-data part of chapter 10 are written from the design and the app's screen sketches; no app is built and nothing has been followed on hardware, so button names may change. The other chapters are open. Chapters 2 to 9 follow the app's screens. Steps follow `STYLE.md` and pass `python3 lanes/docs/check_guides.py`.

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

## 2. Home: what the machine is doing
<!-- source: lanes/app/RECORD.md, screen "Home"; lanes/app/findings/T-0076.md (two stops) -->

> OPEN: the Home screen's parts (what the machine is doing, how full it is, the trays, the prompts), written once the app shell is built → `app`

### Stopping the machine
<!-- source: ADR-0025 decision 4 (the on-screen Stop is a software stop, not an emergency stop); docs/interfaces/ICD-04-service-api.md section 2 (POST /stop, cancel); ADR-0019 section 7 (the ways to stop, fastest first) -->

There are three ways to stop, and only one of them cuts power.

| Way | What it does | Use it when |
| --- | --- | --- |
| **Stop after this card** (any screen with a job) | The card being moved is finished, then the job ends | You want the machine to stop working |
| **Stop now** (hold 1 s; always on the machine's Home, in the ⋯ menu on the phone) | A software stop: every motor, the pump and the valve stop at once, so **a card being carried drops** and has to be found afterwards | Something is about to go wrong and the machine must not make one more move |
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
- **If not:** A new deck can take many hours, as the estimate said. If the machine asks for you, the prompt says what to do (chapter 8).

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

**Chapter check.** Every cover is on, Home shows the job running again or finished, and nothing waits under **Needs
attention** for this card.

### A card is loose inside
<!-- source: docs/interfaces/ICD-04-service-api.md section 2b (loose_card: looked; motors released; back cover); ADR-0018 "Reaching a dropped card" -->

> OPEN: the steps for a dropped card (the back cover off, the retriever slid along by hand, the trough behind the bases), written as this chapter's next steps → `docs` (proposed in finding T-0207)

### The machine stopped with a fault
<!-- source: docs/interfaces/ICD-04-service-api.md section 2c (nine causes, each with what to look at) -->

> OPEN: one short entry per fault the prompt can name, following the service's nine causes → `docs` (proposed in finding T-0207)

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
