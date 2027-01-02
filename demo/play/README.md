# The playground: use the machine

`demo/dist/play/` (https://tylergauntlett.github.io/magic-slot/play/ once `main` is published), beside the walk-through.
The walk-through replays one session. Here nothing is replayed: you pick cards, pull the feed tray, set them on it,
push it in, and work the app, and the machine does what its software decides (ADR-0030).

## What runs

| Part of the page | What it is | Where it comes from |
| --- | --- | --- |
| The machine | The service on the twin, with the simulated camera and the recognition, in Python in a worker (Pyodide) | `software/service`, `simulation/twin`, `simulation/camera`, `software/recognition/recog.py`, unchanged, packed by `bundle.py` into `machine.zip`; `vm.py` stands where `serve.py` stands on the Pi |
| The picture | The walk-through's own, given frames as the twin takes commands | `demo/template.html`, `play.js` |
| The app, in the phone | The pages the Pi serves | `software/app/web`; its requests go to the service in the worker |
| The screen on the tower | The app's Home, drawn from `GET /status` | as in the walk-through (T-0145) |
| You | Trays, cards, a lid, a stuck or dropped card; a column going on or coming off; the plug; arranging what goes wrong next, or how often | `vm.py` `person()`: the twin's `pull_tray`, `push_tray`, `load`, `open_cover`, `clear_jam`, `add_column`, `remove_column`, `power_loss`, `force_next`, its fault rates |
| The cards | Real printings: every printing of the three decklists' 216 names (2,970; basic lands from the decks' own sets only), with set and collector number. Their pictures are not here: the visitor's browser loads each from Scryfall when the card is picked | `cards.py`, from the published index (release `index-20261204`, built by `software/recognition/full_index.py` from Scryfall's bulk file); names from `software/planner_sim/decks` |

## Which machine

The page asks when it opens, while Python loads; `?start=new`, `?start=starter`, `?start=800` or `?start=2000` answers beforehand, and "More you can
do" has the links to switch to another.

