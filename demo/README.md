# Demo — the whole process in 3D

`python3 demo/build.py` drives the machine twin (`simulation/twin`) through one scripted session and writes a
single self-contained page, `demo/dist/index.html` (open it in a browser; it loads three.js from a CDN).

The machine is drawn as ADR-0015 and ADR-0016 describe it: closed, stackable bins; the track in the base; the mast in a
corridor inside the bins' backs with a fixed beam reaching over the pockets; a lift tower at the left end where the
retriever changes level, and an end cap at the right, a base module, an unbroken lid, and feed / retrieved / reject trays in the front of one bin. Buttons switch the shell
between Closed, X-ray and off.

The feed, retrieved and reject piles sit on trays that slide out through the front of one bin. **Nothing in the replay
is drawn without the twin doing it** (ADR-0017 decision 2.4, T-0063): a frame is a twin command (`goto_station`,
`lights`, `tray_release` and the rest), the camera's reading, a person's action that the twin models (stack loaded,
tray pushed shut, tray pulled out), or the catalog search. `build.py --check` fails on any other frame. The retriever
popping the retrieved tray is a twin command but mechanically unproven until the bench measures it.

The session: ten cards on the feed tray are picked, photographed over the photo station and filed
(one pick is forced to miss, and the controller recovers); the catalog is searched; two cards are retrieved, one of
them from under three others (dig onto scratch, deliver to output, restore). Moves between the two levels go through
the well in the lift tower and are charged the detour.
A "Lanes & reports" drawer shows each lane's task progress and report status, read from the repo at build time.

- **The full build (T-0103).** Every bought and electrical part is drawn where it goes, from
  [`components.json`](components.json): one entry per part instance with its BOM id, owning lane, category, envelope
  (evidence-tagged), position, the axis it rides, what it connects to and how settled it is. Motors, cart, mast, screw
  and nut, beam, pulleys and the head's parts move with the replay; belts, wires, tube and the three cable loops are
  drawn as runs. Switch categories on and off (left panel), pull the machine apart with **Exploded**, click any part
  to identify it. A see-through part with a dashed outline is a placeholder this lane placed on judgement; a solid one
  has a position from its owning lane's ADR or ICD. Envelope overlaps and the conflicts the placing turned up are
  listed on the page, not hidden. The machine has no screen (ADR-0022): a phone on the table stands for the web app.
  `build.py --check` (CI) fails if a row of `release/bom/bom.csv` is neither drawn nor in the file's `excluded` list
  with a reason, if an envelope has no evidence tag, if a fixed part lies outside the enclosure, or if the twin values
  the positions were worked out from have changed. `python3 -m pytest demo/tests -q` proves each of those checks bites.
  **To move a part, edit `components.json`**; the owning lane's decision replaces a placeholder there until cad's
  assembly manifest takes the positions over (T-0079, T-0080).
- **Source of truth.** Geometry comes from `simulation/twin/params.py` and `twin.default_pockets(layout=P.ENCLOSED_LAYOUT)` only;
  where the head is, whether the station lights are on and how far each tray is out come from the twin's state in each frame. To change what the
  demo shows, change the twin; do not type dimensions into the template. Card stacks are drawn 4× thicker.
- **CI.** `.github/workflows/demo.yml` runs `build.py --check` on every pull request (the session must end with the
  catalog matching the machine, the fault recovered, both cards delivered, a stop over the station before every
  photo, one `tray_release`, and no frame that is not the twin's) and publishes the page to
  GitHub Pages from `main`: https://tylergauntlett.github.io/magic-slot/
- **Owner.** `demo` lane (ADR-0022; was `sim` under ADR-0014). `sim` still owns the twin the demo replays. Any lane whose change alters what the machine looks like or does keeps the demo truthful.
- **Not shown yet** (each is a task): mounts and brackets for the bought parts (cad), fasteners, connectors and wire gauges (T-0087), cable loops as rolling loops rather than lines, belts and screw turning, a collision check along every move (T-0081), the real part outlines and shell geometry from `cad/` (T-0079, T-0080; the shell is
  still drawn 3 mm outside the wall with 244 mm bins, finding T-0065), distance-based move times (T-0082), the tray pile
  drawn 1.8 mm higher.
- **README pictures.** `python3 demo/preview.py` renders `preview-closed.png` and `preview-xray.png`, shown in the main
  `README.md`. Re-run it in the same PR whenever the machine's form changes.

## Where this is going (ADR-0017)

The demo is the project's blueprint. Its fidelity is geometric and kinematic truth proven in CI, not physics or
photorealism: real parts from `cad/` (T-0079, T-0080), a collision check along every move (T-0081), real move times
(T-0082), no drawn-only steps (T-0063), contract changes shown on pull requests (T-0083), and a panel giving each
lane's outcome and how settled each part and number is (T-0084).

