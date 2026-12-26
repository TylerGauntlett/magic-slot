# magic-slot

Card Catalog: a 3D-printed machine that takes in Magic cards, stores them, catalogs them, and
retrieves specific cards on request from a companion app.

## What we are building

**This is the project's blueprint: the direction and outcome every lane builds toward**
([ADR-0017](docs/decisions/ADR-0017-demo-is-the-blueprint.md)). It is generated from the machine twin
(`simulation/twin`) and from the parts drawn in `cad/`, so it shows what the lanes have actually decided, and it is
rebuilt on every change to `main`. The printed pieces are the real CAD meshes; a hatched amber box is a part nobody
has designed yet (today: the whole retriever). Bought parts are being redrawn as they really are, from their
datasheets (ADR-0026): the rails and the motors so far, with shafts that turn as the axes move.

[![The machine closed, with the retrieved tray out](https://raw.githubusercontent.com/TylerGauntlett/magic-slot/blueprint-pictures/main/preview-closed.png)](https://tylergauntlett.github.io/magic-slot/)

[![X-ray view during intake: the retriever holds a card over the photo station](https://raw.githubusercontent.com/TylerGauntlett/magic-slot/blueprint-pictures/main/preview-xray.png)](https://tylergauntlett.github.io/magic-slot/)

- **Interactive 3D walk-through:** https://tylergauntlett.github.io/magic-slot/ (or `python3 demo/build.py`, then
  open `demo/dist/index.html`). It replays intake, a recovered fault, search and retrieval, with Closed / X-ray /
  Shell-off views.
- **Playground: use the machine yourself.** https://tylergauntlett.github.io/magic-slot/play/ runs the service
  (`software/service`) on the twin in your browser, with the app (`software/app/web`) in a phone beside the picture:
  pick cards, feed them, file them, search, bring some back ([ADR-0030](docs/decisions/ADR-0030-playground.md),
  [`demo/play`](demo/play/README.md)).
- **The guides:** https://tylergauntlett.github.io/magic-slot/guide/ has the assembly guide, the setup guide and the user
  manual as web pages, built from [`release/guide/`](release/guide/) at the newest `main`. They are drafts: each page's
  status line says what is not written or tried yet.
- **The form** ([ADR-0015](docs/decisions/ADR-0015-enclosed-modular-bins.md)): closed, stackable bins shaped like
  large tissue boxes; the retriever's mast runs inside a corridor at the back of the bins and changes level in a slim
  lift tower at the left end ([ADR-0016](docs/decisions/ADR-0016-bin-module-mechanics.md)); the feed, retrieved and
  reject piles sit on trays that slide out of the front, so nobody reaches inside.
- It is a concept at the current level of fidelity, not a finished design. Dimensions are `[assumed]` until bench
  tests replace them. If your change alters what the machine looks like or does, update the twin, the part in `cad/`
  or [`demo/`](demo/README.md) in the same pull request. CI does the rest (T-0083): the pull request gets one comment
  with before/after pictures and the shared numbers that changed, and after the merge the pictures above are
  re-rendered from `main` (they live on the `blueprint-pictures` branch, not in `main`).

## How the project runs

This repo is both the project and the system that builds it. Work is split into lanes and done by short agent
sessions that coordinate through files here. Agents decide on best judgement and keep going; Tyler reviews the demo
and the lane reports, does the bench work, and places one order for every bought part once the design is
integration tested and the plans are final (ADR-0023); nothing waits on him before then.

- **Where things stand:** [`sync/DIGEST.md`](sync/DIGEST.md) and [`BOARD.md`](BOARD.md)
- **Tyler's page:** [`human/REVIEW.md`](human/REVIEW.md), [`human/GATES.md`](human/GATES.md)
- **What is being built:** [`docs/REQUIREMENTS.md`](docs/REQUIREMENTS.md), [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- **How the system works:** [`meta/PROTOCOL.md`](meta/PROTOCOL.md), [`meta/PHASES.md`](meta/PHASES.md), [`meta/SCHEDULE.md`](meta/SCHEDULE.md)
- **The end product:** [`release/MANIFEST.md`](release/MANIFEST.md)
- **How it started:** [`docs/ORIGIN-PROMPTS.md`](docs/ORIGIN-PROMPTS.md), the handful of prompts this whole project was vibe coded from
