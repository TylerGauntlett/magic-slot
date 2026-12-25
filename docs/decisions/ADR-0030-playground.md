# ADR-0030: The playground — the service and the twin run in the visitor's browser, under the real app

Status: Accepted (Tyler asked for it directly, 2026-12-24; his words are in `human/REVIEW.md` section 0). The choices
under "Decision" are judgment calls of the human-assist session R-20261224-1913 and can be overridden there.
Lanes affected: demo (owns `demo/play`), app (owns `software/app/web` and the service the playground runs), sim (the twin)
Tier: headline for demo and app: the blueprint gains a second page, and the app exists.

## Context

The walk-through (`demo/`, ADR-0017) replays one scripted session. Tyler asked for a mode in which the machine is
*used*: pick cards, feed them, start the filing, then work "a fully working 1:1 interactive app" to see the cards and
bring chosen ones back, as "a fully virtualized env" of owning the machine. Building the machine is expensive in
parts and labour; using it virtually first is cheap.

Two things already existed and decided the design: the service runs whole on the twin (`serve.py --hardware twin`),
and the twin's commands are what the walk-through draws. One thing did not exist: the app. There were wireframes
(`software/app/wireframes.html`) and the contract (ICD-04), no pages.

## Decision

1. **A second page, not a mode of the first.** `demo/dist/play/`, reached by a Walk-through / Playground switch at the
   top right of both. The replay's frames are fixed at build time and held by `build.py --check`; a live machine has
   none. The picture is the same code: the playground's page is `demo/template.html` with an empty replay, and
   `demo/play/play.js` hands it frames as they happen. No part's size, place or shape is stated in `demo/play`.
2. **The machine is the repository's own code, in the browser.** Pyodide (CPython compiled to WebAssembly) runs
   `software/service` on `simulation/twin` with the simulated camera and the recognition, unchanged, from
   `machine.zip`. `demo/play/vm.py` replaces only `serve.py`: one thread instead of two kinds (a browser's Python has
   one), no socket (requests arrive as calls), no `/events` (its feed is a thread). Nothing is scripted and nothing is
   mocked: a job, a fault, a tray rule or a catalog row in the playground is the service's.
3. **Time is the twin's.** Each command is charged its seconds by the twin; the page lets them pass at 1× to 60×, or
   not at all. Where the browser can suspend Python in mid-call (JSPI), requests are answered in the middle of a move,
   as the Pi's second thread answers them; elsewhere they are answered between two card cycles and the page says so.
4. **A person acts on the twin, never on the service.** Trays, cards, a lid, a stuck card: the service learns of them
   from its switches and touches, as it would. Arranging a mishap (a missed pick, a double, a jam) is the twin's
   `force_next`, labelled as not something hands do.
5. **The app is written, as the product's.** `software/app/web` (three files, no build step, nothing from outside the
   machine) follows the wireframes and asks only what ICD-04 lets an app ask. The service serves it at `/`
   (`api.py`, `install.sh`), so the page in the playground's phone is the page the Pi serves. It reads `/events`
   where that is served and asks `/status` every second where it is not (the playground).
6. **Cards are stand-ins with real names.** The 216 names of the three decklists in `software/planner_sim/decks`
   (each `[verified]` there), drawn by `synth.py`, in a set called `PLAY` that is not a set. The camera reads them from
   their pixels. Real printings need Scryfall's bulk file and its pictures, which no agent session can reach and the
   project may not publish. **Superseded by Amendment 1 (T-0436): the cards are real printings and their pictures are
   loaded from Scryfall by the visitor's browser.**

## Consequences

- **The service must keep running on one thread.** `demo/tests/test_play_vm.py` (in the `demo` workflow) runs it so,
  and `test_play_in_browser.py` runs it in Chromium. A change to `software/service` that needs a second thread, a
  socket or a compiled library Pyodide does not carry fails there, and is the app lane's to route through `vm.py`.
- `version.app` is no longer empty; ICD-04 says where the app is served. `openapi.yaml` is unchanged: the app's files
  are not part of the API.
- The app shows what the service answers today. Review, corrections, write-off, exports, photos and the screen's dim
  time are in ICD-04 and not in `api.py`; the app says so on those screens (app lane's open tasks).
- The page loads Pyodide, numpy and OpenCV from Pyodide's CDN (about 27 MB, once per visit), and each card's picture
  as it is picked.
- What the twin cannot show, the playground cannot: suction, friction, curl, print tolerances (CLAUDE.md, "Simulate
  before you ask for hardware"). With no mishap arranged every pick succeeds and every card is read exactly.

## Not decided here

Adding and removing a column, a power cut, real card data (now Amendment 1), keeping a session across a reload, and the real fault
rates once B-002 measures them: each is a task for the demo or app lane (`lanes/demo/INBOX.md`, `lanes/app/INBOX.md`).

## Amendment 1 (T-0436, R-20261224-2343-worker-T-0436, 2026-12-24): real printings; Scryfall's pictures, loaded by the visitor

Tyler, 2026-12-24: "Consider things like adding real cards, using real artwork". Decision 6 is replaced by this.

1. **The cards are real printings.** Every printing of the decklists' 216 names that the published recognition index holds
   (release `index-20261204`: every English paper printing in Scryfall's Default Cards of 2026-12-04), with its set and
   collector number: 2,970 printings. The four basic lands, about 770 printings each, keep only those in the decks' own sets
   (`clb`, `scd`). A deck button picks each card in the deck's own printing.
2. **The index is the Pi's, cut down.** `demo/play/cards.py` copies those printings' rows, records and hashes, out of the
   release, which `software/recognition/full_index.py` built in CI from the bulk file. The demo build asks Scryfall nothing
   and hashes nothing again. The release is pinned by its sha256; moving to a newer one is three lines.
3. **No picture is stored or served by this project.** `cards.json` carries the address pattern of Scryfall's file host;
   the visitor's browser fetches a card's "normal" picture from `cards.scryfall.io` when the card is picked, and the
   simulated camera photographs those pixels. The binder's thumbnails are Scryfall's "small" pictures, whole and undistorted.
   `demo/build.py --check` fails if a picture file lies beside a page of real cards. What Scryfall and Wizards ask, and the
   evidence that the file host answers a cross-origin read, are quoted in `lanes/demo/findings/T-0436.md`.
4. **The page carries the two notices**: Wizards' Fan Content Policy text, word for word, and a credit to Scryfall that
   claims no endorsement.
5. **Review has cards in it.** The twin's camera reads no collector line, so same-art reprints are filed `name_only` and
   listed in Review (`test_play_vm.py` holds one). The "Consequences" line "every card is read exactly" no longer holds.
6. **Without the published index the build falls back to stand-ins and says so**; CI requires real printings
   (`PLAY_REAL_REQUIRED=1` in `demo.yml`). The stand-ins gain eight same-art second printings, so the fallback and the tests
   exercise Review too.

Consequence: the playground now needs a third party at run time (Scryfall's file host, besides Pyodide's CDN). If Scryfall
changes its address pattern or its cross-origin header, cards cannot be set on a tray until `PICTURES` in `cards.py` follows;
`test_play_in_browser.py`'s real-card test is what notices. To go back to drawn cards: `PLAY_CARDS=stand-in` in `demo.yml`.
