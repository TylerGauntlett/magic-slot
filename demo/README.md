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
- **Not shown yet** (each is a task): mounts and brackets for the bought parts (cad), fasteners, connectors and wire gauges (T-0087), cable loops as rolling loops rather than lines, belts and screw turning, the real part outlines and shell geometry from `cad/` (T-0079, T-0080; the shell is
  still drawn 3 mm outside the wall with 244 mm bins, finding T-0065), distance-based move times (T-0082), the tray pile
  drawn 1.8 mm higher.
- **Collisions (T-0081).** The `collide` job in `demo.yml` runs `simulation/blueprint/collide.py`: the retriever's
  envelopes from `cad/parts/retriever_envelope.py` are swept through every motion command of this session (each frame
  carries the twin's `pose`) and through every move between the two levels, every plunge to a floor, every tray press
  and `HOME` from everywhere, against cad's 51 printed pieces and the two rails. Any interference fails CI and names
  the envelope, the part and the move; the step summary lists the smallest clearance per move class.
  `simulation/blueprint/test_collide.py` proves it catches ADR-0015's retract-into-the-corridor move. The bought parts
  in `components.json` are not obstacles yet (their positions are concept, T-0110).
- **README pictures.** `python3 demo/preview.py` renders `preview-closed.png` and `preview-xray.png`, shown in the main
  `README.md`. Re-run it in the same PR whenever the machine's form changes.

## The blueprint panel (T-0084)

Nothing in the panel is typed into the page. `build.py` reads, at build time:

| Shown | Read from |
| --- | --- |
| A lane's deliverable | First sentence of the summary in `lanes/<lane>/RECORD.md`; while that is unwritten, the scope in `LANE.md` |
| Report status, tasks | `RECORD.md`, `human/GATES.md`, `tasks/` |
| Shared numbers, with tags | Every table with a `Tag` column in `docs/interfaces/ICD-*.md` (owner and consumers from `docs/interfaces/README.md`), plus the files listed under `number_sources` in `demo/blueprint.json`: thresholds, twin fault rates and timing, CAD part sizes, the BOM |
| A part's fidelity | **designed** when the CAD part named for it in `demo/blueprint.json` is in `cad/manifest.lock.json`; **proven** when its bench request's status says it passed; otherwise **concept** |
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

