# Demo — the whole process in 3D

`python3 demo/build.py` drives the machine twin (`simulation/twin`) through one scripted session and writes a
single self-contained page, `demo/dist/index.html` (open it in a browser; it loads three.js from a CDN).

The machine is drawn as ADR-0015 and ADR-0016 describe it: closed, stackable bins; the track in the base; the mast in a
corridor inside the bins' backs with a fixed beam reaching over the pockets; a lift tower at the left end where the
retriever changes level, and an end cap at the right, a base module, an unbroken lid, and feed / retrieved / reject trays in the front of one bin. Buttons switch the shell
between Closed, X-ray and off.

The feed, retrieved and reject piles sit on trays that slide out through the front of one bin. Three things in the
replay are drawn, not simulated (T-0063 adds them to the twin): the feed tray being pushed shut at the start, and the
retriever pressing the retrieved tray's latch release at the end so that it pops open (also mechanically unproven),
followed by a hand pulling it out.

The session: ten cards on the feed tray are picked, photographed over the photo station and filed
(one pick is forced to miss, and the controller recovers); the catalog is searched; two cards are retrieved, one of
them from under three others (dig onto scratch, deliver to output, restore). Every frame is a real twin command.
A "Lanes & reports" drawer shows each lane's task progress and report status, read from the repo at build time.

- **Source of truth.** Geometry comes from `simulation/twin/params.py` and `twin.default_pockets()` only (the enclosure values and
  `ENCLOSED_ROLES` live there too). To change what the
  demo shows, change the twin; do not type dimensions into the template. Card stacks are drawn 4× thicker.
- **CI.** `.github/workflows/demo.yml` runs `build.py --check` on every pull request (the session must end with the
  catalog matching the machine, the fault recovered and both cards delivered) and publishes the page to
  GitHub Pages from `main`: https://tylergauntlett.github.io/magic-slot/
- **Owner.** `sim` lane (ADR-0014). Any lane whose change alters what the machine looks like or does keeps the demo truthful.
- **Not shown yet** (each is a task or proposal): the real part outlines from `cad/`, distance-based move times,
  the enclosed layout as the twin's default and the level change through the lift tower as a timed move (T-0063); real shell geometry (T-0065).
- **README pictures.** `python3 demo/preview.py` renders `preview-closed.png` and `preview-xray.png`, shown in the main
  `README.md`. Re-run it in the same PR whenever the machine's form changes.

## Where this is going (ADR-0017)

The demo is the project's blueprint. Its fidelity is geometric and kinematic truth proven in CI, not physics or
photorealism: real parts from `cad/` (T-0079, T-0080), a collision check along every move (T-0081), real move times
(T-0082), no drawn-only steps (T-0063), contract changes shown on pull requests (T-0083), and a panel giving each
lane's outcome and how settled each part and number is (T-0084).

