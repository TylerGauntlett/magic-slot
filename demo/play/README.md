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
| You | Trays, cards, a lid, a stuck or dropped card; arranging what goes wrong next | `vm.py` `person()`: the twin's `pull_tray`, `push_tray`, `load`, `open_cover`, `clear_jam`, `force_next` |
| The cards | 216 stand-ins: real names, drawn pictures, a set called `PLAY` | `cards.py`, from `software/planner_sim/decks` |

## Which machine

The page asks when it opens, while Python loads; `?start=new`, `?start=800` or `?start=2000` answers beforehand, and "More you can
do" has the links to switch to another.

- **A new machine**: empty, its camera not calibrated. "A first session" below starts here.
- **800 cards**, **2,000 cards** (T-0437): a wall that already holds a collection, so that pulling a deck means digging. Every card of
  the three decklists is in both; the camera is calibrated. Go straight to step 4.

`filled.py` makes the filled ones when the page is built, by the service's own jobs on the twin: the tray loaded by the hundred and
"Start adding", 11 hours of the machine's time for 2,000 cards. `filled/<key>.zip` is what the plug would leave (`VM.saved`): the
catalog file, the camera's calibration, the cards in the pockets and the firmware's saved variables. The page puts it back
(`VM.restore`) before the service starts, which then starts as after a restart. A build reads one photograph a printing, from pictures
it draws itself, so every card in a filled machine is read exactly.

## A first session

1. Pick five or more cards, pull the feed tray out, set them on it, push it in.
2. In the app: Add, then **Calibrate the camera**. A new machine has to do this once; the five cards come back on the
   retrieved tray. Pull it out, take them, push it in, pick them up, and feed them again.
3. Add, **Start adding**. Watch each card go to the photo station and to a pocket.
4. Search a name, **Add to pull list**, Retrieve, **Start**. Or paste a decklist: `software/planner_sim/decks/*.txt`
   are three whole decks of these cards.
5. Pull the retrieved tray out and take the cards. The app lists them as out; feed them again to return them.

Things to try: **Stop now** while a card is in the air (it drops; the app asks you to look for it), a tray pulled in
mid-job, a lid lifted, a pick that misses or takes two cards ("More you can do").

## What is not real

- **The cards.** Names only. No reprints, so every card is read exactly and nothing lands in Review.
- **Contact physics.** The twin picks, carries and places without fail unless a mishap is arranged; its rates are
  zero here, as in `serve.py --hardware twin`. Suction, friction, curl and print tolerances are the bench's.
- **Pile heights.** A pile is drawn at its true height plus up to nine cards' thickness, so one card on a floor can be
  seen (`pileMm` in `play.js`).
- **`/events`.** Its feed needs a thread; the app asks `/status` every second here. On the Pi it reads `/events`.
- **A browser without JSPI** (the page says so when it finds one): requests are answered between two card cycles, so
  the app hears of a card before the picture shows it, and Stop now takes effect after the card in flight.
- Not in the playground yet: adding or taking off a column, a power cut, keeping a session across
  a reload. Screens of the app whose routes the service does not answer yet (Review's confirm, corrections,
  write-off, exports, photos, dim time) say so.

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

Without those libraries `demo/build.py` builds the walk-through alone and says so; CI sets `PLAY_REQUIRED=1`, which
fails instead. The browser test loads Pyodide from its CDN as a visitor does, or from `PYODIDE_DIR` (an unpacked
Pyodide release) where the CDN cannot be reached. `?start=`, `?speed=`, `?pyodide=<folder>` and `?jspi=0` are the page's
switches (`play.js`, `worker.mjs`).

**If the service changes.** The playground runs whatever `software/service` is at the commit built. It must keep
running on one thread, without a socket, on the libraries in `bundle.py`; `test_play_vm.py` fails otherwise and names
the file or the library.