- **A new machine**: empty, its camera not calibrated. "A first session" below starts here.
- **A new machine, one column smaller** (T-0440): the starter, two columns wide, which you can add the third column to. The picture is
  drawn three columns wide (cad's manifest), so a wall that has three already cannot grow here until one has come off, though a real one takes four.
- **800 cards**, **2,000 cards** (T-0437): a wall that already holds a collection, so that pulling a deck means digging. Every card of
  the three decklists is in both; the camera is calibrated. Go straight to step 4.

`filled.py` makes the filled ones when the page is built, by the service's own jobs on the twin: the tray loaded by the hundred and
"Start adding", 11 hours of the machine's time for 2,000 cards. `filled/<key>.zip` is what the plug would leave (`VM.saved`): the
catalog file, the camera's calibration, the cards in the pockets and the firmware's saved variables. The page puts it back
(`VM.restore`) before the service starts, which then starts as after a restart. A build reads one photograph a printing, from pictures
it draws itself, so every card in a filled machine is read exactly.

**The machine is kept in the browser (T-0439).** Close the page and the next visit starts on the same machine, with nothing asked.
What is kept is what a power cut would leave at that moment: every card where it lies, trays and lid as they stand, the catalog as
last committed, the camera's calibration (`VM.kept` in `vm.py`; IndexedDB, about 1.2 MB, in `worker.mjs`). Closed with a card in the
air, it comes back as after a power cut: the service looks for the card by its journal or asks you to. "Start over", at the bottom of
the left panel, gives a new machine; so does any `?start=` in the address, which goes before the one kept and replaces it. Cards in
your hand are not kept (the binder never runs out). Of two tabs only the first is kept, and the second says so, as does a browser
that gives no storage.

## A first session

1. Pick five or more cards, pull the feed tray out, set them on it, push it in.
2. In the app: Add, then **Calibrate the camera**. A new machine has to do this once; the five cards come back on the
   retrieved tray. Pull it out, take them, push it in, pick them up, and feed them again.
3. Add, **Start adding**. Watch each card go to the photo station and to a pocket.
4. Search a name, **Add to pull list**, Retrieve, **Start**. Or paste a decklist: `software/planner_sim/decks/*.txt`
   are three whole decks of these cards. Review lists the cards filed by name alone.
   The binder shows one printing a name (the decks' own); type a name, or a set and number (`clb 8`), for the others.
   "Paste a decklist" takes a deck of your own (Moxfield's export, or one card a line; T-0438): the service's own reader
   (`software/service/decklist.py`) reads it, a set and number picks that printing if the binder has it, and the lines that
   name no card here are listed and stay in the box. More cards than a tray takes go down a trayful at a time.
5. Pull the retrieved tray out and take the cards. The app lists them as out; feed them again to return them.

Things to try: **Stop now** while a card is in the air (it drops; the app asks you to look for it), a tray pulled in
mid-job, a lid lifted, a pick that misses or takes two cards ("More you can do").

**Add a column** (T-0440). Start with "A new machine, one column smaller". In the app: More, Columns, **Add a column**: the retriever
drives into the tower and waits. Then the six steps in the left panel, in the order and words of `demo/grow.json`, which also holds the way
each piece takes in the picture. With the end cap back on, the machine homes, counts three columns, and calibrates and checks the new one.

**Take a column off** (T-0501), on any machine that has three. In the app: More, Columns, **Empty a column**: its cards move to other pockets, the
retriever parks, and the left panel offers the end cap. Then the same six steps backward (`BACK` in `play.js` has their words, after chapters 14
and 15 of the user manual), and the machine counts one column fewer. The app asks whether the column is coming back. It goes on again as above.
A column that still holds cards is not taken off here: the page says how many and where the app moves them. Columns 1 and 2 stay.

**Pull the plug** ("More you can do"). The twin loses its power at that moment, whatever it was doing; a card on the cup falls where
the head was. The service is gone with it: what it had not written is lost, and a new one starts on the same folder, as on the Pi when
mains comes back. One press cuts the power and gives it back.

**How often things go wrong by themselves** ("More you can do"). None, unless you choose the twin's own rates (`ASSUMED_RATES`) or the most
the bench may show and still pass (`lanes/qa/thresholds.md`). Both sets are `[assumed]`; the page names each rate and its source
(`rate_sets()` in `vm.py`). The choice goes with the machine, over a reload too.

## What is not real

- **Reading the collector line.** The cards are real (ADR-0030 Amendment 1): real names, sets and numbers, read by the
  camera from Scryfall's own pictures. What the camera here does not do is read the small print: the twin's hardware has no
  OCR (`hardware.build("twin")`: `use_ocr=False`; Tesseract is not in Pyodide). So a card whose reprints share its art is
  filed by name (`name_only`) with those printings as candidates and listed in the app's Review; a card with art of its own
  is read exactly. About three cards in four of a deck have such a look-alike printing `[computed: the index's hashes;
  lanes/demo/findings/T-0436.md]`. A Pi reads the line and settles most of these itself.
- **The pictures are Scryfall's, not ours.** None is in this repository or in `demo/dist`; `demo/build.py --check` fails
  if one is. A browser that cannot reach `cards.scryfall.io` can pick cards but not set them on a tray: the page says why.
- **A build without the published index** (no network to github.com, or `PLAY_CARDS=stand-in`) uses 224 stand-ins and says
  so, in the build's output and on the page: the 216 names with drawn pictures in a set `PLAY` that is not one, eight of
  them printed a second time with the same art (`PLAY2`) so Review still has something in it. The tests' whole sessions
  run on these. CI sets `PLAY_REAL_REQUIRED=1`: there a build that falls back fails.
- **Contact physics.** The twin picks, carries and places without fail unless a mishap is arranged or a set of rates chosen; its
  rates are zero until then, as in `serve.py --hardware twin`. Suction, friction, curl and print tolerances are the bench's.
- **Pile heights.** A pile is drawn at its true height plus up to nine cards' thickness, so one card on a floor can be
  seen (`pileMm` in `play.js`).
- **The lens.** The camera here has none to set (`camera.TwinCamera`), so "Calibrate the camera" takes one picture of each card instead of seven
  and looks for no focus. A machine does, and takes about two minutes for the whole of it (`simulation/twin/TIMES.md`). The 30 further pictures would
  cost a browser about 10 s `[measured: Actions run 53307558644, Pyodide, 0.33 s a picture]`; the sweep itself runs in `sim e2e` (T-0608).
- **`/events`.** Its feed needs a thread; the app asks `/status` every second here. On the Pi it reads `/events`.
- **A browser without JSPI** (the page says so when it finds one): requests are answered between two card cycles, so
  the app hears of a card before the picture shows it, and Stop now takes effect after the card in flight.
- **A column's way off.** The picture plays `demo/grow.json`'s poses from their end. Its steps are fewer than the manual's: the plug at the post's
  foot, the lid's sensor and the screws have no press of their own. A column taken off with cards in it, which a real machine allows and the
  service can handle ("not connected"), is refused here, and so is one out of the middle.
- Not in the playground yet: a fourth column.

## Speed

Machine time is the twin's clock (`simulation/twin/TIMES.md`: all `[assumed]` until the bench runs the axes). The page
lets it pass at 1× to 60×, or as fast as the browser computes: about a second a filed card on a laptop
`[measured: this session's Chromium, 100 cards in 111 s without the picture]`, because every card's photo is rendered
and read from pixels.

## Build, run, test

    pip install -r demo/play/requirements.txt       # numpy, OpenCV, Pillow, Starlette: what the service and the camera use
    python3 demo/build.py                           # writes demo/dist/play/ beside the walk-through
    python3 -m http.server -d demo/dist 8000        # then http://localhost:8000/play/  (a worker cannot start from a file)

    python3 demo/play/filled.py demo/dist/play      # the filled machines alone (about 90 s; demo/build.py makes them too)
    python3 demo/play/vm.py demo/dist/play          # a short session with no browser, printed
    python3 -m pytest demo/tests/test_play_vm.py demo/tests/test_play_in_browser.py -q

`PLAY_CARDS=stand-in` builds the drawn cards; `PLAY_INDEX=<index.npz>` gives the build a copy of the published index
that is already on disk. The page and the license texts it must carry (Wizards' Fan Content notice, Scryfall's credit) are in
`play.js` (`p.note.legal`); `lanes/demo/findings/T-0436.md` quotes the rules they answer.

Without those libraries `demo/build.py` builds the walk-through alone and says so; CI sets `PLAY_REQUIRED=1`, which
fails instead. The browser tests load Pyodide from the folder `PYODIDE_DIR` names, or without it from its CDN.
`python3 demo/play/pyodide_copy.py <folder>` makes such a copy of the release named in `worker.mjs`, and CI keeps one: raise the
version in `worker.mjs` alone and the next run makes a new copy. The `demo cdn` workflow opens the published page every day as a
visitor does, from the CDN (`visit.py`). `?start=`, `?speed=`, `?pyodide=<folder>` and `?jspi=0` are the page's
switches (`play.js`, `worker.mjs`).

**If the service changes.** The playground runs whatever `software/service` is at the commit built. It must keep
running on one thread, without a socket, on the libraries in `bundle.py`; `test_play_vm.py` fails otherwise and names
the file or the library.
