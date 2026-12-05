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
The **Blueprint** button opens a panel with one card per lane: what it delivers, its report and open tasks, the parts
it owns, and the shared numbers it owns and consumes, each with its evidence tag. The **Fidelity** button colours
every part by how settled it is (concept, designed, proven), and clicking a part shows its owner lane and source file.

- **The full build (T-0103).** Every bought and electrical part is drawn where it goes, from
  [`components.json`](components.json): one entry per part instance with its BOM id, owning lane, category, envelope
  (evidence-tagged), position, the axis it rides, what it connects to and how settled it is. Motors, cart, mast, screw
  and nut, beam, pulleys and the head's parts move with the replay; belts, wires, tube and the three cable loops are
  drawn as runs. Switch categories on and off (left panel), pull the machine apart with **Exploded**, click any part
  to identify it. A see-through part with a dashed outline is a placeholder this lane placed on judgement; a solid one
  has its place drawn in `cad/` (designed). Envelope overlaps and the conflicts the placing turned up are
  listed on the page, not hidden. The machine has no screen (ADR-0022): a phone on the table stands for the web app.
  `build.py --check` (CI) fails if a row of `release/bom/bom.csv` is neither drawn nor in the file's `excluded` list
  with a reason, if an envelope has no evidence tag, if a fixed part lies outside the enclosure, or if the twin values
  the positions were worked out from have changed. `python3 -m pytest demo/tests -q` proves each of those checks bites.
  **Where cad places a part, cad's position wins (T-0110).** `cad/assembly.py`'s manifest (rails, track motor, idler,
  belt) and `cad/parts/retriever_envelope.py` (cart, mast, motors, screw, carriage, beam, head) state where those
  parts are; `demo/cad_sync.py` copies their boxes into the generated `cad_positions.json`, and a part's `cad` entry
  in `components.json` names its box and how it sits in it (`at`, a fraction of the box; `offset_mm`). `build.py`
  works out its position, the axis it rides and its fidelity from that; stating any of them differently in
  `components.json` fails `--check`. To move such a part, change cad and run `python3 demo/cad_sync.py` in the same
  pull request (the `cad-positions` job fails until someone does). **Every other part: edit `components.json`.**
  A part that does not fit the box cad gives it, and a cad placeholder in the path of cad's own retriever envelopes,
  are listed with the conflicts on the page.
- **One frame.** Everything is in cad's wall frame: X from the first bin's left edge, Y from the front of the pocket
  block (front face Y −3 to 0, back panel 241 to 244: **247 mm deep**), Z up from the bins' underside. The page's
  only conversion is `m2w()` in `template.html` (its zero is the pocket floor, Z 3). `build.py --check` fails if the
  enclosure the page draws from the twin's numbers is not 818 × 247 × 273 mm, as cad draws it.
- **Fidelity, one meaning** (ADR-0017 decision 3): *designed* = drawn in `cad/` and checked there in CI: a printed
  part in the geometry lock, or a bought part whose place cad draws (a manifest instance cad calls `designed`, or a
  retriever envelope, checked by cad's `verify()` and the collision sweep). *concept* = placed by this lane, or a cad
  `placeholder`. *proven* = a bench result. The Fidelity key counts every part on the page, printed and bought.
- **Source of truth.** Geometry comes from `simulation/twin/params.py` and `twin.default_pockets(layout=P.ENCLOSED_LAYOUT)` only;
  where the head is, whether the station lights are on and how far each tray is out come from the twin's state in each frame. To change what the
  demo shows, change the twin; do not type dimensions into the template. Card stacks are drawn 4× thicker.
- **CI.** `.github/workflows/demo.yml` runs `build.py --check` on every pull request (the session must end with the
  catalog matching the machine, the fault recovered, both cards delivered, a stop over the station before every
  photo, one `tray_release`, and no frame that is not the twin's) and publishes the page to
  GitHub Pages from `main`: https://tylergauntlett.github.io/magic-slot/
- **Owner.** `demo` lane (ADR-0022; was `sim` under ADR-0014). `sim` still owns the twin the demo replays. Any lane whose change alters what the machine looks like or does keeps the demo truthful.
- **Not shown yet** (each is a task): mounts and brackets for the bought parts (cad), fasteners, connectors and wire gauges (T-0087), cable loops as rolling loops rather than lines, belts and screw turning, a collision check along every move (T-0081), the real part outlines and shell geometry from `cad/` (T-0080; the shell is
  still drawn by hand from the twin's numbers, now at cad's size and frame, T-0110), distance-based move times (T-0082), the tray pile
  drawn 1.8 mm higher.
- **README pictures.** `python3 demo/preview.py` renders `preview-closed.png` and `preview-xray.png`, shown in the main
  `README.md`. Re-run it in the same PR whenever the machine's form changes.

## The blueprint panel (T-0084)

Nothing in the panel is typed into the page. `build.py` reads, at build time:

| Shown | Read from |
| --- | --- |
| A lane's deliverable | First sentence of the summary in `lanes/<lane>/RECORD.md`; while that is unwritten, the scope in `LANE.md` |
| Report status, tasks | `RECORD.md`, `human/GATES.md`, `tasks/` |
| Shared numbers, with tags | Every table with a `Tag` column in `docs/interfaces/ICD-*.md` (owner and consumers from `docs/interfaces/README.md`), plus the files listed under `number_sources` in `demo/blueprint.json`: thresholds, twin fault rates and timing, CAD part sizes, the BOM |
| A part's fidelity | Printed parts (`demo/blueprint.json`): **designed** when the CAD part named for it is in `cad/manifest.lock.json`; **proven** when its bench request's status says it passed; otherwise **concept**. Bought parts: from `components.json` and cad, as above |
| A number's fidelity | Its tag: `[measured: B-…]` proven; measured on the CAD model or in code, or verified against a source, designed; assumed, derived or untagged, concept |

`demo/blueprint.json` holds only what cannot be read elsewhere: which drawn part is which CAD part, who owns it, and
where the non-ICD numbers live. It goes away for parts when T-0080 loads the CAD meshes. `--check` fails if a lane has
no deliverable, a source of shared numbers or a part has no owner lane, or the table names a CAD part, source file or
bench request that does not exist. A new part in `cad/` that the table does not know is listed on the page, not failed.

## Where this is going (ADR-0017)

The demo is the project's blueprint. Its fidelity is geometric and kinematic truth proven in CI, not physics or
photorealism: real parts from `cad/` (T-0079, T-0080), a collision check along every move (T-0081), real move times
(T-0082), no drawn-only steps (T-0063), contract changes shown on pull requests (T-0083), and a panel giving each
lane's outcome and how settled each part and number is (T-0084).

