# User manual

Status: Draft (T-0021, T-0207, 2026-12-11; T-0267, 2026-12-13; T-0172 and T-0370, 2026-12-23; T-0301, 2026-12-24; T-0363, 2026-12-27; T-0449 and T-0462, 2026-12-28). Written from the design and from the app as it is built; nothing has been followed on hardware. The app's screens are named, and its buttons quoted, as the app has them; `lanes/docs/test_check_guides.py` holds the names to it. Steps follow `STYLE.md` and pass `python3 lanes/docs/check_guides.py`.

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
dropped card (chapter 8), and the machine stays plugged in while you do. One rare fault, a loose plug at the control board, takes more:
chapters 19 to 21 open one column for it, with both plugs out.

### What may stand on top
<!-- source: ADR-0018 Amendment 2 (the lid stays 5 mm; the figure is 0.45 kg anywhere on top, left there for months; over it the lid sags onto the beam's path, the lift stalls or a touch reads wrong; the wording "Do not stand anything heavier than about 450 g on top") -->

Do not stand anything heavier than about 450 g on top: a deck box or a phone, not a full box of cards or a screen.
The lids are covers held by magnets, not a shelf. Nothing breaks at once under more, but a lid sags into the
retriever's path, and the machine stalls or misreads a pocket.

### What nobody has tried yet
<!-- source: human/bench/B-007-first-build.md; lanes/qa/findings/T-0550.md; STYLE.md rule 10 -->

Nobody has built this machine yet. Where this manual rests on a guess, a note in square brackets says so, and says what will settle it. "Reading 3.2 of B-007"
is one measurement on a page for the person who builds the first machine. That page is `human/bench/B-007-first-build.md` in the project's repository,
`https://github.com/TylerGauntlett/magic-slot`, free and without an account. If yours is not the first machine, you do not need the page.

## 2. Home: what the machine is doing
<!-- source: software/app/web/app.js, home(), STATE, trayWords(), TITLE; software/app/web/index.html (the five tabs); lanes/app/findings/T-0384.md (tidy) -->

The app has five tabs along the bottom: **Home**, **Add**, **Search**, **Retrieve** and **More**. Everything else is under **More**.
One word at the top right says how the machine is:

| Word | What it means |
| --- | --- |
| **Starting** | It is finding home and counting its columns. Keep the covers on |
| **Idle** | It waits for you |
| **Running** | A job is under way |
| **Needs you** | A question waits under **Needs attention** (chapter 8). A bar at the top of every screen says so too: tap it |
| **Tray out** | A tray is pulled out. Nothing moves until it is pushed in |
| **Stopped** | It stopped, or you stopped it. Nothing moves until you answer (chapter 8) |
| **No answer** | The app cannot reach the machine's software. It keeps trying |

Home itself shows the job that runs and how far it is, and below it:

- **In the machine**: the cards stored and how many fit, those out in decks, those missing, those waiting for review, and the pockets
  that are not trusted. Tap a line to open its screen.
- **Trays**: each of the three trays, with what lies on it or **out**.

**The machine may start by itself.** About a minute after a job was stopped, or after a restart, it puts back the cards it had laid
aside. The job is called **Putting waiting cards back**, and **Stop after this card** ends it.

**The machine's own screen goes dark**, and its light goes off, when nobody has touched it for 5 minutes. Touch it once to wake it: that touch presses nothing. It
also wakes by itself when the machine needs you, when a tray is pulled out and when a job ends. After 2 minutes without a touch, or
when it goes dark if that is sooner, it goes back to Home and forgets a search, except from a screen that
asks you something, or that says what to do with a tray that is out.

### Step 2.1 · Open the setting of the machine's screen

- **Screen:** More
- **Picture:** none needed
- **Do:** On your phone or on the machine, under **More**, tap **The machine's screen**.
- **Check:** The screen shows times from 30 s to 1 hour, and the one in use carries a ✓.
- **If not:** If the line is not there, scroll down on **More**.

### Step 2.2 · Choose how long the screen stays bright

- **Screen:** The machine's screen
- **Picture:** none needed
- **Do:** Tap the time you want.
- **Check:** The ✓ moves to that time. The machine's screen follows at once.
- **If not:** If the ✓ does not move, look at the word at the top right: at **No answer** the app cannot reach the machine.

**Chapter check.** Under **More**, the line **The machine's screen** says the time you chose.

### Stopping the machine
<!-- source: ADR-0025 decision 4 (the on-screen Stop is a software stop, not an emergency stop); docs/interfaces/ICD-04-service-api.md section 2 (POST /stop, cancel); ADR-0019 section 7 (the ways to stop, fastest first) -->

There are three ways to stop, and only one of them cuts power.

| Way | What it does | Use it when |
| --- | --- | --- |
| **Stop after this card** (any screen with a job) | The card being moved is finished, then the job ends | You want the machine to stop working |
| **Stop now** (press and hold for 1 second, so a brush of the screen does nothing; under **More**, and always on Home on the machine's own screen) | A software stop: every motor, the pump and the valve stop at once, so **a card being carried drops** and has to be found afterwards | Something is about to go wrong and the machine must not make one more move |
| **Pull the 24 V plug** at the left end of the lift tower | Cuts the power to every motor, the pump, the valve and the lights; the Pi keeps running and keeps the catalog | You need everything to stop for certain |

**Stop now is not an emergency stop.** It is a command the software sends; it works only while the Pi, the app and
the control board are working. The machine has no emergency stop button.

## 3. Add cards
<!-- source: screen "Add cards" (software/app/web/app.js, add() and jobCard()); docs/ARCHITECTURE.md "Filing (intake)" (a face-down stack on the feed tray); ADR-0016 Amendment 4 (trays pulled by the lip, held by a magnet) -->

To add cards, put them on the feed tray and start the job. The machine photographs each card, names it, and files it
in a pocket; you can leave it to work. A deck coming back goes in the same way: each card is matched to the copy that
went out.

### Step 3.1 · Pull out the feed tray

- **Screen:** Add cards
- **Picture:** required (which of the three trays is the feed tray; the lip along the top of its face) — `img/U-3.1.png`, not rendered yet
- **Do:** At the left of the three trays, pull the feed tray out by the lip along the top of its face.
- **Check:** The tray slides out toward you, and the Add cards screen shows **Feed: out**.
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
- **Check:** The tray's face is flush with the bin front, and the screen shows **Feed: shut**.
- **If not:** If the screen still shows it out, pull it out a little and push it in again.

### Step 3.4 · Start adding

- **Screen:** Add cards
- **Picture:** none needed
- **Do:** On the Add cards screen, tap **Start adding**.
- **Check:** The screen shows **Adding cards** and about how many are left on the feed tray, and the machine starts to move. It stops by itself when the tray is empty, or when it can pick up no more: a card may then still lie there (step 3.5).
- **If not:** A greyed button says why on itself: a tray to shut, or a job that runs. If a message appears at the bottom instead, a cover is off or a question waits under **Needs attention**. Put that right first.

### Step 3.5 · Wait for the job to finish

- **Screen:** Add cards
- **Picture:** none needed
- **Do:** Leave the machine alone until the Add cards screen shows **Last time** with the word "finished".
- **Check:** Under **Last time** the screen counts **Cards filed**, **Identified exactly**, **Filed, printing to pick (Review)** and **In the reject tray**. Look at the feed tray too: the machine cannot tell a card it failed to pick up from an empty tray. If a card still lies on it, straighten it and start again.
- **If not:** If the machine asks for you, the prompt says what to do (chapter 8).

### Step 3.6 · Empty the reject tray

- **Screen:** Add cards
- **Picture:** none needed
- **Do:** Pull out the reject tray, the right-hand one of the three, empty it, and push it fully in again.
- **Check:** The reject tray is empty and shut. The machine looks at it for a few seconds and asks nothing. Straighten those cards and add them with your next stack.
- **If not:** If the machine says cards are still in the reject tray, take all of them, or put back any you took, and answer **I took them all** or **I put them back**. If the same card is rejected twice, `OPEN`: what to do with a card the machine cannot name → `app`, `vision`

**Chapter check.** **Cards filed** and **In the reject tray** add up to the number of cards you put on the feed tray, and the
feed tray is empty.

### Cards that come back on the reject tray
<!-- source: docs/architecture "Filing (intake)"; docs/interfaces/ICD-06-vision.md section 5 (a card newer than the card data is never filed as the wrong printing) -->

A card goes to the reject tray when the machine cannot name it with confidence. A card printed after your card data
was made is never filed as the wrong printing: it is filed by name with its printing left to pick, or rejected.
Updating the card data (chapter 10) lets the machine name it.

## 4. Search, and correcting a card
<!-- source: software/app/web/app.js, search(), copies(), correct(); requirement R4; docs/interfaces/ICD-04-service-api.md section 2.1 (GET /cards, GET /printings, POST /cards/{card_id}/identity); lanes/app/findings/T-0383.md, T-0441.md, T-0446.md -->

Search tells you what you own and where it is. Type a part of a name under **Search**: searching moves nothing. Each printing you own has a
row with its set and number, and what has become of its copies:

| On the row | What it means |
| --- | --- |
| **2 in** | Two copies are in the machine |
| **1 out** | One copy is out: you took it from the retrieved tray, for a deck or for none (chapter 6) |
| **1 missing** | The machine lost sight of one copy (chapter 8, "A missing card") |
| **1 not retrievable until checked** | It is in a pocket the machine does not trust (chapter 8) |
| **one of 4 printings (not reviewed)**, in place of the set | The name is certain, the printing is not: pick it under **Review** (chapter 7) |

**Add to pull list** puts a copy on the list of chapter 5. A long list shows its first 50 printings: type more letters, or tap **Show more**.

When a card is another printing, or another card, than the catalog says, correct it as below. Nothing moves, and what the machine first
thought is kept in its history. **A corrected card stays corrected** when its pocket is checked, or when it goes out and comes back: the
machine remembers how it misread that card. Only a mistake it never made on that card before can undo it. The card is then listed as
missing and a new card stands in its place, so correct the new one.

### Step 4.1 · Type a part of the card's name

- **Screen:** Search
- **Picture:** none needed
- **Do:** On the Search screen, type a part of the name into the box.
- **Check:** The card's name is shown, with a row for each printing you own.
- **If not:** If the screen says **No card of that name is in the catalog.**, type less of the name, or the name the machine gave the card by mistake.

### Step 4.2 · Tap the printing the catalog has wrong

- **Screen:** Search
- **Picture:** none needed
- **Do:** Under the card's name, tap the row's set and number, not its button.
- **Check:** The Copies screen lists each copy of that printing, with where it is.
- **If not:** If you reached the pull list's message instead, you tapped **Add to pull list**: take the card off the list on the Retrieve screen, with **✕**.

### Step 4.3 · Tap "Correct it" beside the copy that is wrong

- **Screen:** Copies
- **Picture:** none needed
- **Do:** Beside the copy that is wrong, tap **Correct it**.
- **Check:** The screen says what the catalog has now and asks which card it really is, with that name already in the box.
- **If not:** If there are several copies and you do not know which one is wrong, look where each one is: the pocket, a tray, or out in a deck.

### Step 4.4 · Find the right printing and tap it

- **Screen:** Correct a card
- **Picture:** none needed
- **Do:** In the box, type the card's name and its set code or collector number, and tap the right row in the list.
- **Check:** A green card at the top names the printing you tapped.
- **If not:** The set code and the number stand at the card's bottom left. If the screen says **No printing has this name, set and number.**, type the name alone. A card newer than the card data is not in the list: see chapter 10.

### Step 4.5 · Confirm the printing

- **Screen:** Correct a card
- **Picture:** none needed
- **Do:** Under the printing's name, tap **Yes, it is this printing**.
- **Check:** The app answers with the card's name and "it is. The catalog has your answer.", and goes back to the screen you came from.
- **If not:** If it says something else, the answer was not kept: do this step again.

**Chapter check.** Search finds the card under its right name and printing, and its copy reads **corrected by you**.

## 5. Retrieve a card or a deck
<!-- source: screen "Retrieve" (software/app/web/app.js, retrieve()); requirement R3; ADR-0016 Amendment 4 (the tray is pulled by its lip); docs/interfaces/ICD-04-service-api.md sections 2b (retrieved_tray_not_empty) and 2e (decklists); lanes/app/findings/T-0342.md -->

To get cards out, make a pull list, ask the machine what it will take, and start. The machine brings the cards to
the retrieved tray, the middle one, and tells you when they are ready.

**A pasted decklist brings any printing.** A line names a card, not a printing: the machine brings the copies of that card it can
reach soonest. You own a Lightning Bolt from Magic 2010 and one from Alpha, and paste `1 Lightning Bolt (M10) 146`: either one may come out, because the
set and number on a line are read and dropped. The number on a deck site is the printing you picked there, not the one in your
machine. If you want one certain printing, find it in Search and add that copy to the pull list.

Paste the list as the site shows it, one card a line: `4 Lightning Bolt`, `4x Lightning Bolt` or the name alone for one copy.
Sideboard, commander and companion come out with the deck; cards under `Maybeboard`, `Considering` or `Tokens` stay in. If the
machine cannot read a line or does not know the name, nothing moves, and the app shows you which lines to mend.

**Give the deck a name** in the box **Deck name (optional)** and the cards you take are listed under it on the Decks screen. Without one they
are listed under **No deck**.

### Step 5.1 · Make a pull list on the Retrieve screen

- **Screen:** Retrieve
- **Picture:** none needed
- **Do:** On the phone, paste a decklist into **Paste a decklist**, or add cards from Search with **Add to pull list**.
- **Check:** Each card you want is on the Retrieve screen's list.
- **If not:** The machine's own screen has no box for a decklist: open the app on your phone, at `http://card-catalog.local`, and paste it there.

### Step 5.2 · Read the estimate

- **Screen:** Retrieve
- **Picture:** none needed
- **Do:** On the Retrieve screen, below your list, read the **Estimate**.
- **Check:** It gives the cards to bring out, the card moves and the time. Below stand the cards it cannot bring, each with the reason: out in a deck, missing, in a column that is off, not owned. Nothing moves yet.
- **If not:** If a card is "in a pocket not trusted", this retrieval leaves it where it is. Have the pocket checked first (chapter 8, "A pocket the machine no longer trusts").

### Step 5.3 · Start the retrieval

- **Screen:** Retrieve
- **Picture:** none needed
- **Do:** On the Retrieve screen, tap **Start: bring out** and the number of cards.
- **Check:** Home shows the job and its progress, and the machine starts to move.
- **If not:** A greyed button says why on itself: a tray to shut, a job that runs, or **None of these can be brought out**. If a message appears at the bottom instead, a cover is off or a question waits under **Needs attention**.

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
- **Check:** The machine looks at the tray and asks nothing. The cards are marked as out, in the deck you named or under **No deck**, and Home no longer shows them waiting.
- **If not:** If the machine finds cards left in the tray, it asks about them. If you left some, take the rest and push the tray in: it looks again by itself. If you did take them all, answer **I took them all**. Or put back every card you took and answer **I put them back**: nothing is marked as out.

**Chapter check.** Every card you asked for is in your hand, and Decks lists them as out.

**Never lay a card on the retrieved tray to give it back.** While the tray is out of the machine nobody counts what you put there: the card is
not noticed until the tray is emptied. Cards go back in through the feed tray, as in chapter 3.

Now and then two cards cling together and a card you did not ask for comes along. When you take it, it is listed under **No deck**.
Add it again as in chapter 3.

### How long it takes
<!-- source: lanes/app/findings/T-0019.md (a new deck is a long job; returning a deck together makes the next pull fast); lanes/qa/thresholds.md -->

> OPEN: how long a card and a deck take on a real machine; the estimate screen gives the machine's own figure → B-002

## 6. Decks: what is out, and returning it
<!-- source: software/app/web/app.js, decks() and deck(); requirements, Want: checked out to a deck and checked back in; lanes/app/findings/T-0383.md, T-0425.md; ICD-04 section 2 (POST /cards/{card_id}/write_off); lanes/app/findings/T-0498.md -->

Open **More** › **Decks and missing cards**. The Decks screen lists each deck with cards out: its name, how many cards, and since when.
Cards you took without naming a deck stand under **No deck**. Tap **Its cards** to see them one by one.

**To return a deck**, put its cards on the feed tray and add them, as in chapter 3. Each card is matched to the copy that went out, so the
order does not matter, and you may bring back only some of them. A deck leaves the list when its last card is back.

Below the decks the same screen lists the missing cards: see "A missing card" in chapter 8.

**A card you will not get back** (lost, sold, given away) can be written off. It then leaves the catalog for good: it is no longer counted
or listed as out or missing. Nothing moves, and no other card changes. There is no way to undo it. If the card turns up after all, feed
it in: it is added as a new card. Only a card that is out or missing can be written off.

### Step 6.1 · Find the card on its list

- **Screen:** Decks
- **Picture:** none needed
- **Do:** Under the deck the card went out with, tap **Its cards**.
- **Check:** Each card of the deck has a **Write off** button beside it.
- **If not:** A missing card stands on the Decks screen itself, under **Missing**, with its own **Write off** button: go on with step 6.2 there.

### Step 6.2 · Write the card off

- **Screen:** Decks
- **Picture:** none needed
- **Do:** Beside the card, tap **Write off**.
- **Check:** The app names the card and asks whether to write it off. Nothing has changed yet.
- **If not:** If it names another card, tap **Keep it**.

### Step 6.3 · Confirm that the card is gone

- **Screen:** Decks
- **Picture:** none needed
- **Do:** Below the question, tap **Yes, write it off**.
- **Check:** The app says that the card is written off, and the card leaves the list.
- **If not:** If the app says **This card is in the machine**, the card has come back meanwhile. It is not written off.

**Chapter check.** **Out in decks** and **Missing** on Home count only the cards you still expect back.

## 7. Review: choosing the right version of a card
<!-- source: software/app/web/app.js, review() and correct(); software/service/catalog_read.py, why() and WORDS; lanes/app/findings/T-0441.md (nothing is ticked by itself: C-1985), T-0383.md (the reasons) -->

Many cards were printed several times with the same picture. The machine can then be certain of a card's name and not
of its printing. It files such a card and lists it under **Review**. **You may leave it there:** the card can be brought out by its name.

Each card in the list says why the machine asks:

| What it says | What to do |
| --- | --- |
| **The name is certain. The printing is one of 4.**, and often why it could not tell them apart | Compare the picture with the printings, then tap the right one |
| **The machine could not read this card.**, and why | The card is on the reject tray. Pull the tray out, read the card's name, leave the card on the tray and push it in again. Tap **Say which card it is** |
| **The printing is known. Take the card off the reject tray and feed it in again.** | Do that: there is nothing to pick |
| **The machine could not read this card when it checked its pocket, so it goes by the place the card lay in.** | The card is on the reject tray under the name the machine expected there. Compare the picture with that name. If it is another card, tap **Another card** and do step 7.5. Then feed it in again |

**Nothing is ticked for you.** The printing marked "best guess" is only that. Beside the printings
stands the picture the machine took of the card. Tap it to see it large: the set code and number stand at the card's bottom left. If you
cannot read them there, bring the card out (chapter 5) or leave it in the list.

Where the app says **The machine has no picture of this card**, none was kept, for example because the Pi's storage was nearly full.

### Step 7.1 · Open the Review list

- **Screen:** More
- **Picture:** none needed
- **Do:** Under **More**, tap **Review**.
- **Check:** The Review screen says how many cards wait and shows the oldest 20 of them.
- **If not:** If it says **Nothing to review**, the machine is sure of every card.

### Step 7.2 · Tap the printing of each card you know

- **Screen:** Review
- **Picture:** none needed
- **Do:** Under each card you know, tap its set and number.
- **Check:** The printing you tapped carries a ✓. Tap it again to take the ✓ away.
- **If not:** If the right printing is not offered, leave the card and do steps 7.4 and 7.5 for it.

### Step 7.3 · Confirm the cards you ticked

- **Screen:** Review
- **Picture:** none needed
- **Do:** At the bottom of the Review screen, tap **Confirm** with the number of cards.
- **Check:** The app says how many cards are confirmed, they leave the list, and the next ones move up.
- **If not:** If the button reads **Nothing ticked yet**, tap a printing first. **Tick the best guess of the others** ticks every other card shown, whatever its picture says: use it only if a wrong printing does not matter to you.

### Step 7.4 · Tap "Another card" for a card whose printing is not offered

- **Screen:** Review
- **Picture:** none needed
- **Do:** Under that card, tap **Another card**, or **Say which card it is** where no printing is offered.
- **Check:** The screen asks which card it really is, with a box to type in.
- **If not:** If no box appears, go back with **‹ Back** and tap the button again.

### Step 7.5 · Find the printing and confirm it

- **Screen:** Correct a card
- **Picture:** none needed
- **Do:** As in steps 4.4 and 4.5, find the right printing, tap it and confirm it.
- **Check:** The app goes back to Review, and the card's printing is the one you gave.
- **If not:** If no row fits, go back with **‹ Back** and leave the card in the list.

**Chapter check.** **Waiting for review** on Home counts only the cards you left.

## 8. When the machine asks for you
<!-- source: screen "Needs attention"; software/service/STATE_MACHINE.md; docs/interfaces/ICD-04-service-api.md sections 2b and 2c -->

When the machine needs a hand it stops, and a bar at the top of the app says so. Tap the bar, or open **More** › **Needs attention**: each
question stands there as a prompt that names what happened and where. Answer it from the phone or the machine's screen.

An answer that needs the covers on is refused while one is off. The app then says **A cover, a column joint or the end cap is still open.** Check
that every lid and back cover is down, the end cap is on, and every column is pushed up against the one before, and answer again. If all
are and the app still says so, do as "Every cover is on, and the app still says one is open" says, below.

### A card is stuck in a pocket
<!-- source: ADR-0018 (top level through the lid, bottom level through the back cover; magnets; nothing moves with a cover off; not unplugged); docs/interfaces/ICD-04-service-api.md section 2b (jam: pushed_in, taken_out; one touch to check; a tray still out is refused); software/app/web/app.js, attn() and where() (the prompt names the cover the service chose, T-0497); ADR-0025 decision 4 -->

A card has lodged in a pocket's mouth. The machine has parked its retriever in the lift tower and holds it there.
A card on the **top level** is reached from above, with that column's lid off. A card on the **bottom level** is
reached from behind, with that column's back cover off. The machine stays plugged in.

### Step 8.1 · Read where the card is stuck

- **Screen:** Needs attention
- **Picture:** none needed
- **Do:** On the prompt **A card is stuck**, read the line that names the level, the column and the pocket, and the cover named below it.
- **Check:** The line names the top or the bottom level, a column counted from 1 at the lift tower, one of its three pockets, and the front or the back row. The text below names that column's lid for the top level, its back cover for the bottom level.
- **If not:** If the prompt names no cover, go by the level: the lid for **Top level**, the back cover for **Bottom level**.

### Step 8.2 · Lift that column's lid straight up, for a top-level card

- **Screen:** Needs attention
- **Picture:** required (which lid is over which column, counted from the lift tower) — `img/U-8.2.png`, not rendered yet
- **Warning:** **Stop now** on the screen is not an emergency stop: it drops a card being carried. The machine starts no move while a cover is off, and a move already running finishes first. To cut all power to the motors at once, pull the 24 V plug at the left end of the lift tower.
- **Do:** Over the column the prompt names, lift that lid straight up off its magnets and set it aside.
- **Check:** The pockets of that column's top bin are in view.
- **If not:** If the prompt says **Bottom level**, skip this step and do steps 8.3 and 8.4 instead.

### Step 8.3 · Turn the machine so you can reach behind it, for a bottom-level card

- **Screen:** Needs attention
- **Picture:** none needed
- **Do:** Turn the machine or pull it forward on its table until you can reach its back.
- **Check:** You can see the back covers, one behind each column.
- **If not:** If a cable stops it moving, move it less and reach round the end instead.

### Step 8.4 · Lift off that column's back cover

- **Screen:** Needs attention
- **Picture:** required (which back cover is behind which column) — `img/U-8.4.png`, not rendered yet
- **Warning:** As in step 8.2: Stop now is not an emergency stop; the 24 V plug is.
- **Do:** Behind the column the prompt names, lift that back cover off its magnets and set it aside.
- **Check:** You see into the bottom bin over its pocket walls.
- **If not:** If it does not come away, lift it a little first: its top edge sits under the lid's lip.

### Step 8.5 · Push the stuck card flat onto its pile, or take it out

- **Screen:** Needs attention
- **Picture:** none needed
- **Do:** In the pocket the prompt names, push the stuck card down flat onto the pile, or take it out of the machine.
- **Check:** The pocket's mouth is clear, and the card lies flat on its pile or is in your hand.
- **If not:** If it will not lie flat, take it out: the machine files it again when you next add cards.

### Step 8.6 · Put the cover back

- **Screen:** Needs attention
- **Picture:** none needed
- **Do:** Set the cover you took off back in its place until its magnets pull it home.
- **Check:** The cover lies flat all round. If you pulled a tray out to reach the card, it is pushed in again too.
- **If not:** Lift the cover off and set it down again. While a cover is off, or the tray the card is stuck at is out, the machine refuses your answer.

### Step 8.7 · Answer what you did with the card

- **Screen:** Needs attention
- **Picture:** none needed
- **Do:** On the prompt, tap **Pushed it onto the pile** or **Took it out**, whichever you did.
- **Check:** The prompt closes. The machine finds home, touches the pocket once to check, and the job carries on.
- **If not:** If the app says that a cover is still open, or to shut a tray, do that and answer again. If the touch disagrees, your answer is kept, the pocket is marked not trusted and the job carries on around it; check it later from **Needs attention**. A card you took out goes on the feed tray with your next stack.

### A card is loose inside
<!-- source: docs/interfaces/ICD-04-service-api.md section 2b (loose_card: one answer, looked; motors released; where names only the column the head was over, "near"; cover is that column's back cover, T-0497; no touch checks the answer; HOME after it; a found card comes back through the feed tray; tray: on top of its cards, or in its bay, T-0397) and section 2c (after Stop now or a controller shutdown the loose card comes once the fault is answered); ADR-0018 "Reaching a dropped card" (on the pocket walls, in the trough, or at the foot of the tower well; back cover off; the retriever slides by hand); software/app/wireframes.html "Prompt: a card dropped inside" -->

The machine lost its grip on a card where no pocket could catch it. The card is now listed as missing. The machine
has released the retriever's motors, so it slides along by hand. The prompt **A card was dropped** names the column the card fell near, and its back cover as the one to take off.
It lies on top of the pocket walls, in the trough along the bottom behind the bases, or at the foot of the lift
tower. After **Stop now**, or when the machine stopped itself, this prompt comes once you have answered that one.

**If the prompt names a tray, the retrieved or the reject one, look there first.** The card was on its way to that tray:

1. Pull the tray out and look on top of its cards. The dropped card is most likely the top one, lying askew.
2. If it is not there, look into the bay the tray slides in, under and behind the tray's place. A card there may keep the tray from shutting.
3. Take the card out and push the tray in. If you found it, go to step 8.12. If not, go on with step 8.8.

### Step 8.8 · Lift off the back cover behind the column the prompt names

- **Screen:** Needs attention
- **Picture:** none needed
- **Warning:** As in step 8.2: Stop now is not an emergency stop; the 24 V plug is. The machine starts no move while a cover is off.
- **Do:** Behind the column the prompt names, lift that back cover off its magnets and set it aside.
- **Check:** You see over the bottom bin's pocket walls, and over the base's rear wall into the trough below.
- **If not:** To reach the back, turn the machine as in step 8.3. If the prompt names a tray, look there first, as above.

### Step 8.9 · Look for the card along the pocket walls and the trough

- **Screen:** Needs attention
- **Picture:** none needed
- **Do:** Through the opening, look along the pocket walls and the trough, sliding the retriever aside by hand where it hides the floor.
- **Check:** You have found the card, or you have looked along all of the trough you can see.
- **If not:** It may lie at the foot of the lift tower: look there from behind column 1, with that column's back cover off too.

### Step 8.10 · Take out the card you found

- **Screen:** Needs attention
- **Picture:** none needed
- **Do:** Over the base's rear wall, lift the card out of the machine.
- **Check:** The card is in your hand and nothing else lies in the trough.
- **If not:** If you did not find it, go on to step 8.11: the card stays listed as missing under **Decks**, and comes back to its record if it turns up later through the feed tray.

### Step 8.11 · Put the back cover back

- **Screen:** Needs attention
- **Picture:** none needed
- **Do:** Set each cover you took off back in its place until its magnets pull it home.
- **Check:** Each cover lies flat all round.
- **If not:** Lift it off and set it down again. While a cover is off the machine refuses your answer.

### Step 8.12 · Answer that you have looked

- **Screen:** Needs attention
- **Picture:** none needed
- **Do:** On the prompt, tap **I've looked**.
- **Check:** The prompt closes, the retriever finds home in the lift tower, and the job carries on.
- **If not:** A card you found goes on the feed tray with your next stack: it goes back to its own record. If the prompt says to keep what you find, wait until the pocket it speaks of is checked ("A pocket the machine no longer trusts", below). If the machine stops again, its prompt says why (below).

**Chapter check.** Every cover is on, Home shows the job running again or finished, and nothing waits under **Needs
attention** for the card that was stuck or dropped.

### The machine stopped itself
<!-- source: docs/interfaces/ICD-04-service-api.md section 2c (the nine fault causes and what each asks a person to look at; one answer, fault_cleared, which runs recovery from the machine's record) and section 2b (a card on the cup stays held with the pump on); software/service/STATE_MACHINE.md sections 4, 7 and 8 (what recovery does; a cancelled call: the app says that nothing is wrong and offers the button, T-0463); software/app/openapi.yaml FaultCause; software/app/wireframes.html "More states" (the prompts drawn for three causes) -->

When something goes wrong that the machine cannot sort out alone, it stops, says under **Needs attention** that it stopped itself,
and names what happened and what to look at. Nothing moves until you answer. A card that was on
the cup stays held there: leave it, it is set down once the machine carries on. Put back any cover you lift before
you answer: the machine refuses the answer while one is off. The button is **I've looked: try again**. When you press it, the machine picks up from its own
record of the card it was moving: it finishes that card's move, or stops again and says why.

| What the prompt says happened | What to do | What the machine does when you answer |
| --- | --- | --- |
| The cup's touch switch did not work: it touched down and never felt anything, or felt something before it moved | Lift the lift tower's lid. Check that the cup moves up and down freely on its spring and that its wire is plugged in. Put the lid back and answer | Finds home and finishes the card's move. If the switch still does not work, the same prompt comes back |
| The retriever did not reach home | Lift the lift tower's lid and look for anything in the retriever's way; take it out. If the retriever stands half out of the tower, do as "The retriever stands half out of the lift tower" says, below. Put the lid back and answer | Finds home again and finishes the card's move. If the same prompt comes back, a home switch or its wire may be broken: a broken wire reads as a pressed switch. `OPEN`: how to find which switch → `docs` (after the first build) |
| It tried to finish a move several times and was refused each time | Lift the lift tower's lid and look for anything out of place: a card, a loose part, a cable in the way. Put the lid back and answer | Tries to finish the card's move again. If the prompt comes back, press and hold **Stop now** (under **More**), and answer the prompt that brings. This restarts the controller. A card on the cup drops, and the machine looks for it: the prompt **A card was dropped** may follow. If the first prompt still comes back, turn the machine off and on (chapter 11) |
| The controller is not answering, and whether its last move finished is not known | Check that the 24 V plug is in at the left end of the lift tower, and answer. If the prompt comes back, pull that plug, wait ten seconds, put it back and answer again. A card on the cup drops when you pull it `[assumed: the pump and the valve stop; settled by reading 3.5 of B-007]`. If it still comes back, the USB cable between the Pi and the control board may be loose. Its end at the board is under column 2, which has to be opened with a hex key: chapters 19 to 21 | Finds home and finishes the card's move from its record. A held card stays held until then, unless you pulled the plug: then it looks for the card |
| A sensor could not be read: it names the vacuum sensor, the camera or a tray switch | Answer: the machine tries again. If the prompt comes back, a plug may be loose: do as "A sensor's plug at the Pi" says, below | Finds home and finishes the card's move from its record |
| You, or someone, pressed **Stop now** | Make sure nothing and nobody is in the machine and every cover is on, and answer | Restarts the controller and finds home. A card that was being carried has dropped: the prompt **A card was dropped** follows (above) |
| The controller stopped by itself: it lost contact with its board, or a motor driver failed | As for a controller that is not answering: the 24 V plug first, the USB cable last | Restarts the controller, which can take a minute and a half, waits for it, finds home and looks for the card it was carrying. A card that dropped brings the prompt **A card was dropped**. If the controller stops again during this, the same prompt comes back and nothing restarts until you answer again |
| It could not count the columns: the prompt says why (the end cap off, a joint not pushed home, more than four columns) | Check that the end cap is on and every column is pushed up against the one before. If you took a column off while the power was off, put it back. Answer | Counts the columns again and finishes what it was doing. If the count still fails, the same prompt comes back |

If the prompt says **A command was cut off.**, nothing is wrong with the machine: press the button and it goes on. Each of these has a name in the machine's record: chapter 11 lists them.

### After the cart got stuck
<!-- source: docs/interfaces/ICD-04-service-api.md section 2a (calibration_lost: its two causes, waits_for_person, and the sentences for a person); lanes/app/findings/T-0390.md; the bridge: ASSEMBLY.md chapter 3, "If the cart ever jams"; the button: software/app/web/app.js, Calibrate -->

The **cart** carries the retriever along the wall. If something stops it so hard that its motor slips, or it cannot find its
home switch, the machine no longer knows exactly where its pockets are. **It then measures them all again by itself.** Your
cards stay where they are, a job that was running waits and goes on afterwards, and you have nothing to do but wait. The app
gives up to 30 minutes for it. Expect about 10 minutes with two columns, 16 with three and 22 with four
`[assumed: the speeds of the simulated machine; settled by reading 3.2 of B-007]`.

The machine asks you only when that failed twice, or when you stopped it yourself. Do this:

1. Look along the track, at the bottom behind the bins, for what stopped the cart: a card, a cable, a loose part. Take the
   back covers off one at a time to see it, take it out, and put every cover back.
2. If you found nothing, or it happens again, the cart's bridge may have turned on its screw. Square it as the assembly guide says at the
   end of its chapter 3, under "If the cart ever jams".
3. Empty the three trays and push them in (step 10.2), then tap **Calibrate the wall** on Home. It is the full calibration of
   steps 10.3 and 10.4.

Home shows all this under **The machine lost its place**: what happened, and either that it is measuring again by itself or that it
waits for you.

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

> OPEN: whether a hand turns the rod and slides the post as easily as this says; nobody has done it on a built machine → `docs` (reading 3.1 of B-007)

### A sensor's plug at the Pi
<!-- source: lanes/elec/findings/T-0300.md, "Wording for the docs lane"; ICD-02 section 7 (what a person reaches); the tower's lid on while the post moves: ICD-01 section 5 (T-0467), as SETUP.md "If the Pi's card has to be written again" has it -->

The Pi lies in the base under column 1. With the machine closed, a hand reaches the plugs on its pins from the lift tower: those of the three tray
switches, the vacuum sensor and the machine's screen. Nobody has tried this reach on a built machine `[derived from assumed: ICD-02 section 7, how far a finger reaches; settled by reading 2.2 of B-007]`.

1. Pull both plugs of the machine out of the wall. A card on the cup drops.
2. Take off the first two back covers. **Leave the lift tower's lid on for now.**
3. From behind, slide the post by hand to the second column, out of the way. If its arm stands over a bin, lift it first: turn the rod
   beside the post until the arm touches what is above it, and turn it back about a quarter turn.
4. Lift off the lift tower's lid. Reach down in the tower to its floor and to the right, under the first bin: the plugs on the Pi's double row of
   pins are a finger's length in. Press each one down. Pull none out.
5. Put the lift tower's lid back **first**, and then the back covers. Leave the retriever where it is: the machine fetches it by itself.
6. Plug in the 24 V adapter, and after it the Pi. Keep your hands out: the machine moves by itself once it has started.

The camera's cable and the vacuum sensor's own white plug are not in reach from there: they lie further in, under column 1.

> OPEN: how column 1 is opened, for the camera's cable and the sensor's own plug → `docs` (proposed in finding T-0462)

### Every cover is on, and the app still says one is open
<!-- source: ICD-02 section 6 (the loop's order, "Topology": out leg through both sensors of each column, return leg straight through and by way of the board as W15; "Joint contact": outer pins out, middle pins back; "At the post's foot") and section 7 (what a person reaches); ASSEMBLY.md chapters 1, 2 and 6, whose checks measure the same pairs on the open bases; the plug and the sensors: chapters 13, 17 and 18 here; finding T-0617 -->

Every cover has a sensor, and one long loop of wire runs through all of them and through every joint between two columns. If a wire, a contact
or a sensor in it is broken, the machine believes that a cover is off and starts no move. You find the place by cutting the loop into short
pieces at the plugs behind the columns and measuring each piece. Your cards stay where they are.

> OPEN: nobody has done this on a built machine. What is measured, and between which points, follows from the wiring as drawn → `docs` (after the first build)

**First, with the power on and no tool.** Open **More** › **Columns**. The line **Closed** says whether the loop is whole. Watch it while
you do this, with your hands outside the machine, because it may start to move as soon as the line says **yes**:

1. Press down each lid, one after the other, at the front and at the back. Press the top and the foot of each back cover.
2. Push the end cap toward the lift tower, low down at its base.

If the line changes to **yes** at one of them, that cover or joint sat loose. Lift that cover off, look for what holds it up, and set it down again. If the
line stays at **no: it is open**, go on.

**What you need:** a multimeter that beeps when its two tips touch, two sewing needles, two loose cover magnets (S-041; the pack has four more than
a machine of three columns uses), polyimide tape (S-085), and the 2 mm hex key for the end cap. They are the tools and the spares from building the machine.

**Make ready.**

1. Pull both plugs of the machine out of the wall. A card on the cup drops: if you see it later, take it out and keep it until the machine runs again.
2. Turn the machine until you reach its back. **From behind, the lift tower is at your right and the end cap at your left.** Leave every lid and the end cap on.
3. Take off every back cover. Put a strip of tape with the column's number on each, because each fits its own column only. Look at its inside: three
   magnets sit in a row at the top. If the **middle one** is missing, you have found the fault: go to the table "What to do with what you found", below.
4. Look where the retriever stands. If it stands in front of a post, slide it to the middle of a column as point 3 of "A sensor's plug at the Pi" says, above. The
   lift tower's lid stays on meanwhile. Do not slide the retriever again until every plug is back in its pocket: it would catch the wires.
5. At the foot of each post, look at the small plug in its pocket. If its two halves stand apart, you have probably found the fault: push them together (step
   13.7) and go to "Close it again", below.
6. Take each plug out of its pocket and pull it apart, as step 14.4 says. Now a **socket** with two holes hangs from each post, and a **plug** with two pins
   comes from each base.
7. Set the multimeter to beep and hold its tips together: it beeps. Hold a needle to each tip to reach into a socket or a plug.

**Measure each column, each joint and the end cap.** Press the needles on firmly, and try a silent place twice before you believe it. Write each result down.

| Measure | How | It beeps | It stays silent |
| --- | --- | --- | --- |
| **A. Each column** | The column's lid is on. A needle in each of the two holes of its **socket**. Lay a loose magnet flat against the sensor of the back cover: it sits in a clip in the back of the top guide rail, in the middle of the column. Cover one half of the sensor, not its middle | The column's two sensors, their wires and its lid are good. Take the magnet away: the beep must stop. If it goes on, two wires touch, which is a fault too but not this one | Keep the magnet there, lift the lid off and lay the second magnet on the lid's sensor, in the small pocket on top of the front wall. **Beeps now:** the magnet in the lid is missing or loose. **Still silent:** a sensor, a wire or a solder joint of this column's post is broken |
| **B. Each joint between two columns** | One needle on a pin of a column's **plug**, the other on a pin of the next column's plug. Try all four pairings | Exactly one pairing beeps: the joint and the wires to it are good on the way out | No pairing beeps: the contact between these two columns is open, or a wire to it is broken |
| **C. The end cap** | Put the lids back on. Slide the end cap off as in step 12.2, and leave its lid on. In the side that stood against the last column sits a contact with six pins in a row: one needle on the first pin, the other on the third | The end cap is good | Lift its lid off and lay a loose magnet on the sensor under it. **Beeps now:** the magnet in that lid is missing or loose. **Still silent:** the end cap's sensor or one of its wires is broken |
| **D. The last column's contact** | The end cap is still off. In the side of the last base, where the end cap stood, sits the other half of that contact: one needle on its first pin, the other on each pin of the last column's **plug** in turn | One of the two pins beeps: this contact is good | The contact half or its wire to the plug is broken |

Slide the end cap on again until its latch clicks. Measure every column and joint, even after you found a fault: there may be two.

**If all of these are good,** the fault is in the part that no hand reaches from outside: the lift tower's sensor, the joint between the lift tower
and column 1, the wires that lead back along the floor, or their plug at the control board. First lift off the lift tower's lid and look at its underside: one magnet sits apart from
the others, over the sensor at the tower's front. If it is missing, that is the fault. If it is there, put the lid back and do this:

1. Push every plug together and lay it in its pocket, as in steps 13.7 and 13.8. Put the back covers on, all but column 2's.
2. Open column 2: chapter 19, and chapter 20 up to step 20.4. Its base and its plug stay where they are.
3. On the control board, find the socket marked `TH0`. The label on its cable says `W15 TH0-COVER`. Press the plug down. If it moved, it was loose, and you have
   probably found the fault: go to chapter 21. If it sat firm, lift it straight out.
4. Take the back covers of column 1 and of the last column off, and pull their two plugs apart again. If column 2 is the last, its plug is the second one.
5. Hold one needle on a contact of the `W15` plug and the other on each pin of **column 1's** plug. Do the same with the plug's other contact.
   One pairing must beep. If none does, the fault is **on the lift tower's side**.
6. Do the same with the pins of the **last column's** plug. One pairing must beep, at the other contact of the `W15` plug. If none does, the fault is
   **on the end cap's side**.
7. Push the `W15` plug back into `TH0`, and both column plugs together and into their pockets. Close column 2 with chapter 21, which also starts the machine.

**What to do with what you found.**

| What you found | What to do |
| --- | --- |
| A plug's halves stood apart | Push them together and lay them in the pocket: steps 13.7 and 13.8 |
| The magnet of a lid or of a back cover is missing or loose | Glue one in with one drop of instant adhesive gel (S-073), down to the bottom of its hole, as in step 18.12. This one may face either way. Let it set for ten minutes |
| **A**, a column's post, and the column is one you added | Take it off from step 14.2 on, and after it chapter 15. The machine cannot empty it first while the loop is open, so its cards stay in its bins: carry them level. Solder the post's wires and sensors anew (chapter 17; the sensor is S-042), and put the column back (chapters 12 and 13). If another column stands between it and the end cap, that one comes off first. If you use the machine without the column meanwhile, answer **I will put it back** when it asks |
| **A**, the post of column 1 or 2 | Do not solder inside the machine. `OPEN`: how a post of these two columns is taken out and its sensor changed → `docs` (after the first build) |
| **B**, or a fault **on the end cap's side** with a good end cap | With the end cap on, push it toward the lift tower, low down at its base, so that the columns close up, and measure again. If it stays silent, the contact is dirty, does not stand level with its wall, or has lost a wire. If the column on the end cap's side of the joint is one you added, take that one off as above, wipe both halves with a dry cloth, and look at the joints of steps 16.8 to 16.10. `OPEN`: how columns 1 and 2 are parted → `docs` (after the first build) |
| **C**, the end cap | It is off and in your hands. Solder the broken joint anew, or put in a new sensor (S-042), as chapter 1 of the assembly guide does |
| **D**, the last column's contact | If you added that column, take it off as above and look at the joints of steps 16.8 to 16.10. If it is column 2: `OPEN`, as for **B** |
| A fault **on the lift tower's side** | Push the columns together as for **B**, and measure again. If it stays silent: `OPEN`: how column 1 is taken from the lift tower, to reach its contact, its sensor and its wires → `docs` (after the first build) |
| Every measurement is good, and the `W15` plug sat firm | A contact may only part now and then. Measure again while someone presses on the lids and the joints. `OPEN`: how to tell a dead input on the control board → `elec` (after the first build) |

**Close it again.** Every plug is joined and lies in its pocket, with no wire in front of a post (steps 13.7 and 13.8). Every lid, its own back cover at each column, and the
end cap are on, and no needle or loose magnet is left inside. Plug in the 24 V adapter and after it the Pi, and keep your hands out: the machine moves by itself once it has started.
Under **More** › **Columns** the line **Closed** now says **yes**.

### A cover was lifted during a job
<!-- source: docs/interfaces/ICD-04-service-api.md section 2b (cover_open: nothing_moved, cards_touched; every storage pocket holding cards is touched before it is trusted); ADR-0018 (a move in progress finishes, then everything holds); software/app/web/app.js, CHOICE and wall() -->

If a cover comes off while the machine works and no prompt asked for it, the machine finishes the move it is making
and stops. Put the cover back. The prompt **A cover was lifted** asks whether any cards were touched: answer
**Nothing was moved** or **Cards were touched**. Either way the machine touches every pocket that holds cards before
it trusts them again, because it cannot tell which cover came off. A touch
finds a card added or taken out, but not two cards swapped. So if you moved cards, open **More** › **Wall map and pockets**, tap each pocket you
touched, and tap **I disturbed this pocket: stop trusting it**.

### A tray was opened while the machine held a card over it
<!-- source: docs/interfaces/ICD-04-service-api.md section 2b (tray_open: closing the tray answers it; the card is set down once the tray is seated); software/app/wireframes.html "Prompt: a tray is open" -->

The machine holds the card above the tray and waits as long as it takes. Push the tray back in until its magnet pulls
it shut: that is the answer, and the machine sets the card down.

### A pocket the machine no longer trusts
<!-- source: docs/interfaces/ICD-04-service-api.md section 2b (suspect_pocket; a doubted tray offers pocket_is_right only; "When a card may be fed in again"); docs/interfaces/ICD-05-catalog-schema.md section 3.6; software/app/web/app.js, doubted() and CAUSE; findings T-0306, T-0366, T-0431 -->

When something about a pocket does not add up, the machine stops using it and asks about it: **Pocket not trusted**. The prompt says where
the pocket is, how many cards it should hold, and why the machine doubts it. Its cards stay where they are, and cannot be brought out until
you answer. Nothing else waits for this: other jobs go on.

| Your answer | Choose it when | What the machine does |
| --- | --- | --- |
| **Check it**, with the time it takes | You are not certain. This is the safe answer | Takes the cards out one by one, looks at each, and puts its list right. It needs all covers on, all trays in and no other job running |
| **The pocket is right** | You looked into the pocket yourself, and its cards are the ones that were there, lying flat | Believes you, and looks at nothing |

You may stop a check with **Stop after this card**. Ask for it again and it goes on where it left off. A second pocket may be listed
meanwhile: the one the cards were being laid on. Asking for either goes on with the same check.

**Check the retrieved tray**, or the reject tray, is the same question about a tray. You can see a tray's cards yourself, so there is one
answer. If what lies there is not the number of cards the prompt gives, take every card off and push the tray in. Then answer **The tray is right**.

**Keep cards that came out of the machine until the pocket is checked.** This goes for a card you took from the pocket in doubt, one you took off a
tray in doubt, and one you found loose inside. Lay it aside until the check is done. The machine's list may still have that card in the pocket.
Fed in before the check, one card could be counted twice: it is filed as a new card, and the check then lists the old one as missing. The prompt
says so when it matters. Once no pocket is in doubt, put the card on the feed tray.

### A missing card
<!-- source: docs/interfaces/ICD-05-catalog-schema.md section 3.7 (the ways a card stops being missing); software/app/web/app.js, decks(); docs/interfaces/ICD-04-service-api.md section 2 (write_off) -->

A card is **missing** when the machine knows that it left its pocket and not where it went: it was dropped, or a check of its pocket did not
find it. **More** › **Decks and missing cards** lists each one with the pocket it was last in. Missing cards are still yours in the
catalog, but they cannot be brought out and are not exported.

- **If you find it**, put it on the feed tray and add it, as in chapter 3. The machine takes up its old record, so it is not counted twice.
- **If the machine finds it** while it checks a pocket, it leaves the list by itself.
- **If you never find it**, it stays on the list until you write it off (steps 6.2 and 6.3).

## 9. Export for Moxfield
<!-- source: software/app/web/app.js, exports(); software/service/export.py; ADR-0011 decision 4 (the machine never logs in anywhere); requirement R4; lanes/app/findings/T-0441.md (condition and language: C-1987; what the whole collection holds: C-1988) -->

The app saves your collection, or one deck that is out, as a file on your phone or laptop. You load it into Moxfield yourself: the machine
never logs in anywhere. Exporting moves nothing.

| Button | What the file is |
| --- | --- |
| **Moxfield CSV** | A table for Moxfield's import: count, name, set, number, condition, language |
| **Plain list** | One line a printing, such as `4 Lightning Bolt (STA) 42`. Most deck sites and the machine's own Retrieve screen read it |

- **The whole collection** is every card in the machine and every card out in a deck. Missing cards, and cards the camera could not read, are left out.
- A card whose printing is not reviewed is written by its name only. Do chapter 7 first if the printings matter to you.
- The machine does not track condition or language: **every row says Near Mint and English**. Correct on Moxfield the cards that are not.

### Step 9.1 · Open the Export screen on your phone or laptop

- **Screen:** More
- **Picture:** none needed
- **Do:** Under **More**, tap **Export**.
- **Check:** The Export screen shows **The whole collection**, and a part for each named deck that has cards out.
- **If not:** If there is no Export under More, you are at the machine's own screen: open the app on your phone, at `http://card-catalog.local`.

### Step 9.2 · Save the file

- **Screen:** Export
- **Picture:** none needed
- **Do:** Under **The whole collection**, or under a deck's name, tap **Moxfield CSV**.
- **Check:** A file ending in `.csv` is among your downloads: `card-catalog.csv`, or the deck's name.
- **If not:** If the app says **The file could not be made.**, tap the button again.

### Step 9.3 · Load the file into Moxfield

- **Screen:** none
- **Picture:** none needed
- **Do:** On moxfield.com, logged in to your own account, import the file into your collection.
- **Check:** Moxfield shows the cards with their sets and numbers. `[assumed: Moxfield reads this file's columns, the set and the collector number included; settled by reading 3.6 of B-007]`
- **If not:** `OPEN`: where Moxfield's import is, and what it says of a row it cannot read → `docs` (reading 3.6 of B-007)

**Chapter check.** Moxfield counts as many cards as Home's **Cards stored** and **Out in decks** together, less any the camera could not read.

## 10. Maintenance
<!-- source: release/MANIFEST.md row "User manual" (must cover maintenance); contents unknown until the first build -->

> OPEN: what wears, what to clean and how often, from the first build → `docs` (after the first build)

### Keeping the card data current
<!-- source: docs/interfaces/ICD-06-vision.md section 5 (the pin is a floor; the previous pair kept; "Check for an update" is not built: lanes/app/findings/T-0500.md); software/app/web/app.js, more() (the date and where newer data comes from); release/firmware/install.sh section 6 (index: unchanged, index: installed, and the service's restart); release/guide/SETUP.md, "To use a newer release" -->

The card data is what the machine compares each card with. Newer card data comes with a newer release of the machine's
software, and only when you install that release: the machine never fetches any by itself, and the app has no button for it.
The install checks the new data before it uses it and keeps the data it replaces one step back. No card already filed changes.

### Step 10.1 · Read the card data's date on the More screen

- **Screen:** More
- **Picture:** none needed
- **Do:** Under **This machine**, read the **Card data** line.
- **Check:** The line gives a number of printings and a date. Cards printed after that date are not in it.
- **If not:** If it says **none**, the machine has no card data: see chapter 6 of the setup guide.

**To put on newer card data**, when cards of a new set come back on the reject tray or lack their printing: let the
machine finish its job, and do what "To use a newer release" says, near the end of the setup guide. The Pi needs the internet for it. The
machine moves by itself when the install starts its service again, so keep every cover closed and your hands out. A line of
that install says what happened:

| The line starts with | What it means |
| --- | --- |
| `install: index: installed` | Newer card data is on the Pi. Step 10.1 now shows its date |
| `install: index: unchanged` | The newest release has the card data you already have. Try again after the next one; until then such a card is filed by name, or comes back |

### Calibrating the machine again
<!-- source: docs/interfaces/ICD-03-motion.md section 6 b ("After changing the cup, run a full calibration"; "Restore": the record wins); docs/interfaces/ICD-05-catalog-schema.md sections 3.11 and 3.12; docs/interfaces/ICD-04-service-api.md section 2.1 (calibrate, full); lanes/app/findings/T-0323.md; lanes/docs/findings/T-0370.md -->

A **full calibration** finds every pocket and tray again by touch. The machine does not ask for one after any of
these, so start it yourself:

| After you | Why |
| --- | --- |
| Changed the suction cup, even for the same model | Every pocket's place was found with the old cup. With a new one the machine may aim beside the middle of a pocket |
| Put the catalog back from a backup | The backup holds the calibration of the day it was made. At its next start the machine goes back to those older places, and does not say so |
| Opened column 2 (chapters 19 to 21) | Its two bins and the top guide rail do not stand again exactly where they stood |

Chapter 7 of the setup guide lists the other times. The cards in the pockets stay where they are; only the three trays
must be empty.

### Step 10.2 · Empty the three trays before a full calibration

- **Screen:** Home
- **Picture:** none needed
- **Do:** Empty each of the three trays, pulling it out by the lip along the top of its face, and leave it pushed fully in.
- **Check:** Under **Trays**, Home shows all three shut.
- **If not:** If a tray shows **out**, pull it out and push it in again until the magnet holds it.

### Step 10.3 · Start the full calibration

- **Screen:** Calibrate
- **Picture:** none needed
- **Warning:** From here the machine moves by itself. Keep every cover on and hands out until it says it has finished.
- **Do:** Open **More** › **Calibrate** and tap **Calibrate the whole wall**.
- **Check:** Home shows **Calibrating the wall**, and the retriever starts to move.
- **If not:** The button is greyed and says what is in the way: a tray open, a cover off, a job running, or a question waiting under **Needs attention**. Put that right and start it again.

### Step 10.4 · Wait for the full calibration to finish

- **Screen:** Home
- **Picture:** none needed
- **Do:** Leave the machine alone until **Calibrating the wall** is gone from Home.
- **Check:** The word at the top is **Idle**, and Home's last line says "calibrating · finished".
- **If not:** Home says **The calibration of the wall did not finish**, and why. If it names a pocket, take that column's lid off and look for a card or a tool across the mouth of that pocket. Put the lid back and start again from step 10.3. If the app now asks for the camera to be calibrated, follow chapter 7 of the setup guide from "Pull out the feed tray".

### Changing the suction cup
<!-- source: lanes/app/findings/T-0323.md (Impacts → docs); ICD-03 section 6 b; release/bom/bom.csv S-005 -->

Use the same cup as the one that came off (S-005 in the parts list). Then **run a full calibration, steps 10.2 to
10.4, before the machine moves another card.**

> OPEN: how the cup is reached, unscrewed and replaced in the built machine → `docs` (reading 2.2 of B-007), and how to tell that it is worn → `docs` (after the first build)

### Putting the catalog back from a backup
<!-- source: ICD-03 section 6 b, "Restore"; ICD-05 sections 3.11 and 3.12 (a copy of the database without its folder has no camera calibration); lanes/docs/findings/T-0370.md -->

Once the catalog is back and the machine has started, **run a full calibration, steps 10.2 to 10.4, before anything
else.** The catalog also lists the cards as they lay on the day of the backup: a card added, brought out or moved since
then is not where it says.

> OPEN: how a backup of the catalog is made and put back, and how the machine finds the cards moved since → `app` (proposed in finding T-0370)

**Chapter check.** The More screen shows the card data's date, and a card from the newest set you own is identified
when you add it.

> OPEN: going back to the card data kept one step back, if a new one names cards worse → `app`, `vision` (proposed in finding T-0207)

## 11. Troubleshooting
<!-- source: release/MANIFEST.md row "User manual"; docs/interfaces/ICD-03-motion.md (error strings) -->

> OPEN: a table of symptoms and what to do, from the first build → `docs` (after the first build)

### What the app says, and what to do
<!-- source: docs/interfaces/ICD-04-service-api.md section 1 (no_card_data, guide_not_installed, wrong_address; "Whose requests"); docs/interfaces/ICD-03-motion.md section 3 (c) (a damaged settings file is moved aside at the next start); findings T-0324, T-0340, T-0348, T-0352 -->

| What you see | What it means | What to do |
| --- | --- | --- |
| "No card data on this machine" | The file the machine compares cards with is missing. Cards can be brought out, but no new card can be read | Connect the Pi to the internet, run the install again ("Run the install" in chapter 3 of the setup guide), and restart the machine |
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
| `cancelled` | A command was cut off (below the table) |

### Opening the machine to clear a fault
<!-- source: ADR-0018 (eight covers on magnets: five lids on top, three back covers; nothing else comes off; not unplugged; nothing moves with a cover off) -->

Only the covers come off: the lids on top (one over each column, one over the lift tower, one over the end cap) and
the back covers (one behind each column). Each is held by magnets and comes off by hand, with no tool. Everything
else carries the machine and stays on, except when a plug at the control board is loose or the cover sensors' wires are broken: then column 2 is opened, with both plugs out (chapters 19 to 21). While any cover is off the machine starts no move. Take a cover off only when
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

The buttons **Add a column** and **Empty a column** are on the phone and on the machine's screen, under **More** › **Columns**. The
same screen shows how many columns the machine counts, whether the wall is open or closed, and what to do next.

### What is in the column
<!-- source: cad/assembly.py ADDON_KIT; lanes/bom/build_bom.py ADDON_PRINTED, ADDON_BOUGHT, ADDON_NOT_PRICED; docs/interfaces/ICD-02-electrical.md section 6 (cover loop) -->

**Make the column up on a table before you start, with chapters 16 to 18:** every piece in the second table is then one thing in your hand. Nothing in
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
| Plug lead, cut in two: the plug behind the column | S-084 | 1 |
| Sensor wire, 28 AWG | S-077 | 2.7 m, cut as chapter 16 says |
| Socket head screw M2 × 5 | F-007 | 2 |

Glue (S-073), heat-shrink (S-080) and polyimide tape (S-085) are used up in making it. From the machine's own first build you also need the
assembly prop (`bin_prop`, P-011), a 1.5 mm hex key and a 2 mm hex key.

> OPEN: every fit below (pins and latch, clips, the post's snap, the screws in plastic) is as drawn; nothing has been printed, so no step here has been tried → B-005, B-006

**Every piece of a column is placed by hand.** Only the track rail and the toothed strip the retriever drives along
meet the ones before them by themselves, because they ride in on the base.

| In your hand | Made up beforehand | Goes on in |
| --- | --- | --- |
| The base | With its track rail piece lying in it, a joint contact half in each side wall, and the plug taped to the outside of its back wall | Step 12.3 |
| The bottom bin | With its window pane | Step 12.6 |
| The upper bin | With its window pane | Step 12.8 |
| Three clips | — | Step 12.9 |
| The post with the top guide rail piece | The rail pressed onto the post's rib, with its four keepers, the reed clip with the back cover's sensor in it, and the plug's socket at the post's foot | Steps 13.1 and 13.2 |
| The strut and its two screws | Tied to the post by the two thin wires of the lid's sensor | Steps 13.3 and 13.4 |
| The lid's sensor | Hanging on its wires from the front of the strut | Step 13.5 |
| The lid | With its magnets | Step 13.6 |
| The back cover | With its magnets | Step 13.9 |

Two things come off the machine and go back on: the end cap, in one piece, and the strut at the right-hand end of the
wall, with its two screws. No lid or back cover of a standing column comes off.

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

- **Screen:** Columns
- **Picture:** none needed
- **Do:** Open **More** › **Columns**, tap **Add a column** and confirm with **Start: park the retriever**.
- **Check:** The retriever drives into the lift tower and stops, and the screen says **Add the column now** and lists what to put on.
- **If not:** If the button is greyed or refused, the screen says why: a job still running, a tray open, a cover off, or a question waiting under **Needs attention**. Clear that first.

### Step 12.2 · Slide the end cap off to the right in one piece

- **Tools:** 2 mm hex key
- **Screen:** Columns
- **Picture:** required (the small round hole at the front of the end cap's base, halfway up beside the joint; the way the cap slides) — `img/U-12.2.png`, not rendered yet
- **Way round:** Hold the end cap low, by its base: its upper parts only stand on it.
- **Warning:** Slide it straight right for at least 50 mm `[derived from CAD: demo/grow.json, step cap_off]` before you lift or turn it: until then parts of the joint and the last post can still catch it.
- **Do:** Press the hex key into the small round hole at the front of the end cap's base and slide the whole cap right.
- **Check:** The cap is off with its lid still on, two tapered pins stand out of the last base, and the screen shows the wall open.
- **If not:** If it does not part, press the key in further and pull at the same time: the key pushes a small hooked arm free. `OPEN`: whether that is enough on a printed joint → B-006

### Step 12.3 · Push the new base onto the pins of the last base

- **Parts:** 1 × base made up in chapters 16 and 18 (`bin_base`, P- not allocated)
- **Tools:** none
- **Screen:** Columns
- **Picture:** required (the wall with two holes toward the machine; the rail's end toward the rail before it) — `img/U-12.3.png`, not rendered yet
- **Way round:** Open side up, the pedestals toward the back, the wall with two holes toward the machine.
- **Do:** From the right, slide the new base along the table onto the two pins until the latch clicks.
- **Check:** The front is one straight line with no gap at the joint, a pull by hand does not part it, and the two track rail ends touch.
- **If not:** If the latch does not click, look for strings of plastic on the pins and in their holes. To part the bases again, use the hex key as in step 12.2.

### Step 12.4 · Turn out the two screws of the last strut

- **Tools:** 1.5 mm hex key
- **Screen:** Columns
- **Picture:** required (the strut at the wall's right-hand end; its two screws on top, near the back) — `img/U-12.4.png`, not rendered yet
- **Do:** On top of the machine, at the right-hand edge of the last lid, turn out the two small screws of the strut.
- **Check:** Both screws are in your hand, and the strut lifts a little when you push it up from its front end.
- **If not:** If the strut does not move, look for a screw that is still in its thread.

### Step 12.5 · Lay that strut on the lid beside it

- **Tools:** none
- **Screen:** Columns
- **Picture:** required (up, left, and down on the lid; its two wires still on; the post left standing) — `img/U-12.5.png`, not rendered yet
- **Warning:** Two thin wires stay on the strut. Move it no further than the lid beside it, and do not pull on them.
- **Do:** Lift the strut straight up about 12 mm, move it left about 24 mm, and set it down on the lid.
- **Check:** The strut lies on the lid by itself. The post behind it still stands, and the top guide rail does not move when you touch it `[derived from CAD: ADR-0027 Amendment 4; demo/grow.json]`.
- **If not:** If the post comes up with the strut, a screw is still in: put the strut back and do step 12.4 again.

### Step 12.6 · Lower the bottom bin onto the new base

- **Parts:** 1 × bin with its window pane (`bin_shell` and `bin_window`, P- not allocated)
- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Way round:** Pockets up, window to the front.
- **Do:** On the new base, lower the bin so the two short grooves under its front wall drop over the base's two tongues.
- **Check:** The bin's front is flush with its neighbour's. It does not slide left or right, and does not rock when you press on its middle.
- **If not:** If it slides, lift it and set it down again a little further back or forward. If it rocks, the base below is not pushed fully home (step 12.3).

### Step 12.7 · Stand the prop on the new bin

- **Parts:** 1 × assembly prop (`bin_prop`, P-011)
- **Tools:** none
- **Screen:** Columns
- **Picture:** required (where the prop stands; which way up) — `img/U-12.7.png`, not rendered yet
- **Way round:** Wide foot down, running left to right, the tall web upright.
- **Do:** On the new bin, stand the prop on the walls of the rear row of pockets, in the middle.
- **Check:** The prop stands by itself and does not rock. Its foot rests on pocket walls, not down inside a pocket.
- **If not:** Move it along until the foot spans the walls between two pockets.

### Step 12.8 · Set the upper bin on the prop and the bin below

- **Parts:** 1 × bin with its window pane (`bin_shell` and `bin_window`, P- not allocated)
- **Tools:** none
- **Screen:** Columns
- **Picture:** required (grooves over the tongues on the bin below; the prop under its back) — `img/U-12.8.png`, not rendered yet
- **Way round:** Pockets up, window to the front.
- **Warning:** The prop holds the bin from below only. A knock from the front tips it backward. Keep a hand near it until step 12.9 is done.
- **Do:** On the bin with the prop, lower the second bin so the grooves under its front wall drop over the two tongues below.
- **Check:** The two fronts are flush, the upper bin does not slide left or right, and it rests on the prop without rocking.
- **If not:** Lift it and set it down again until the grooves find the tongues. If something stops it at its left edge, the strut is not off yet (step 12.5).

### Step 12.9 · Push three clips into the joint between the two bins

- **Parts:** 3 × clip (`bin_clip`, P- not allocated)
- **Tools:** none
- **Screen:** Columns
- **Picture:** required (three small bow-tie slots across the joint; narrow end goes in first) — `img/U-12.9.png`, not rendered yet
- **Way round:** Narrow end first.
- **Do:** Where the two new bins meet at the front, push a clip by thumb into each of the three slots until it stops.
- **Check:** Each clip stops a little inside the front face.
- **If not:** A clip that stands proud is in narrow end last. Pull it out with a fingernail and turn it round.

### Step 12.10 · Pull the prop out through the back

- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Do:** From behind the machine, slide the prop backward off the pocket walls and out.
- **Check:** The upper bin stays level with nothing under its back. Keep the prop: the next column needs it.
- **If not:** If the prop is held tight, a clip is not fully in: push all three again (step 12.9).

### Step 12.11 · Put the strut back over both columns

- **Tools:** none
- **Screen:** Columns
- **Picture:** required (one tab in each column's slot; the rear end on the post's plate) — `img/U-12.11.png`, not rendered yet
- **Way round:** The way it came off: tabs down at the front, the two screw holes at the back.
- **Do:** From the lid, lift the strut, move it right over the seam, and lower it until both tabs drop into their slots.
- **Check:** The strut lies flat, level with the lid beside it, and one tab sits in the old column's bin and one in the new one's.
- **If not:** If it stands high at the front, a tab is beside its slot: check that the two upper bins' fronts are in line. If it stands high at the back, look for a wire under it.

### Step 12.12 · Tighten the strut's two screws

- **Parts:** 2 × socket head screw M2 × 5 (F-007) from step 12.4
- **Tools:** 1.5 mm hex key
- **Screen:** Columns
- **Picture:** none needed
- **Warning:** Do not leave the screws out, even though the strut looks held. A loose strut lets the top guide rail shift, and the machine misreads its pockets.
- **Do:** At the back of the strut, turn both screws in until their heads touch it.
- **Check:** Both heads are down, and the strut does not lift or rattle when you push it from below.
- **If not:** The thread is cut in plastic: if a screw turns without tightening, `OPEN`: what to do with a worn thread → B-006

**Chapter check.** From the front, the new column stands in one flat line with the wall, two windows one above the
other. Its top and back are open, and its right-hand side is open too. The old column still has its lid and back cover.

## 13. Adding a column: the rail, the covers and the end cap
<!-- source: ADR-0027 Amendment 3 steps 7 and 8 as Amendment 4 leaves them; demo/grow.json steps frame_on, covers_on, cap_on; finding T-0309 (the plug's pocket in the post's foot); software/service/STATE_MACHINE.md section 11 (what the machine does once the wall is closed) -->

The new post brings its own piece of top guide rail. Its left end goes in first, under the post you left standing. The
machine is still waiting: do not close the wall until step 13.10.

### Step 13.1 · Press the rail's left end up under the standing post

- **Parts:** 1 × joint frame with the top guide rail piece on it (`bin_frame`, P- not allocated; the rail is 216 mm of S-023)
- **Tools:** none
- **Screen:** Columns
- **Picture:** required (right end raised a little; the left end going in under the standing post's plate, against the rail before it) — `img/U-13.1.png`, not rendered yet
- **Way round:** The post hangs down at the right, behind the bins. The rail's row of magnets faces up. Hold the right end a little higher than the left.
- **Warning:** The new strut hangs from the post by two thin wires. Hold it in the same hand as the post, and do not let it drop.
- **Do:** From above, behind the new bins, slide the rail's left end under the standing post's plate and press it up until it clicks.
- **Check:** The left end touches the end of the rail before it, and does not fall when you hold only the right end.
- **If not:** If it does not click, look for strings of plastic on the standing post's rib and in the rail's slot. If it will not go under, raise the right end a little more.

### Step 13.2 · Lower the right end until the post stands on the base

- **Tools:** none
- **Screen:** Columns
- **Picture:** required (the post's foot on the base's back wall, at the column's right-hand edge; the plug's lead in the notch at the front of the foot) — `img/U-13.2.png`, not rendered yet
- **Way round:** Where the post will stand, the plug's lead comes out of the groove in the base's back wall. First bend it forward and to the left there, so that it lies in front of the post's foot and not under it.
- **Do:** At the right-hand end, lower the rail and its post until the post stands on the back wall of the new base.
- **Check:** The rail runs on level. A fingernail drawn along its underside, across the joint, does not catch. At the front of the post's foot is a small notch: with a fingernail, the plug's lead goes into it.
- **If not:** If the nail catches, press the rail up at the joint once more. If the post stands high, the lead is under its foot: raise the post a little and draw the lead forward.

### Step 13.3 · Lower the new strut into place

- **Parts:** 1 × strut (`bin_strut`, P- not allocated)
- **Tools:** none
- **Screen:** Columns
- **Picture:** required (front tab in the new upper bin's slot; rear end on the post's plate; the sensor and its wires in front) — `img/U-13.3.png`, not rendered yet
- **Way round:** Tabs down at the front, the two screw holes at the back, the lid's sensor hanging free at the front.
- **Do:** At the new column's right-hand edge, lower the strut straight down onto the post's plate and the bin's front.
- **Check:** The strut lies flat front and back, its left-hand tab is in the slot of the new upper bin, and no wire is pinched under it.
- **If not:** Lift it, lay the two wires in the groove underneath, and lower it again.

### Step 13.4 · Tighten the new strut's two screws

- **Parts:** 2 × socket head screw M2 × 5 (F-007)
- **Tools:** 1.5 mm hex key
- **Screen:** Columns
- **Picture:** none needed
- **Warning:** As in step 12.12: the strut must be screwed down, not only laid in.
- **Do:** At the back of the new strut, turn both screws in until their heads touch it.
- **Check:** The screws cut their own thread, so they turn stiffly. The strut does not lift or rattle when you push it from below.
- **If not:** If a screw will not start, the strut is not down on the plate: do step 13.3 again.

### Step 13.5 · Press the lid's sensor into its pocket

- **Tools:** none
- **Screen:** Columns
- **Picture:** required (the small pocket on top of the upper bin's front wall, near its right-hand end; the wires in the groove beside it) — `img/U-13.5.png`, not rendered yet
- **Way round:** Lying flat, its wires toward the strut. Use no glue: the lid holds it down, and it has to come out again if you ever take the column off.
- **Do:** On top of the new upper bin's front wall, lay the sensor in the small pocket near the right-hand end.
- **Check:** The sensor and its two wires lie below the top of the wall: a finger drawn across feels nothing standing out `[derived from CAD: lid_reed_cuts() in cad/parts/bin_shell.py]`.
- **If not:** If a wire stands out, lay it in the groove that runs from the pocket to the strut. Do not press on the sensor with a tool: it has glass inside.

### Step 13.6 · Lower the lid onto the new column

- **Parts:** 1 × lid (`bin_lid`, P- not allocated)
- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Way round:** Rib underneath, at the back.
- **Do:** Between the two struts, lower the lid straight down so its rib drops into the slot on top of the rail.
- **Check:** The lid lies flat, level with its neighbour, and the magnets pull it down over the last few millimetres.
- **If not:** A lid that rocks has its rib outside the slot, or the sensor from step 13.5 under it. Lift it straight up and look.

### Step 13.7 · Push the base's plug into the socket at the post's foot

- **Tools:** none
- **Screen:** Columns
- **Picture:** required (seen from behind, no back cover: plug and socket held in the fingers at the foot of the post) — `img/U-13.7.png`, not rendered yet
- **Way round:** From behind, peel the plug's tape off the back wall. Hold both by their housings, never by the wires.
- **Do:** Beside the foot of the new post, push the plug into the socket until it stops.
- **Check:** The two housings meet with no pins showing between them, and a light pull on the housings does not part them.
- **If not:** If the plug does not go in, turn it over. A plug left apart does no harm, but the machine does not start: it reads as if a cover were off.

### Step 13.8 · Lay the joined plug and its wires into the pocket in the post's foot

- **Tools:** steel ruler
- **Screen:** Columns
- **Picture:** required (the post's foot seen from the front left: the plug upright between the two lower bars, the spare lead folded beside it, the wires behind the three bars) — `img/U-13.8.png`, not rendered yet
- **Way round:** The pocket opens toward the front of the machine, away from you: reach round the post on the side of the lift tower. The plug stands upright between the two lower bars. The spare lead lies folded beside it. The bars are free at their ends toward the lift tower: slip the wires in there, one at a time.
- **Warning:** The retriever's mast passes 2 mm in front of the post `[derived from CAD: findings T-0362, T-0309]`. A wire that stands out is caught and torn. The bars are thin: do not bend them.
- **Do:** Into the pocket, lay the plug between the two lower bars and slip every wire behind the three bars.
- **Check:** The ruler's edge, held upright along the front of the post's foot, touches the post all the way: no wire and no housing stands out in front of it, and none hangs out at the side.
- **If not:** If the plug or the folded lead stands out, take it out and fold the lead flatter, beside the plug and not over it. `OPEN`: whether the plug fits its pocket, and whether the three bars print whole → B-006

### Step 13.9 · Stand the back cover behind the new column

- **Parts:** 1 × back cover (`bin_back`, P- not allocated)
- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Way round:** Bosses at the top, facing the machine.
- **Do:** Behind the new column, set the cover's foot on the base's two rear tongues and tip its top in against the rail.
- **Check:** The magnets pull the cover's head onto the rail, and its top edge sits under the lid's rear lip.
- **If not:** A cover that will not close has its foot off the tongues: tip it back, reseat the foot and close it again.

### Step 13.10 · Push the end cap onto the new end

- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Way round:** Hold it low, by its base, its open side toward the machine.
- **Warning:** The machine starts to move by itself once the end cap is on. Take tools, the prop and your hands out first.
- **Do:** From the right, slide the end cap along the table onto the new base's two pins until the latch clicks.
- **Check:** The front is one straight line to the end, and the screen shows the wall closed.
- **If not:** If the screen still says **The wall is open.**, check that every lid and back cover is down, the end cap is on, the plug of step 13.7 is pushed home, and every column is pushed up against the one before. If all are, find the fault as chapter 8 says under "Every cover is on, and the app still says one is open".

### Step 13.11 · Wait until the machine has checked the new column

- **Screen:** Columns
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
| "none was added" | The count came out as before. Check the joint of step 12.3 and the end cap, and start **Add a column** again |
| **Not checked yet**, with the column's number | The machine has tried twice. Look into the new column from above, with its lid off, for a card, a tool or a string of plastic; put the lid back and tap **Check the column again** |
| A pocket of the new column is not trusted | The machine felt something in it. Take the lid off (top level) or the back cover off (bottom level), empty the pocket, close it, and have the machine check that pocket again from **Needs attention** |

## 14. Taking a column off: the covers, the rail and the bins
<!-- source: ADR-0027 section 6 ("Empty a column") and Amendment 3 ("Taking a column off is the same list backward"); docs/interfaces/ICD-04-service-api.md section 2.1 (empty_column) and 2b (column_missing); finding T-0172 (the parking step, run in the twin) -->

Only a column you added comes off: columns 1 and 2, with the lift tower, are the machine. (To reach the
control board under column 2, do chapters 19 to 21 instead.) Take the right-hand one. Its cards go to other pockets first, by themselves. **Leave the power on**, as when you added it.

If you take a column off with cards still in it, those cards stay in the machine's list as "not connected" until the
column is back. Carried by hand they can slide out of their pockets, so empty it first whenever there is room.

### Step 14.1 · Empty the right-hand column from the app

- **Screen:** Columns
- **Picture:** none needed
- **Do:** Open **More** › **Columns**, tap **Empty a column**, choose the column with the highest number and confirm with **Start: empty column** and its number.
- **Check:** The machine moves the column's cards elsewhere, the retriever drives into the lift tower and stops, and the screen says that the column can come off.
- **If not:** If the screen says the machine is full, the cards do not fit in the other columns: bring some out first (chapter 5). If it says a pocket needs a check, do that from **Needs attention** and start again. If you change your mind once the column is empty, tap **Leave it on**.

### Step 14.2 · Slide the end cap off to the right in one piece

- **Tools:** 2 mm hex key
- **Screen:** Columns
- **Picture:** none needed
- **Warning:** As in step 12.2: straight right for at least 50 mm before you lift or turn it.
- **Do:** Press the hex key into the small round hole at the front of the end cap's base and slide the whole cap right.
- **Check:** The cap is off with its lid still on, and the screen shows the wall open.
- **If not:** As in step 12.2.

### Step 14.3 · Lift the lid and the back cover off the last column

- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Do:** At the right-hand column, lift the lid straight up and tip the back cover off by its top.
- **Check:** You see the column's pockets from above and its rail from behind. Its neighbour still has both covers.
- **If not:** If the back cover does not come, lift it a little first: its top edge sits under the lid's lip.

### Step 14.4 · Pull the plug at the post's foot apart

- **Parts:** polyimide tape (S-085)
- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Way round:** From behind. First reach round the post on the side of the lift tower, slip the wires out from behind the three bars at the front of its foot, and take the plug out of the pocket. Hold both halves by their housings, never by the wires.
- **Do:** Beside the foot of the last column's post, pull the plug straight out of the socket.
- **Check:** The socket hangs from the post and the plug from the base, and no wire ties the two together.
- **If not:** If it does not come, move the two housings a little from side to side as you pull. Once it is out, tape the plug to the outside of the back wall, 30 mm to the left of the post, as it was when you made the column up.

### Step 14.5 · Lift the lid's sensor out of its pocket

- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Do:** On top of the last column's front wall, near its right-hand end, lift the sensor out by its two wires.
- **Check:** The sensor hangs free from the front of the right-hand strut.
- **If not:** If it is stuck, push it up from its bare end with a fingernail. Do not use a tool: it has glass inside. If it was glued in, `OPEN`: how to free it without breaking it → `docs` (after the first build)

### Step 14.6 · Turn out the four screws of the last two struts

- **Tools:** 1.5 mm hex key
- **Screen:** Columns
- **Picture:** none needed
- **Do:** On top of the machine, turn out the two screws of each strut beside the last column, left and right.
- **Check:** Four screws are in your hand. Keep two for step 15.2.
- **If not:** As in step 12.4.

### Step 14.7 · Lift the right-hand strut out

- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Warning:** Two thin wires tie it to the post behind it. Hold it beside the post until step 14.8 is done.
- **Do:** At the machine's right-hand end, lift the strut straight up out of its slot.
- **Check:** The strut is in your hand, and the post still stands.
- **If not:** If it does not come up, a screw is still in.

### Step 14.8 · Pull the rail piece out to the right with its post

- **Tools:** none
- **Screen:** Columns
- **Picture:** required (right end raised a little, the piece drawn right, out from under the standing post) — `img/U-14.8.png`, not rendered yet
- **Do:** Behind the last column, raise the post and the rail's right end a little and pull the rail right until it lets go.
- **Check:** The rail piece, its post and the strut are out together. The rail before it did not move, and its post still stands.
- **If not:** A small snap holds the left end: press the left end down with a thumb while you pull. `OPEN`: how hard the printed snap holds → B-006

### Step 14.9 · Lay the next strut on the lid beside it

- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Warning:** As in step 12.5: its two wires stay on.
- **Do:** Lift the strut left of the last column about 12 mm, move it left about 24 mm, and set it on the lid.
- **Check:** The strut lies on the lid by itself, and nothing hooks into the last column's upper bin any more.
- **If not:** As in step 12.5.

### Step 14.10 · Slide the prop in under the upper bin

- **Parts:** 1 × assembly prop (`bin_prop`, P-011)
- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Way round:** Wide foot down, running left to right.
- **Do:** From behind the machine, slide the prop onto the pocket walls of the bottom bin's rear row, in the middle.
- **Check:** The prop stands under the back of the upper bin with almost no room above it.
- **If not:** If it will not go in, press the upper bin's back edge up a little with the other hand.

### Step 14.11 · Pull the three clips out of the front

- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Warning:** Without its clips the upper bin only stands. Keep a hand near it until step 14.12 is done.
- **Do:** At the joint between the two bins, pull each of the three clips out toward you.
- **Check:** Three clips are out, and the upper bin rests on the prop.
- **If not:** `OPEN`: how a clip that a fingernail does not move is pulled out without marking the front → B-005 (its step 22 uses pliers)

### Step 14.12 · Lift off the upper bin, the prop and the bottom bin

- **Tools:** none
- **Screen:** Columns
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
- **Screen:** Columns
- **Picture:** none needed
- **Way round:** Tabs down at the front, the two screw holes at the back.
- **Do:** From the lid, lift the strut, move it right about 24 mm, and lower it onto its post and the bin's front.
- **Check:** The strut lies flat, level with the lid beside it. Its left-hand tab is in its slot, and the other hangs free until the end cap is on.
- **If not:** As in step 12.11.

### Step 15.2 · Tighten its two screws

- **Parts:** 2 × socket head screw M2 × 5 (F-007) from step 14.6
- **Tools:** 1.5 mm hex key
- **Screen:** Columns
- **Picture:** none needed
- **Warning:** As in step 12.12: do not leave them out.
- **Do:** At the back of the strut, turn both screws in until their heads touch it.
- **Check:** The strut does not lift or rattle when you push it from below.
- **If not:** As in step 12.12.

### Step 15.3 · Slide the empty base off to the right

- **Tools:** 2 mm hex key
- **Screen:** Columns
- **Picture:** none needed
- **Do:** Press the hex key into the small round hole at the front of the empty base and slide the base right.
- **Check:** The base is off with its track rail piece in it, and two tapered pins stand out of the base before it.
- **If not:** As in step 12.2.

### Step 15.4 · Push the end cap onto the wall's new end

- **Tools:** none
- **Screen:** Columns
- **Picture:** none needed
- **Warning:** As in step 13.10: the machine starts to move by itself once the end cap is on.
- **Do:** From the right, slide the end cap along the table onto the last base's two pins until the latch clicks.
- **Check:** The screen shows the wall closed, and the machine finds home and counts one column fewer. From four columns it also touches pockets for a while, to find out which column went.
- **If not:** As in step 13.10.

### Step 15.5 · Answer that the column is gone

- **Screen:** Needs attention
- **Picture:** none needed
- **Do:** On the prompt **A column is off**, which asks whether it is coming back, tap **It is not coming back**.
- **Check:** The prompt closes, and the screen counts one column fewer, with no card listed as missing from it.
- **If not:** If the prompt asks **Which column did you take off?**, the machine could not tell: the column came off without **Empty a column**, or it was not the one you emptied. Tap the column you took, counted from the lift tower, and answer the question that follows.

**Chapter check.** The wall is closed, the screen counts one column fewer, and nothing waits under **Needs attention**.

If you mean to put the column back later, tap **I will put it back** instead: nothing is forgotten, and the question closes when
the count finds the column again. Put it back at the right-hand end, as in chapters 12 and 13, and the machine checks its
cards by touch before it trusts them.

## 16. Making a column up on the table: the wires and the base
<!-- source: ICD-02 section 6 ("Topology", "Joint contact", "The base's two wires on the plug's lead", "Reed leads and their joints", "At the post's foot"); lanes/bom/build_bom.py ADDON_BOUGHT; the same work as chapters 1 and 8 of ASSEMBLY.md, for one plain base (findings T-0385, T-0400, T-0309, T-0573) -->

This and the next two chapters turn one column's prints and bought parts into the pieces chapters 12 and 13 start from. The
machine takes no part in it and may go on working. It is the same work as in the machine's first build, for one column.

You need, besides the parts in chapter 12's table: soldering iron and solder, wire stripper, scissors, steel ruler, multimeter,
heat gun, hacksaw, mitre box, flat file, felt pen, needle.

**What the wires do.** The column's two sensors close when their covers are on. They sit in one long loop of wire with all the
machine's other cover sensors. The loop comes into the column through the joint contact at its left, goes up to the sensors
through a small **plug** behind the column, and leaves through the joint contact at its right.

Cut the wires to these lengths. All of it is the same black wire, so tie a labelled strip of tape to each:

| Wire | Length | From | To |
| --- | --- | --- | --- |
| BL | 350 mm | the plug | the contact at the base's left |
| BR | 100 mm | the plug | the contact at the base's right |
| Return | 350 mm | the contact at the base's left | the contact at its right |
| L | 750 mm | the lid's sensor | the plug's socket |
| Link | 650 mm | the lid's sensor | the back cover's sensor |
| R | 450 mm | the back cover's sensor | the plug's socket |
| Bridge, two of them | 25 mm | the first pin of a contact half | its last pin |

That is 2.7 m in all `[derived: the table above]`. The lengths are those of the assembly guide's chapter 1. They rest on a guess of how much
a wire wanders on its way, and nobody has tried them; nor has anyone tried the distances in chapter 17.

### Step 16.1 · Cut the leads of the two sensors

- **Parts:** 2 × cover sensor (S-042)
- **Tools:** scissors, steel ruler
- **Screen:** none
- **Picture:** none needed
- **Way round:** Measure from the sensor's body. Both leads of one sensor get the same length.
- **Warning:** Do not bend a lead right at the body, and never squeeze the body: it has glass inside.
- **Do:** Cut both leads of one sensor to 60 mm, and both leads of the other to 40 mm.
- **Check:** The one with long leads is the **lid's sensor**, the one with short leads the **back cover's sensor**.
- **If not:** A lead cut too short cannot be used. Take a new sensor.

### Step 16.2 · Cut the plug lead 100 mm from its socket

- **Parts:** 1 × plug lead (S-084)
- **Tools:** scissors, steel ruler
- **Screen:** none
- **Picture:** required (the lead with its two ends: socket with two small holes, plug with two pins inside; the cut near the socket) — `img/U-16.2.png`, not rendered yet
- **Way round:** The socket is the end with two small holes. The plug has two thin pins inside. Measure from the socket.
- **Do:** 100 mm from the socket, cut straight through both wires of the lead.
- **Check:** You have a short piece with the socket, and a long one, 325 mm, with the plug.
- **If not:** A lead cut near the plug instead leaves too little wire for the base. Take a new lead.

### Step 16.3 · Cut the six wires and the two bridges

- **Parts:** 28 AWG sensor wire (S-077)
- **Tools:** scissors, steel ruler
- **Screen:** none
- **Picture:** none needed
- **Do:** Cut the wires in the table above, and label each as you cut it.
- **Check:** Six labelled wires and two short bridges lie on the table.
- **If not:** If two got mixed up, measure them: every wire has its own length.

### Step 16.4 · Strip the ends of the wires and the leads

- **Tools:** wire stripper
- **Screen:** none
- **Picture:** none needed
- **Way round:** Leave one end of L and one end of R as they are: they are cut again in step 17.10. On the two bridges strip 3 mm.
- **Do:** At every other end of a wire, a sensor's lead or the plug lead's cut, strip off about 5 mm of insulation.
- **Check:** Bare strands show at every end, and none is cut off or sticks out sideways.
- **If not:** If strands came off with the insulation, use the stripper's next larger notch and strip again a little further back.

### Step 16.5 · Lead the long plug lead through the base from behind

- **Parts:** 1 × base (`bin_base`, P- not allocated)
- **Tools:** none
- **Screen:** none
- **Picture:** required (the base from above: the narrow groove near the right-hand wall, the lead in it under the toothed strip and under the block in front of it, the plug behind the strip, the bare ends out over the right-hand wall) — `img/U-16.5.png`, not rendered yet
- **Way round:** Base open side up, its front toward you. Near the right-hand wall a groove 3 mm wide runs in the floor from the back wall forward. It passes under two things as short tunnels: first the toothed strip, 14 mm long, and then the block in front of it, 24 mm long `[derived from CAD: base_channels() in cad/parts/bin_shell.py]`. The bare ends go in from behind, the plug stays behind the toothed strip.
- **Warning:** Do this before you solder. Neither the plug nor a soldered joint in its sleeve fits through the tunnels.
- **Do:** From behind, push the lead's two bare ends along the groove through both tunnels, and draw them out over the right-hand wall.
- **Check:** About 100 mm of the lead hangs outside the right-hand wall, near the front, and the plug lies inside the base behind the toothed strip.
- **If not:** If the ends catch in a tunnel, push one wire through at a time. If a tunnel is blocked, pull the strings of plastic out with a needle.

### Step 16.6 · Solder BL and BR to the long plug lead

- **Parts:** 3/32 inch heat-shrink (S-080)
- **Tools:** scissors, soldering iron and solder
- **Screen:** none
- **Picture:** required (plug, its two wires, one joint on BL and one on BR, the sleeves pushed back) — `img/U-16.6.png`, not rendered yet
- **Way round:** First cut two sleeves of heat-shrink 15 mm long, and slide one onto BL and one onto BR, well away from the bare ends: after soldering they no longer go on. Work outside the base, beside its right-hand wall. Either wire of the lead takes either BL or BR.
- **Warning:** Keep the iron away from the printed base: it melts.
- **Do:** Lay the lead's two bare ends along one bare end of BL and of BR, and solder them.
- **Check:** Each joint is smooth and holds when you pull lightly, and each wire carries a loose sleeve.
- **If not:** If a joint is a blob, melt it again and draw the iron off along the wire: the sleeve has to pass over it. If a sleeve is missing, melt the joint, slide one on and solder again.

### Step 16.7 · Shrink the two sleeves over the joints

- **Tools:** heat gun
- **Screen:** none
- **Picture:** none needed
- **Warning:** Keep the hot air off the printed base: it goes soft. Hold the joints well outside its wall.
- **Do:** Slide each sleeve over its joint and warm it until it grips the wire all round.
- **Check:** No bare metal shows at either end of a sleeve, and it does not slide.
- **If not:** If metal shows, wrap the gap in two turns of tape.

### Step 16.8 · Solder a bridge across the outer pins of each contact half

- **Parts:** 1 × pair of joint contacts (S-051)
- **Tools:** soldering iron and solder, multimeter
- **Screen:** none
- **Picture:** required (a half from behind: six pins in a row, the short wire arching over the four inner ones) — `img/U-16.8.png`, not rendered yet
- **Way round:** Work on the back, where the six solder pins stand in a row.
- **Warning:** Take the iron off as soon as the solder flows. A pin that gets too hot sinks into the plastic.
- **Do:** On the back of each half, solder a bridge from the first pin of the row to the last.
- **Check:** With the multimeter set to beep, the first and the last pin beep together. The first pin and either middle pin stay silent.
- **If not:** If a middle pin beeps too, bare wire or solder touches it: melt that joint and lift the wire clear.

### Step 16.9 · Solder the wires to the contact halves, outside the base's walls

- **Tools:** soldering iron and solder, multimeter
- **Screen:** none
- **Picture:** required (the base's side wall from outside: two wires out through the long opening, soldered to the back of a half; outer pins and middle pins) — `img/U-16.9.png`, not rendered yet
- **Way round:** First lift BL and BR, with their joints, back into the base. Base open side up; the wall with two pins and a hooked arm is on the right. The half whose pins stand firm goes there. The half whose pins spring in when you press them goes on the left. On each half, BL or BR goes to an outer pin, and Return across the two middle pins together. The two pins between stay empty.
- **Warning:** Keep the hot iron away from the printed wall. A half soldered on inside the wall cannot be pushed into its opening.
- **Do:** From inside the base, lead BL and Return out through the left-hand opening, BR and Return through the right-hand one, and solder them on.
- **Check:** A half hangs outside each wall on two wires. The outer and the middle pins of a half do not beep together.
- **If not:** If they beep, look for solder between two pins.

### Step 16.10 · Push each contact half into its opening in the wall

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Way round:** From outside the base, the wires first, the contact pins facing out.
- **Do:** Draw the wires back into the base, and push the half into the opening until its rim meets the step.
- **Check:** The half's face is level with the wall, and it stays in when you tip the base.
- **If not:** If it stands out, a wire is caught behind the rim, or the half belongs in the other wall: the left-hand opening is a little smaller. If it falls out: `OPEN`: whether the halves need a drop of glue → B-006

### Step 16.11 · Tape the plug to the outside of the back wall

- **Parts:** polyimide tape (S-085)
- **Tools:** none
- **Screen:** none
- **Picture:** required (seen from behind: the plug hanging over the back wall, 30 mm to the left of the groove in it) — `img/U-16.11.png`, not rendered yet
- **Way round:** The lead goes up the groove in the back wall, near the right-hand end, along the wall's top 30 mm to the left, and out over it. There the plug is clear of the place where the post will stand. Draw the lead back until its two sleeves lie on the floor close in front of the groove, not in it: about 60 mm of lead then stand over the wall.
- **Do:** 30 mm to the left of the groove, hang the plug out over the back wall and stick it there with one strip of tape.
- **Check:** The plug hangs outside and cannot fall back into the base. Both sleeves lie in front of the groove's front end.
- **If not:** If the plug does not reach over the wall, a sleeve is caught at a tunnel or the lead is caught inside: free it from the front. Do not pull on the plug.

### Step 16.12 · Tape the wires down in the base

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors, steel ruler
- **Screen:** none
- **Picture:** required (the base from above: the lead in its groove, BL and Return straight across the floor in front, their spare in flat loops) — `img/U-16.12.png`, not rendered yet
- **Way round:** The lead's two wires lie side by side in the groove, in the floor and up the back wall; tape goes flat across it wherever it is open. BL and Return go straight across the floor from contact to contact, BR from the sleeves to the contact on the right. What is over of each lies in a flat loop. All of this stays in front of the groove's front end.
- **Warning:** Behind the groove's front end the retriever passes, and one of its shafts turns 1 mm above the floor between the toothed strip and the back wall `[derived from CAD: TM_TIP_Z in lanes/mech/section_check.py]`. No wire may lie there outside the groove.
- **Do:** Lay each wire in its place and stick short strips of tape across it.
- **Check:** Lay the ruler's edge across the taped groove, above all between the toothed strip and the back wall: it touches the floor on both sides.
- **If not:** If the ruler rocks, peel the tape off there, press both wires to the bottom of the groove and tape again.

**Chapter check.** Set the multimeter to beep when its two tips are joined, and touch a plug's pin with a needle held to the tip. One
pin of the plug beeps with the outer pins in the left-hand wall, the other with the outer pins in the right-hand wall. The middle
pins of the two walls beep with each other. A joint that fails is mended now.

## 17. Making a column up on the table: the post and its sensors
<!-- source: ICD-02 section 6 ("Order at a joint frame", "Reed leads and their joints", "At the post's foot"); the same work as chapter 24 of ASSEMBLY.md, except that the strut is not screwed on: it goes on last (ADR-0027 Amendment 4; demo/grow.json, step frame_on) -->

The post and the strut carry both sensors of the column, with the wires L, Link and R from chapter 16. **Do not screw the
strut to the post here**, as was done in the first build: on the machine the post goes on first and the strut after it, in steps
13.3 and 13.4. Until then two thin wires tie them together. Never lift one by the other.

### Step 17.1 · Solder L and Link to the lid's sensor

- **Tools:** soldering iron and solder
- **Screen:** none
- **Picture:** required (the lead's and the wire's bare ends side by side, pointing opposite ways) — `img/U-17.1.png`, not rendered yet
- **Way round:** The sensor with the long leads. L goes on with its stripped end. Either lead takes either wire.
- **Do:** Lay each lead's bare end along the bare end of its wire, and solder the two together.
- **Check:** Each joint is smooth, hardly thicker than the wire, and holds when you pull lightly.
- **If not:** If a joint is a blob or has a spike, melt it again and draw the iron off along the wire. A thick joint does not fit its groove.

### Step 17.2 · Wrap the two joints in tape

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Screen:** none
- **Picture:** none needed
- **Warning:** Use no heat-shrink here. It is thicker than the groove is deep, and the retriever's beam passes just under it.
- **Do:** Around each of the two joints, wrap two turns of tape.
- **Check:** No bare metal shows, and the two joints cannot touch metal to metal.
- **If not:** Peel the tape off and wrap again. Do not add a third turn.

### Step 17.3 · Lead both wires through the post's tunnel

- **Parts:** 1 × joint frame (`bin_frame`, P- not allocated)
- **Tools:** none
- **Screen:** none
- **Picture:** required (the post upside down: the short tunnel between plate and rib, the groove down the post) — `img/U-17.3.png`, not rendered yet
- **Way round:** Hold the post upside down, its foot pointing up. A short tunnel runs under the plate, between plate and rib. The wires go in at the plate's free end, on the side away from the post.
- **Do:** Push the free ends of L and Link through the tunnel, and draw them on toward the post.
- **Check:** Both wires come out at the post. The sensor stays on the other side: it is too thick to go through.
- **If not:** If a wire stops inside, turn it a little as you push, or send the wires through one after the other.

### Step 17.4 · Lay the strut under the post's plate, without its screws

- **Parts:** 1 × strut (`bin_strut`, P- not allocated)
- **Tools:** none
- **Screen:** none
- **Picture:** required (both upside down on the table: strut flat, its ridge in the plate's groove, the post pointing up, the wires along the strut) — `img/U-17.4.png`, not rendered yet
- **Way round:** Both upside down. The strut lies with its flat top on the table and its two tabs pointing up. Its thin end goes under the plate, with its ridge in the plate's groove.
- **Warning:** The post only stands on the strut. Keep a hand near it until step 17.5 is done.
- **Do:** Set the post's plate down on the strut's thin end so the ridge drops into the plate's groove.
- **Check:** Strut and post make one L, and the groove along the strut runs straight on into the tunnel.
- **If not:** If the post rocks, the ridge is beside its groove: slide the strut until it drops in.

### Step 17.5 · Tape the two wires into the strut's groove

- **Parts:** polyimide tape (S-085)
- **Tools:** steel ruler
- **Screen:** none
- **Picture:** required (wires side by side in the groove; tape across it in four places; the leads leaving at the front end) — `img/U-17.5.png`, not rendered yet
- **Way round:** At the strut's front end the leads leave the groove, with 36 mm free between groove and sensor. Put no tape within 20 mm of the front end, or on the plate.
- **Do:** Along the strut, press the two wires side by side into the groove and stick short strips of tape across it.
- **Check:** The ruler's edge, laid along the strut over the groove, touches the strut all the way. The wrapped joints lie in the groove.
- **If not:** If the ruler rocks on a joint, press the joint flat. If it still rocks, unwrap it, melt it flatter and wrap it again: the beam would hit it.

### Step 17.6 · Slide a sleeve of heat-shrink onto Link and onto R

- **Parts:** 3/32 inch heat-shrink (S-080)
- **Tools:** scissors
- **Screen:** none
- **Picture:** none needed
- **Way round:** Link is the shorter of the two wires that came through the tunnel. On R, use the stripped end.
- **Do:** Cut two sleeves 15 mm long, and slide one onto each of the two wires, well away from the bare end.
- **Check:** Link and R each carry one loose sleeve.
- **If not:** After soldering, a sleeve no longer goes on. Count them now.

### Step 17.7 · Solder the back cover's sensor to Link and R

- **Tools:** soldering iron and solder
- **Screen:** none
- **Picture:** required (the frame with its two sensors: Link and L through the tunnel, the back sensor on Link and R) — `img/U-17.7.png`, not rendered yet
- **Way round:** One lead goes to Link, the other to R, at the ends with the sleeves. L stays free.
- **Do:** Lay the sensor's two leads along the bare ends of Link and R, and solder them.
- **Check:** Two sensors hang on the frame, and two long free ends, L and R. L is the longer wire.
- **If not:** If the short Link is the one left free, melt the joint on L and solder Link there instead.

### Step 17.8 · Shrink the two sleeves over the joints

- **Tools:** heat gun
- **Screen:** none
- **Picture:** none needed
- **Warning:** Keep the hot air off the sensor, the tape and the printed frame: the frame goes soft.
- **Do:** Slide each sleeve over its joint and warm it until it grips the wire all round.
- **Check:** No bare metal shows at either end of a sleeve, and it does not slide.
- **If not:** If metal shows, wrap the gap in two turns of tape.

### Step 17.9 · Tape L and R into the post's groove

- **Parts:** polyimide tape (S-085)
- **Tools:** steel ruler
- **Screen:** none
- **Picture:** required (the frame on its side; Link and R leaving the groove to the left, 10 mm below the plate; L and R going down) — `img/U-17.9.png`, not rendered yet
- **Way round:** Lay post and strut together on their sides, the post's groove toward you. 10 mm below the plate, Link and R turn out of the groove to the left: the side where the rib ends level with the plate. Leave 135 mm of both between the groove and the sensor. The last strip of tape goes 80 mm above the post's foot.
- **Do:** Down the post, lay L and R side by side in the groove and stick strips of tape flat across it.
- **Check:** Below the last strip L and R hang free, and both reach past the post's foot. A light pull on L slides it under the tape: the strut needs that room in chapter 13.
- **If not:** If a wire does not slide, the tape is pressed down onto it. Lift the tape and lay it flat across the edges of the groove.

### Step 17.10 · Cut L and R 60 mm above the post's foot

- **Tools:** scissors, steel ruler, wire stripper
- **Screen:** none
- **Picture:** none needed
- **Way round:** Lay both wires straight down the groove first, without pulling at the sensors. They were cut long on purpose.
- **Do:** 60 mm above the post's foot, cut L and R off level and strip 5 mm of each.
- **Check:** Both bare ends lie side by side in the groove, 60 mm above the foot.
- **If not:** If a wire is too short to reach the mark, it is caught further up: look at the bend under the plate and at the sensor's 135 mm.

### Step 17.11 · Solder the socket to L and R

- **Tools:** soldering iron and solder
- **Screen:** none
- **Picture:** required (the post's lower end: two joints side by side in the groove, the socket hanging below the foot) — `img/U-17.11.png`, not rendered yet
- **Way round:** The short piece of the plug lead from step 16.2. Lift the two bare ends out of the groove and work beside the post. Either wire takes either L or R. The socket points down.
- **Warning:** Keep the iron off the printed post: it melts.
- **Do:** Lay the short lead's two bare ends along the bare ends of L and R, and solder them.
- **Check:** Each joint is smooth and hardly thicker than the wire. The socket hangs about 40 mm below the post's foot.
- **If not:** A thick joint does not fit the groove: melt it again and draw the iron off along the wire.

### Step 17.12 · Wrap the two joints and tape them into the groove

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors, steel ruler
- **Screen:** none
- **Picture:** none needed
- **Warning:** Use no heat-shrink here. It is thicker than the groove is deep, and the retriever's mast passes just in front of the post.
- **Do:** With two turns of tape round each joint, lay both joints in the groove and stick one strip flat across them.
- **Check:** No bare metal shows. The ruler's edge, laid along the post over the groove, touches the post all the way. A light pull on L still slides it.
- **If not:** If the ruler rocks on a joint, unwrap it, melt it flatter and wrap it again.

**Chapter check.** Set the multimeter to beep. Push a needle into each of the socket's two holes and hold the tips on the needles: it
is silent. Lay one cover magnet (S-041) flat against each of the two sensors, over one half of the sensor and not over its
middle: it beeps. Take either magnet away: it stops. If it stays silent, a joint or a sensor is broken. If it beeps with no magnet, two joints
touch.

## 18. Making a column up on the table: the rails, the magnets and the covers
<!-- source: ADR-0027 sections 2 and 3; ASSEMBLY.md chapters 8, 19 and 25 (the same work, for the first build); demo/cad_positions.json unit "addon-1" (all places); ADR-0018 "Magnet pairs, not magnet on steel"; cad/parts/bin_shell.py build_keeper(), LID_MAG_X, LID_SENSE_DEEP, BACK_SENSE_X -->

Four pairs of magnets hold the column's lid and back cover: one of each pair sits in a small printed **keeper** in the top guide
rail, the other in the cover. A pair only pulls if the two face the right way, so you mark every magnet with a dot first. The
two magnets left over work the sensors, one in each cover.

Press each joint for 30 seconds and leave it alone for ten minutes; the glue is at full strength the next day
`[verified: https://datasheets.tdx.henkel.com/LOCTITE-Super-Glue-Gel-en_US.pdf, 2027-01-01]`.

### Step 18.1 · Glue a window pane into each of the two bins

- **Parts:** 2 × bin (`bin_shell`, P- not allocated), 2 × window pane (`bin_window`, P- not allocated), instant adhesive gel (S-073)
- **Tools:** none
- **Screen:** none
- **Picture:** required (the bin on its back; the narrow ledge round the window with eight small dots, none beside a view slot; the pane above it) — `img/U-18.1.png`, not rendered yet
- **Way round:** Lay the bin on its back, window up. The pane goes in from outside, either face up, onto the narrow ledge that runs round the window. Spread the dots evenly, none beside one of the slots behind the window.
- **Warning:** Use dots and not a bead: too much glue leaves a white haze on the pane. Leave the bin lying open until the glue is hard. Never wipe the pane with acetone.
- **Do:** Onto eight small dots of glue on the window's ledge, lay the pane and press it down for 30 seconds.
- **Check:** The pane lies level with the bin's front or a hair below it, all the way round. After ten minutes, a light push from behind, through a slot, does not move it.
- **If not:** If the pane stands out, look for strings of plastic on the ledge or the pane's edge. If it comes loose, scrape the old glue off and glue it again. `[assumed: the glue's maker names neither of the two plastics; settled by the first build]`

### Step 18.2 · Cut two rail pieces 216 mm long

- **Parts:** 432 mm of aluminium rail (S-023)
- **Tools:** hacksaw, mitre box, flat file, steel ruler
- **Screen:** none
- **Picture:** none needed
- **Do:** In the mitre box, cut two pieces of 216 mm from the rail, and file the burr off every end.
- **Check:** Both pieces are as long as the base is wide, from side wall to side wall, and stand upright on either end.
- **If not:** A piece more than 1.5 mm too long is cut again; one that much too short is replaced `[derived: ADR-0027 section 2]`.

### Step 18.3 · Press the track rail piece into the base

- **Tools:** none
- **Screen:** none
- **Picture:** required (the rail over the base's saddles, its right end on the saddle that stands out past the wall) — `img/U-18.3.png`, not rendered yet
- **Way round:** Base open side up, its two pins at the right. The rail lies along the open channel at the back. At the right a saddle stands 12 mm out past the wall: the rail does not cover that part.
- **Warning:** The base's wires must not lie under the rail.
- **Do:** Press the rail straight down onto the base's saddles until it snaps in, its ends level with the two side walls.
- **Check:** The rail lies on every saddle and does not lift out. At the right the saddle still stands out past the rail's end.
- **If not:** If a snap will not go in, lift the rail out and clear strings of plastic from round its two legs. If the rail sits to one side, push it along until both ends are level.

### Step 18.4 · Mark the same face of eight magnets with a dot

- **Parts:** 8 × magnet of 6 × 3 mm (S-041)
- **Tools:** felt pen
- **Screen:** none
- **Picture:** required (the magnets in one stack, the top one marked and slid off sideways) — `img/U-18.4.png`, not rendered yet
- **Way round:** Leave the magnets in one stack and never turn the stack over.
- **Warning:** Keep loose magnets away from children and from each other: they jump together and pinch, and are dangerous if swallowed.
- **Do:** Put a dot on the top face of the stack and slide that magnet off sideways, eight times.
- **Check:** Eight magnets lie apart, dots up. Any two pull together when a dotted face meets a face without a dot.
- **If not:** If two such faces push apart, one dot is on the wrong face: wipe it off and mark the other side.

### Step 18.5 · Glue a magnet into each of the four keepers, dot showing

- **Parts:** 4 × rail keeper (`bin_keeper`, P- not allocated), instant adhesive gel (S-073)
- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Do:** Into each keeper's round hole, press a marked magnet onto one drop of glue, its dot facing out.
- **Check:** Every keeper shows a dot, and no magnet stands out of its hole.
- **If not:** If a dot is hidden, draw the magnet out with another one before the glue sets, and turn it over.

### Step 18.6 · Slide two keepers into each of two slots of the top guide rail

- **Parts:** 1 × top guide rail piece of 216 mm (S-023)
- **Tools:** steel ruler
- **Screen:** none
- **Picture:** required (two neighbouring slots, one facing up and one facing back, two keepers in each, dots facing out) — `img/U-18.6.png`, not rendered yet
- **Way round:** Dots facing out of the slots. Choose which end of the rail is left. One slot faces up; the other is the one that faces the back when that end is at your left.
- **Do:** From the left end, slide two keepers into the slot that faces up and two into the slot that faces back.
- **Check:** From the left end to the middle of each keeper: 22 and 194 mm in the upper slot, 36 and 180 mm in the back one `[derived from CAD: demo/cad_positions.json, "keeper_top20" to "keeper_back21"]`.
- **If not:** A keeper that will not slide is turned the wrong way in the slot. Slide it out and turn it over.

### Step 18.7 · Glue the four keepers where they stand

- **Parts:** instant adhesive gel (S-073)
- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Do:** At each keeper, put one drop of glue where the keeper meets the inside of the slot's lip.
- **Check:** Once the glue has set, no keeper moves when you push it along the slot with a finger.
- **If not:** Slide a loose one back to its distance and glue it again.

### Step 18.8 · Press the post onto the rail's right end

- **Tools:** steel ruler
- **Screen:** none
- **Picture:** required (rail along the table edge, the post hanging down behind it, half its rib past the rail's right end) — `img/U-18.8.png`, not rendered yet
- **Way round:** Rail along the table's back edge, upper keepers up, back keepers facing off the table, left end at your left. The post hangs down behind the edge, with the back cover's sensor to its left.
- **Warning:** The strut hangs from the post by two thin wires. Lay it on the table in front of the rail first.
- **Do:** At 206 mm from the rail's left end, press the post's rib down into the upper slot until it clicks.
- **Check:** The distance is to the post's left edge `[derived from CAD: demo/cad_positions.json, "frame2" and "top_guide_rail_2"]`. Half of the rib stands past the rail's end. Lift the post: the rail comes with it.
- **If not:** If it does not click, look for strings of plastic in the slot or on the rib. If a wire is pinched, pull the post off and lead the wire out to the left first.

### Step 18.9 · Glue the back cover's sensor into the reed clip

- **Parts:** 1 × reed clip (`bin_reed_holder`, P- not allocated), instant adhesive gel (S-073)
- **Tools:** none
- **Screen:** none
- **Picture:** required (the tunnel's open end between the two arms; the wires trailing out) — `img/U-18.9.png`, not rendered yet
- **Way round:** The tunnel is open at one end only. The sensor goes in with its bare end first, its wires last, until it stops. The drop goes where the sensor's wire end meets the plastic.
- **Warning:** Glue on an arm stops it from bending, and the clip will not go into the rail. Wipe off any that runs.
- **Do:** At the clip's open end, slide the sensor between the two arms into the tunnel and fix it with one small drop of glue.
- **Check:** Only the two leads come out of the tunnel. Once the glue has set, a light pull on the wires does not move the sensor, and both arms still bend.
- **If not:** If it stops short, look for strings of plastic in the tunnel. Do not force it: the sensor has glass inside. If it moves, push it back in and glue it again. If an arm is stuck, cut the glue away.

### Step 18.10 · Press the clip into the rail's back slot

- **Tools:** steel ruler
- **Screen:** none
- **Picture:** required (the clip half way between two keepers; ears out, wires toward the post) — `img/U-18.10.png`, not rendered yet
- **Way round:** Ears facing out of the slot, wires leaving to the right, toward the post.
- **Do:** Half way between the two keepers, press the clip straight into the back slot until both ends click.
- **Check:** From the rail's left end to the clip's left end: 90 mm, within 1.5 mm `[derived from CAD: demo/cad_positions.json, "reed_holder2"; finding T-0308]`. A light pull does not bring it out.
- **If not:** At the wrong place, slide it along the slot. To take it out, pinch the ears at one end and lift that end, and do the same at the other.

### Step 18.11 · Tape the clip's two wires into the slot

- **Parts:** polyimide tape (S-085)
- **Tools:** none
- **Screen:** none
- **Picture:** required (two wires side by side in the slot's mouth, past the keeper, to the post; the spare length folded beside the clip) — `img/U-18.11.png`, not rendered yet
- **Way round:** Fold the spare length, about 30 mm, into the slot between the clip and the keeper, with the two sleeves. Put no tape over the keeper: the back cover rests on the rail there.
- **Do:** From the clip to the post, lay the two wires side by side in the mouth of the slot and tape them there.
- **Check:** No wire or sleeve stands out past the rail's back face. Both wires pass flat in front of the keeper.
- **If not:** If the wires stand out at the keeper, they are crossed or a sleeve lies on it: lay them flat and pull the spare length back toward the clip.

### Step 18.12 · Glue three magnets into the lid and three into the back cover

- **Parts:** 1 × lid (`bin_lid`, P- not allocated), 1 × back cover (`bin_back`, P- not allocated), 2 × magnet without a dot (S-041), instant adhesive gel (S-073)
- **Tools:** none
- **Screen:** none
- **Picture:** required (the lid's underside: two holes at the back, one near the front right corner; the back cover's inside: three bosses at the top) — `img/U-18.12.png`, not rendered yet
- **Way round:** The four marked magnets go in with their **dot first**, so it cannot be seen afterwards: two at the lid's back edge, two in the outer bosses of the back cover. The two without a dot go either way round into the third hole of each: near the lid's front edge, and in the boss between the other two.
- **Do:** Press each magnet onto one drop of glue, down to the bottom of its hole.
- **Check:** No dot shows, and nothing stands out of a hole. After ten minutes, held a finger's width from the rail's keepers, the lid and the back cover are each pulled, not pushed.
- **If not:** A cover that is pushed away has a magnet the wrong way round: break that one out with a knife's tip and glue in another. A dot that shows before the glue sets: draw the magnet out with another one and turn it over.

**Chapter check.** On the table lie the base with its rail and its plug, two bins, three clips, the rail with its post and the strut tied to it, the lid and
the back cover, and two screws M2 × 5 (F-007). Lay the lid and the back cover against the rail in their places, with the multimeter on
the socket as in chapter 17 and a magnet on the lid's sensor: it beeps while the back cover is on, and stops when you tip it off.
From now on this lid and this back cover belong to this column: another column's magnets may face the other way and push them off.

## 19. Opening column 2: the power, the covers and the struts
<!-- source: lanes/elec/findings/T-0300.md ("What opening column 2 takes"); ICD-02 section 7 (what a person reaches); chapter 14's steps; the pieces' ways out, with the rail and the posts left standing: lanes/docs/findings/T-0462.md; the retriever by hand: chapter 8, "The retriever stands half out of the lift tower" -->

**You almost never need this.** The control board, the small computer that runs the motors, lies in the base under column 2,
and no hand reaches it with the machine closed. Open the column only when chapter 8 sends you here because a cable at that board may be loose, or
when the setup guide says that the board needs a new file. Try everything chapter 8 says first.

Column 2 is the second from the lift tower. This is not chapter 14: the column stays in the wall. Only its two covers, two struts, three clips
and two bins come off. **The end cap stays on, the plug at the post's foot stays joined, the post and the top guide rail stay
standing**, and nothing is unscrewed but four small screws. It is the same work whether the machine has two, three or four columns.

You need: 1.5 mm hex key, scissors, felt pen, the assembly prop (`bin_prop`, P-011), polyimide tape (S-085), and a table
beside the machine with room for two bins. **Both plugs are out the whole time.** Pull the machine forward, or turn it, until you reach its back too.

**The cards stay in their bins.** You lift each bin with its cards in it, so carry it level and set it down level. Column 2
cannot be emptied first: a machine whose control board does not answer moves no card.

> OPEN: every fit here is as drawn; nothing has been printed, so nobody has opened a column yet → B-005, B-006

### Step 19.1 · Pull both plugs

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Warning:** A card on the cup drops when the power goes. If you see it later, take it out and keep it until step 21.12.
- **Do:** Unplug the 24 V adapter and the Pi's USB-C supply from the wall.
- **Check:** Every light and the screen are dark, and nothing hums.
- **If not:** Look for a plug still in the wall: the machine has two.

### Step 19.2 · Lift off the back cover behind column 2

- **Tools:** none
- **Screen:** none
- **Picture:** required (from behind: which back cover is column 2's, counted from the lift tower) — `img/U-19.2.png`, not rendered yet
- **Way round:** From behind, the lift tower is at your right, and column 2 is the second cover from it. Leave its lid on for now.
- **Do:** Behind column 2, tip the back cover off by its top and set it aside.
- **Check:** You see the backs of two bins, one above the other, and the trough along the bottom.
- **If not:** If it does not come, lift it a little first: its top edge sits under the lid's lip.

### Step 19.3 · Slide the retriever out of column 2

- **Tools:** none
- **Screen:** none
- **Picture:** required (from behind: the post, the threaded rod beside it, the arm over a bin; which way it slides) — `img/U-19.3.png`, not rendered yet
- **Way round:** The post is the upright bar, the arm reaches forward from it, and the rod is the threaded rod beside it on the lift tower's side. First turn the rod between two fingers, whichever way lifts the arm, until the arm touches what is above it. Turn it back about a quarter turn.
- **Warning:** Never slide the post before the arm is up: the cup may be down in a pocket. Do not push it into the lift tower.
- **Do:** From behind, slide the post gently toward the lift tower until it stands at least 12 cm past the edge of column 2.
- **Check:** Behind column 2 you see no post, no rod and no arm. The cable chain along the bottom stays: it always lies there.
- **If not:** If no part of the retriever stands behind column 2, skip this step and leave it where it is. If it does not move, do not force it: look for a card or a cable at the post's foot. `OPEN`: whether a hand turns the rod from behind as easily as this says → `docs` (reading 2.1 of B-007)

### Step 19.4 · Lift off the lid over column 2

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Warning:** Leave every other lid on until both struts are screwed down again (step 21.7). With the struts off, those lids are what holds the top guide rail, column 1's most of all.
- **Do:** Over column 2, lift the lid straight up off its magnets and set it aside.
- **Check:** You see the pockets of the upper bin, and a lid or the end cap's lid still lies on either side of the opening.
- **If not:** If it holds at the back, lift the front edge a little and then the whole lid.

### Step 19.5 · Lift the lid's sensor out of its pocket

- **Tools:** none
- **Screen:** none
- **Picture:** required (the small pocket on top of the upper bin's front wall, near its right-hand end; the wires to the strut) — `img/U-19.5.png`, not rendered yet
- **Do:** On top of column 2's front wall, near its right-hand end, lift the sensor out by its two wires.
- **Check:** The sensor hangs free from the front of the right-hand strut.
- **If not:** If it is stuck, push it up from its bare end with a fingernail. Do not use a tool: it has glass inside. If it was glued in, `OPEN`: how to free it without breaking it → `docs` (after the first build)

### Step 19.6 · Turn out the four screws of the struts beside column 2

- **Tools:** 1.5 mm hex key
- **Screen:** none
- **Picture:** required (the two struts, one at each side of the open column; their screws on top, near the back) — `img/U-19.6.png`, not rendered yet
- **Do:** On top of the machine, turn out the two screws of each strut beside column 2, left and right.
- **Check:** Four screws are in your hand. Both struts lift a little when you push them up from their front ends.
- **If not:** If a strut does not move, look for a screw that is still in its thread.

### Step 19.7 · Lay each strut on the lid beside it

- **Tools:** none
- **Screen:** none
- **Picture:** required (left strut on column 1's lid, right strut on the lid at its right; both posts left standing) — `img/U-19.7.png`, not rendered yet
- **Way round:** **Not as in chapter 14:** the right-hand strut stays on the machine too. The left one goes left, onto column 1's lid. The right one goes right, onto the lid of column 3 or of the end cap.
- **Warning:** Two thin wires stay on each strut. Move it no further than the lid beside it, and do not pull on them.
- **Do:** Lift each strut straight up about 12 mm, move it about 24 mm away from column 2, and set it down.
- **Check:** Both struts lie on lids by themselves, and nothing reaches over column 2 any more `[derived from CAD: finding T-0462; the wires are not drawn there]`.
- **If not:** If a post comes up with its strut, a screw is still in: put the strut back and do step 19.6 again.

### Step 19.8 · Tape both posts to the lids beside them

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Screen:** none
- **Picture:** required (behind each strut's place, a strip from the plate on top of the post to the lid beside it) — `img/U-19.8.png`, not rendered yet
- **Way round:** The strip runs left to right, close to the back edge of the lid, behind the strut that lies there.
- **Warning:** The lids beside column 2 hold the rail; the tape only steadies the posts. The rail may lean forward by 1 to 2 mm, which leaves the bins room `[derived from assumed: lanes/mech/rail_open.py; settled by B-006]`. Do not lean on it or hold on to it.
- **Do:** At each side of column 2, stick a strip of tape from the plate on the post to the lid beside it.
- **Check:** The rail runs level behind the bins and does not touch them, and it stays there when you let go.
- **If not:** If it leans further, the lid beside it is not seated: press it down at the front, push the rail back and use a second strip.

**Chapter check.** Column 2 is open at the top and at the back. Every other cover is on, the end cap is on, both posts and the
rail stand, and both plugs lie out of the wall.

## 20. Opening column 2: the bins and the control board
<!-- source: as chapter 19; the board, its plugs and the USB cable: ASSEMBLY.md chapters 4, 9 and 10; ICD-02 sections 7 and 8 -->

### Step 20.1 · Slide the prop in under the upper bin

- **Parts:** 1 × assembly prop (`bin_prop`, P-011)
- **Tools:** none
- **Screen:** none
- **Picture:** required (from behind, under the top guide rail: the prop going in on the pocket walls) — `img/U-20.1.png`, not rendered yet
- **Way round:** Wide foot down, running left to right. It goes in under the top guide rail, which was not there in chapter 14.
- **Do:** From behind, slide the prop onto the pocket walls of column 2's bottom bin, over the rear row, in the middle.
- **Check:** The prop stands under the back of the upper bin with almost no room above it.
- **If not:** If it will not go in, press the upper bin's back edge up a little with the other hand.

### Step 20.2 · Pull the three clips out of the front

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Warning:** Without its clips the upper bin only stands. Keep a hand near it until step 20.3 is done.
- **Do:** At the joint between column 2's two bins, pull each of the three clips out toward you.
- **Check:** Three clips are out, and the upper bin rests on the prop.
- **If not:** `OPEN`: how a clip that a fingernail does not move is pulled out without marking the front → B-005 (its step 22 uses pliers)

### Step 20.3 · Lift the upper bin out with its cards in it

- **Tools:** felt pen
- **Screen:** none
- **Picture:** required (both hands under the bin's ends; straight up between its neighbours) — `img/U-20.3.png`, not rendered yet
- **Way round:** First write "top" on a strip of tape and stick it on the bin's back. The two bins look alike, and the machine knows each card by the bin it is in.
- **Warning:** Keep the bin level: tipped, its cards slide out of their pockets. Do not catch the rail behind it: an upward pull of about 300 g lifts it and its posts `[derived from assumed: lanes/mech/rail_open.py; settled by the first build]`.
- **Do:** With a hand at each end, lift column 2's upper bin straight up and set it down level on the table.
- **Check:** The bin stands level, every card lies in its pocket, and the rail and both posts stand as before.
- **If not:** If the bin catches at an edge, a strut is still in its slot (step 19.7). If a card slides out, put it back only if you saw which pocket it left. Keep any other card for the feed tray, and see "If cards moved" below.

### Step 20.4 · Lift out the prop and the bottom bin with its cards

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Warning:** As in step 20.3: keep it level.
- **Do:** Take the prop off, and lift the bottom bin straight up and set it down level beside the other.
- **Check:** The base of column 2 lies open. The control board lies in its front half, with cables plugged into it.
- **If not:** If the bin holds at its front, lift the front edge first: two short tongues of the base sit in grooves under it.

### Step 20.5 · Press the USB plug home in the control board and tape it

- **Parts:** polyimide tape (S-085)
- **Tools:** scissors
- **Screen:** none
- **Picture:** required (the small USB socket on the board, the plug in it, the strip of tape from the plug to the socket's metal case) — `img/U-20.5.png`, not rendered yet
- **Way round:** The cable comes through the window high in the wall between the bases of columns 1 and 2. A strip of tape holds its small plug: peel it off first. The new strip lies along the cable, half on the plug, half on the socket's metal case.
- **Warning:** Touch something metal that is earthed first, such as a radiator. Do not press on the board itself.
- **Do:** At the control board, push the small USB plug into its socket until it stops, and tape it there.
- **Check:** Pull gently at the cable beside the plug: the plug does not move in its socket.
- **If not:** If the tape lifts, wipe the plug and the socket's case dry and use a longer strip. If the plug was firm before you touched it, the fault may be elsewhere: see "What else you can reach" below.

**Chapter check.** Two bins with their cards stand level on the table, one marked "top". The USB plug sits firm under its tape, and no tool or
card lies in the open base.

### What else you can reach
<!-- source: ICD-02 section 7's table and section 8 (what goes into which socket); ASSEMBLY.md chapters 6 and 9 -->

| What | Where | What you can do |
| --- | --- | --- |
| The other plugs on the control board | Along the board's edges, each cable with its label | Press each one down by its housing. Pull none out: with the labels hidden in the bundle, two plugs are easily swapped |
| The board's screw terminals | At the board's edges | Pull lightly at each wire. A loose one goes back into the terminal it came from |
| The board's own microSD slot | On the board's edge | Used only to give the board a new file, as the setup guide says after its step "Pull both plugs". Leave it empty otherwise |

The **other end of the USB cable**, at the Pi, is under column 1 and not in reach from here.

> OPEN: how column 1 is opened. The camera's cable, the lights and the wires of the three trays run through it, so more has to come apart than here → `docs` (proposed in finding T-0462)

## 21. Closing column 2
<!-- source: chapters 12 and 13's steps for the bins, the prop, the clips, the struts and the covers; software/service/STATE_MACHINE.md section 7 (what the service does at its start: HOME, the count, the card it was moving) -->

You put back what you took off, in the opposite order. Leave both plugs out until step 21.11.

### Step 21.1 · Lower the bottom bin onto the base

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Way round:** The bin **without** the mark "top". Pockets up, window to the front, level all the way.
- **Warning:** Look into the base first: no cable may lie on top of a wall, where the bin would pinch it.
- **Do:** Between its neighbours, lower the bottom bin so the grooves under its front wall drop over the base's two tongues.
- **Check:** The bin's front is flush with its neighbours', and it does not slide or rock.
- **If not:** Lift it and set it down again a little further back or forward. If it rocks, look for a cable under it.

### Step 21.2 · Stand the prop on the bottom bin

- **Parts:** 1 × assembly prop (`bin_prop`, P-011)
- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Way round:** Wide foot down, running left to right, the tall web upright.
- **Do:** On the bottom bin, stand the prop on the walls of the rear row of pockets, in the middle.
- **Check:** The prop stands by itself and does not rock. Its foot rests on pocket walls, not down inside a pocket.
- **If not:** Move it along until the foot spans the walls between two pockets.

### Step 21.3 · Set the upper bin on the prop and the bin below

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Way round:** The bin marked "top". Pockets up, window to the front.
- **Warning:** The prop holds the bin from below only. Keep a hand near it until step 21.4 is done.
- **Do:** Between its neighbours, lower the upper bin so the grooves under its front wall drop over the two tongues below.
- **Check:** The two fronts are flush, the bin does not slide left or right, and it rests on the prop without rocking.
- **If not:** Lift it and set it down again until the grooves find the tongues. If it stops high at an edge, a strut reaches over its place (step 19.7).

### Step 21.4 · Push the three clips into the joint between the bins

- **Parts:** 3 × clip (`bin_clip`, P- not allocated) from step 20.2
- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Way round:** Narrow end first.
- **Do:** Where the two bins meet at the front, push a clip by thumb into each of the three slots until it stops.
- **Check:** Each clip stops a little inside the front face.
- **If not:** A clip that stands proud is in narrow end last. Pull it out with a fingernail and turn it round.

### Step 21.5 · Pull the prop out through the back

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Do:** From behind, slide the prop backward off the pocket walls and out under the top guide rail.
- **Check:** The upper bin stays level with nothing under its back.
- **If not:** If the prop is held tight, a clip is not fully in: push all three again (step 21.4).

### Step 21.6 · Put both struts back in their places

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Way round:** First peel the tape of step 19.8 off both posts. Tabs down at the front, the two screw holes at the back.
- **Do:** Lift each strut, move it back over its seam, and lower it until it lies flat on its post and the bins.
- **Check:** Each strut lies level with the lid beside it, and its tab is in the slot of column 2's upper bin.
- **If not:** If it stands high at the front, a tab is beside its slot. If it stands high at the back, look for a wire under it, or push the post back until the two meet.

### Step 21.7 · Tighten the four screws of the struts

- **Parts:** 4 × socket head screw M2 × 5 (F-007) from step 19.6
- **Tools:** 1.5 mm hex key
- **Screen:** none
- **Picture:** none needed
- **Warning:** Do not leave any out, even though the struts look held. A loose strut lets the top guide rail shift, and the machine misreads its pockets.
- **Do:** At the back of each strut, turn both screws in until their heads touch it.
- **Check:** All four heads are down, and neither strut lifts or rattles when you push it from below.
- **If not:** The thread is cut in plastic: if a screw turns without tightening, `OPEN`: what to do with a worn thread → B-006

### Step 21.8 · Lay the lid's sensor back in its pocket

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Way round:** Lying flat, its wires toward the right-hand strut. No glue.
- **Do:** On top of column 2's front wall, lay the sensor in the small pocket near the right-hand end.
- **Check:** A finger drawn across the wall feels nothing standing out.
- **If not:** If a wire stands out, lay it in the groove that runs from the pocket to the strut.

### Step 21.9 · Lower the lid onto column 2

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Way round:** Rib underneath, at the back.
- **Do:** Between the two struts, lower the lid straight down so its rib drops into the slot on top of the rail.
- **Check:** The lid lies flat, level with its neighbours.
- **If not:** A lid that rocks has its rib outside the slot, or the sensor of step 21.8 under it. Lift it straight up and look.

### Step 21.10 · Stand the back cover behind column 2

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Way round:** Bosses at the top, facing the machine. Leave the retriever where it stands: the machine fetches it by itself.
- **Do:** Behind column 2, set the cover's foot on the base's two rear tongues and tip its top in against the rail.
- **Check:** The magnets pull the cover's head onto the rail, and its top edge sits under the lid's rear lip.
- **If not:** A cover that will not close has its foot off the tongues: tip it back, reseat the foot and close it again.

### Step 21.11 · Plug in the 24 V adapter and the Pi's supply

- **Tools:** none
- **Screen:** none
- **Picture:** none needed
- **Warning:** The machine moves by itself once the Pi has started. Count the four screws, the prop and your tools first, and keep your hands out.
- **Do:** Plug the 24 V adapter into the wall first, and the Pi's USB-C supply after it.
- **Check:** The machine's screen lights up.
- **If not:** Check that both plugs sit firm at the wall and at the left end of the lift tower.

### Step 21.12 · Wait until the machine answers

- **Screen:** Home
- **Picture:** none needed
- **Do:** Leave the machine alone until the word at the top right of the app is **Idle** or **Needs you**.
- **Check:** The retriever has found home and run along the wall to count the columns. If a card was being moved when it stopped, the machine has looked for it, and may ask you about it under **Needs attention**. Answer that.
- **If not:** If the word stays **Starting**, a cover, a column joint or the end cap is open: press each cover down. If that changes nothing, see "Every cover is on, and the app still says one is open" in chapter 8. If it is **Stopped**, the prompt under **Needs attention** says why (chapter 8). If the machine says again that its controller does not answer, the fault is not the plug you taped: go to "If the controller still does not answer" below.

**Chapter check.** Home shows as many columns as before, and nothing waits under **Needs attention**.

### Calibrate before the machine moves more cards
<!-- source: SETUP.md chapter 7, "When to calibrate again" (after a bin was taken off); ICD-03 section 6 b -->

The two bins and the top guide rail do not stand again exactly where they stood, and the machine does not notice that by itself. **Run a full
calibration, steps 10.2 to 10.4, before you start any other job.** The cards stay in their pockets.

### If cards moved
<!-- source: chapter 8, "A cover was lifted during a job" and "A pocket the machine no longer trusts"; software/app/web/app.js, wall() (the button's words) -->

With its power off the machine saw nothing of what you did, so it asks nothing about the cards in column 2. If a card slid out of a pocket,
or two pockets' cards got mixed, tell it: open **More** › **Wall map and pockets**, tap each pocket that may have changed, and tap
**I disturbed this pocket: stop trusting it**. Then choose **Check it** under **Needs attention**. A card you kept in your hand
goes on the feed tray once no pocket is in doubt.

If the two bins were swapped, open the column again and change them back. Felt by touch, one bin's cards are like the other's: the machine may not notice.

### If the controller still does not answer
<!-- source: SETUP.md chapter 4 (what the firmware says of itself); ICD-02 section 7 (the cable's other end) -->

Look at what the control board says of itself: chapter 4 of the setup guide, its first four steps. They need a computer and the login to the
Pi, and nothing is opened for them. The one plug you have not reached is the USB cable's other end, at the Pi, under column 1.

> OPEN: what to do when the cable is sound and the board still does not answer → `docs`, `fw` (after the first build)

## Words used in this manual
<!-- source: STYLE.md "Words"; docs/ARCHITECTURE.md section 1 -->

> OPEN: the word list, gathered once the chapters are written → `docs`
