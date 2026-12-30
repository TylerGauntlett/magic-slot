# Demo — the whole process in 3D

`python3 demo/build.py` drives the machine twin (`simulation/twin`) through one scripted session, reads the parts
`cad/` built, and writes a single self-contained page, `demo/dist/index.html` (open it in a browser; it loads
three.js from a CDN and nothing else: the meshes are inside the file, 0.47 MB in all).

**The playground (ADR-0030).** `build.py` also writes `demo/dist/play/`: the same picture driven live by the service
on the twin, running in the visitor's browser, with the app in a phone beside it and you as the person at the machine.
[`play/README.md`](play/README.md) says what runs there and what is not real. A switch at the top right of each page
leads to the other.

**The picture is the design (T-0080, ADR-0017 decision 2.1).** Nothing about a part's shape, size or place is typed
into the page. It draws cad's assembly manifest (`cad/out/blueprint/assembly.json`) and meshes:

- every placed instance is drawn where the manifest puts it, from the part's own mesh (50 printed parts and
  51 bought ones today). Take a part out of the manifest and it leaves the picture;
- a bought part with a model in `cad/bought/` (a few are in `cad/parts/`) is drawn **as it really is** (ADR-0026): all 57 today.
  A motor has its frame, pilot, mounting holes, and a shaft that turns by the twin's travel on its axis over the
  firmware's `rotation_distance`. Its shape is real whether or not its place is
  designed; the Fidelity view and the click card say which. `--check` fails on a model without tagged dimensions, a
  shaft that names no axis, a bought part's meshes over 60 kB, all of them over 1.5 MB, or a page over 3 MB.
  The page packs each mesh for its size (`page_mesh()` in `build.py`, T-0524): every triangle of cad's file, with each corner
  on a 0.005 mm grid (0.01 mm for a part over 327 mm) and stored once. The build prints what the page is spent on and how many
  bytes are left, and warns on the pull request below 300,000.
  A part only [`components.json`](components.json) places names its model with a `model` key (T-0133): cad's
  `assembly.py` writes the models listed in `LOOSE` (`cad/bought/__init__.py`) to `meshes/model_*.glb` and lists them
  under the manifest's `models`; the page draws one at the component's place and rotation. A `moved_by` key says which
  state of the twin's frame moves it (`down`, a tray's `slide`, or a command `op`): the switches' levers and the
  springs' lengths (`demo/tests/test_models.py`). `--check` fails on an unknown model, a box that is not the model's
  outline, a `moved_by` without such a state or a tag, and the same size budget.
  A model may have several bodies, each a colour of its own; one that
  nothing moves is drawn fixed to the rest, and the 60 kB are for all of them together (T-0535).
  No bought part is a coloured envelope any more (T-0536); the families and their tasks are in `lanes/demo/RECORD.md`;
- a part the manifest lists without a mesh is **not designed yet** and is drawn as a hatched amber box with those
  words on it, at the box the manifest gives. Today there is none;
- an instance the manifest lists without a position is named in the left panel and not drawn: no guessed places. Today
  that is only the printed prop, a tool seen while a column goes on;
- the moving instances follow the twin's replay along the axes the manifest names for them (`moves_with`): the
  retriever by where the cup is, a tray by how far the twin says it is out;
- piles of cards sit where the manifest's pocket table puts each pocket (`--check` holds it against the twin's).

Get the parts with `pip install -r cad/requirements.txt && python3 cad/assembly.py` (half a minute; `build.py` does
it for you if the folder is missing and build123d is installed), or download the `blueprint` artifact of the `cad`
workflow and pass `--blueprint DIR`. **Closed** shows the machine as built; **X-ray** makes the fixed printed pieces
see-through; **Shell off** also hides the covers (lids, backs, panes, tower and cap: `shell_off_hides` in
`blueprint.json`). `--check` fails if a mesh does not fill the box the manifest states for it (which also proves the
frame conversion), if an instance is rotated or names an unknown part or axis, if the manifest's pockets are not the
twin's, or if `template.html` builds a solid from typed numbers or looks a part up by name.

The feed, retrieved and reject piles sit on trays that slide out through the front of one bin. **Nothing in the replay
is drawn without the twin doing it** (ADR-0017 decision 2.4, T-0063): a frame is a twin command (`goto_station`,
`lights`, `touch` and the rest), the camera's reading, a person's action that the twin models (stack loaded,
tray pushed shut, tray pulled out, a step of `grow.json` while the cover loop is open), or the catalog search. `build.py --check` fails on any other frame. The
retrieved tray is pulled out by its lip, by a person; the retriever does not pop it any more (T-0182).

The first act, **Add a column** (T-0171, ADR-0027, Tyler's O-5): the replay opens on the 2 × 2 starter, which homes and
counts itself; a person takes the end cap off, pushes a 1 × 2 column on and puts the cap back; the machine homes, runs to
the cap, counts three columns and touches the twelve new pockets. The person's steps and the poses of every piece are in
[`grow.json`](grow.json), and `python3 simulation/blueprint/join_check.py` (in CI, the `collide` job) moves cad's solids
through the same poses and fails if any two share volume, except the parts the file's `gives` names as bending. `--check`
fails if the steps do not put on exactly the add-on unit of cad's manifest or do not end at the drawn wall. A panel on
the picture states the count and the room before and after.
The printed prop that holds the upper bin while its clips go in (T-0334) is one of the file's `tools`: cad's mesh, drawn
only from its first move to its last. cad's manifest gives it no place, so it is in no count and not in the finished wall;
where it stands while in use is in `grow.json`, and the join check fails if it hits a bin or stands on nothing.

The session: ten cards on the feed tray are picked, photographed over the photo station and filed
(one pick is forced to miss, and the controller recovers); the catalog is searched; three cards are retrieved, one of
them from under three others (dig onto scratch, deliver to output, restore) and one from the front row of the top level,
so a held card is drawn back to the rear row before the track carries it to the retrieved tray (the travel rule, ADR-0016
Amendment 1). Moves between the two levels go through
the well in the lift tower and are charged the detour. Machine time is the twin's clock: every command takes what its
axis moves cost at the firmware's speed and acceleration limits (T-0082, all `[assumed]` until the bench runs the
axes), and the Session panel shows where it goes, by kind of command, largest first ("Where it goes": touching piles
is most of it).
The **Blueprint** button opens a panel with one card per lane: what it delivers, its report and open tasks, the parts
it owns, and the shared numbers it owns and consumes, each with its evidence tag. The **Fidelity** button colours
every part by how settled it is (concept, designed, proven), and clicking a part shows its owner lane and source file.

- **The full build (T-0103).** Every bought and electrical part is drawn where it goes, from
  [`components.json`](components.json): one entry per part instance with its BOM id, owning lane, category, envelope
  (evidence-tagged), position, the axis it rides, what it connects to and how settled it is. Motors, cart, mast, screw
  and nut, beam, pulleys and the head's parts move with the replay; belts, wires, tube and the three cable loops are
  drawn as runs. Switch categories on and off (left panel), pull the machine apart with **Exploded**, take each
  magnetic cover off and put it back with **Covers off** (the poses cad's `bin_shell.py` checks, carried in the
  manifest as each cover's `comes_off`; T-0152), click any part to identify it. A see-through part with a dashed outline is a placeholder this lane placed on judgement; a solid one
  has a position from its owning lane's ADR or ICD. Envelope overlaps and the conflicts the placing turned up are
  listed on the page, not hidden. **The screen (ADR-0025, T-0145):** the touch display on the lift tower's front is
  drawn from cad's manifest (S-043, its cable S-056), and its glass shows the app's Home, redrawn from each frame of
  the replay. Any bought part whose model in `cad/bought/` defines a `FACE` gets this; `--check` holds the face to one
  face of the model's box. A phone on the table stands for the other way in: the same web app in a browser.
  **Evidence tags (T-0111).** Every envelope's `size_tag` opens with its tag. `[verified: <url>, <YYYY-MM-DD>]` means
  that page was read on that date and states the figure for that exact part; a register row is cited by its own
  page and date, never as `release/bom/bom.csv`, an ADR or "by name"; a size borrowed from a similar part is
  `[assumed]`, with the part named in words. `--check` fails on any other form (`tag_problems` in `build.py`), and
  the build prints the counts (`envelopes N verified, …`); `lanes/demo/RECORD.md` states the same counts, held by a test.
  `build.py --check` (CI) fails if a row of `release/bom/bom.csv` is neither drawn nor in the file's `excluded` list
  with a reason, if an envelope has no evidence tag, if a fixed part lies outside the enclosure, or if the twin values
  the positions were worked out from have changed. `python3 -m pytest demo/tests -q` proves each of those checks bites.
  **Where cad places a part, cad's position wins (T-0110).** `cad/assembly.py`'s manifest (rails, track motor, idler,
  belt) and `cad/parts/retriever_envelope.py` (cart, mast, motors, screw, carriage, beam, head) state where those
  parts are; `demo/cad_sync.py` copies their boxes into the generated `cad_positions.json`, and a part's `cad` entry
  in `components.json` names its box and how it sits in it (`at`, a fraction of the box; `flush`, a side of the part
  against the box's; `offset_mm`; a tagged placement). `build.py` works out its position, the axis it rides and its fidelity from that; an axis or a fidelity that
  differs fails `--check`, and so does any position typed beside a `cad` entry, right or wrong (`demo/stated_once.py`,
  T-0475: the order point's line OP-5). To move such a part, change cad and run `python3 demo/cad_sync.py`
  in the same pull request (the `cad-positions` job, and `--check` against `assembly.json`, fail until someone does).
  **Every other part: edit `components.json`.** A part placed from a manifest instance is drawn by the manifest; one
  placed from a retriever envelope is drawn by the component and the manifest's older placeholder is hidden
  (`same_part` in `blueprint.json` pairs the two names, and holds no position). A run
  (a cable chain) names cad's room for it and, under `cad.points`, the stretch of its points that lie in that room, each given as `at` and `offset_mm` in it;
  the rest is its feed and lead, stated here (T-0134). A part's level is cad's word for its place: in a room the
  manifest calls placeholder it is concept.
  A part that does not fit the box cad gives it, and every conflict the collision sweep accepts for now (`ACCEPTED` in
  `simulation/blueprint/collide.py`, copied by `cad_sync.py` with its owner task: T-0271), are listed with the conflicts. Everything is in cad's wall frame (247 mm deep, front face at Y −3) at cad's park
  pose; there is no second frame or park pose any more.
- **Fidelity, one meaning** (ADR-0017 decision 3): *designed* = drawn in `cad/` and checked there in CI: a printed
  part in the geometry lock, or a bought part whose place cad draws (a manifest instance cad calls `designed`, or a
  retriever envelope, checked by cad's `verify()` and the collision sweep). *concept* = placed by this lane, or a cad
  `placeholder`. *proven* = a bench result. The Fidelity key counts every part on the page, printed and bought.
- **Source of truth.** Parts and pockets come from cad's manifest; bought parts from `components.json`; where the
  head is, whether the station lights are on and how far each tray is out come from the twin's state in each frame;
  the cup's park point and travel height come from `simulation/twin/params.py` (`kinematics()` in `build.py`, the same
  expressions `cad/assembly.py` uses). To change what the demo shows, change the part in `cad/` or the twin; do not
  type dimensions into the template. Card stacks are drawn 4× thicker.
- **CI.** `.github/workflows/demo.yml` calls the `cad` workflow, downloads its `blueprint` artifact and runs `build.py --check` and `pytest demo/tests` on every pull request (the session must end with the
  catalog matching the machine, the fault recovered, both cards delivered, a stop over the station before every
  photo, one tray pulled out by a person, and no frame that is not the twin's). The tests include the page in headless Chromium
  (T-0111): it must start with no console error, uncaught exception or failed request, a real click on a bought
  part and on a printed piece must fill the Part panel with that part, and the Session panel must show where the
  machine time goes. The job installs Chromium and the pinned three.js (`npm ci --prefix demo`) and sets
  `DEMO_BROWSER_REQUIRED=1`, so a missing browser fails rather than skips. It publishes the page to
  GitHub Pages from `main`: https://tylergauntlett.github.io/magic-slot/
- **The guides (T-0303).** The same job runs `guide/build_guide.py` into `demo/dist/guide/`, published at
  https://tylergauntlett.github.io/magic-slot/guide/ and linked from both pages' switch. A guide that does not build
  fails `build`, so nothing is deployed and the site keeps its last whole version. To build it by hand after `build.py`:
  `pip install -r demo/guide/requirements.txt`, then `python3 demo/guide/build_guide.py build --out demo/dist/guide`.
- **Owner.** `demo` lane (ADR-0022; was `sim` under ADR-0014). `sim` still owns the twin the demo replays. Any lane whose change alters what the machine looks like or does keeps the demo truthful.
- **Not shown yet**: fasteners, connectors, and the two wires of a pair one by one (a pair is one round run); the belt
  does not run with its pulley. The whole list is in `lanes/demo/RECORD.md`, "What it does not show yet". A lever that rides something (the lift's home switch) is drawn at one angle in every
  frame (`moved_by` `held`), cad's angle, copied into `cad_positions.json` by `cad_sync.py`.
- **Collisions (T-0081).** The `collide` job in `demo.yml` runs `simulation/blueprint/collide.py`: the retriever's
  envelopes from `cad/parts/retriever_envelope.py` are swept through every motion command of this session (each frame
  carries the twin's `pose`) and through every move between the two levels, every plunge to a floor, every tray press
  and `HOME` from everywhere, against cad's 51 printed pieces and the two rails. Any interference fails CI and names
  the envelope, the part and the move; the step summary lists the smallest clearance per move class.
  `simulation/blueprint/test_collide.py` proves it catches ADR-0015's retract-into-the-corridor move. The bought parts
  in `components.json` are swept twice, as the box their seat keeps and as their model from `cad/bought/`; the same models
  are set against everything cad draws where they stand (`simulation/blueprint/as_bought.py`, T-0554). The step summary
  opens with that result and names the parts whose size nobody has read yet.
- **README pictures, rendered by CI (T-0083).** `demo/preview.py` renders `preview-closed.png` and `preview-xray.png`.
  Nobody runs it by hand: on every push to `main` the `demo` workflow's `pictures` job renders them from the page it
  just built and publishes them to the `blueprint-pictures` branch (`demo/publish_pictures.sh`), which the main
  `README.md` shows, so the README always matches the built demo. The pictures are not in `main`. To look locally:
  `python3 demo/preview.py` writes them into `demo/dist/`. three.js comes from `--three-dir`, `$THREE_DIR` or
  `demo/node_modules/three` (`npm ci --prefix demo` installs the copy pinned in `demo/package.json`), served in place
  of the CDN; with none of those it uses the CDN, and if that cannot be reached it stops and says so (T-0111).
  Each picture is taken with the page's draw loop stopped and its pose drawn once (T-0526): a shot of the running page waits
  for over twenty frames, which timed out on a slow runner. A picture that fails is named in the log's last line.
- **Blueprint changes on pull requests (ADR-0017 decision 2.5, T-0083).** The `blueprint-diff` job builds the base
  the same way (parts, page, sweep), renders both, and runs `demo/diff.py`: constants in `simulation/twin/params.py`
  (value or evidence tag), the assembly manifest (parts added, removed, resized; instances added, removed, moved more
  than 0.05 mm), the replay (statistics, command sequence, every frame's pose), the sweep's smallest clearance per
  move class (more than 0.01 mm) and the pictures (more than 0.2 % of pixels). If any changed, the pull request gets
  one comment with before/after pictures and the tables, updated in place on every push; if none did, no comment (an
  earlier one is rewritten to say the change is gone). A pull request that touches none of `cad/`, `simulation/`,
  `demo/`, `software/`, `release/bom/` skips the builds. If the pull request's own build fails, the comment says so, names the
  failed jobs and lists any changed shared numbers (T-0148).
- **Who holds the write token (T-0132).** `blueprint-diff` runs the pull request's code and its `pip install`s with a
  read-only token that is not saved in the checkout (`persist-credentials: false`); it hands `diff.md`, `diff.json`
  and the PNGs to the next job as the artifact `blueprint-diff`. `blueprint-publish` is the only job of a pull
  request's run with `contents: write` and `pull-requests: write`: it checks out only `demo/diff.py` and
  `demo/publish_pictures.sh` **from the base commit**, bounds the handover (`demo/diff.py --handover`, T-0148: only
  the four fixed picture names, each a real PNG of at most 2 MB and 8 MB in all; the `changed` flag must be a boolean;
  the comment text is cut to 60,000 characters, its @-mentions defused, and it opens with a note that it was written
  by pull-request code, because agent sessions read these comments), and gives the token to its publish and comment
  steps alone. Forks and Dependabot pull requests (read-only tokens) skip it and keep the step summary. Consequence: a
  change to those two scripts takes effect on pull requests only after it is merged. On `main` the same split holds:
  `pictures` renders under a read-only token and `pictures-publish` (no pip install, no browser) bounds the two
  pictures (`--bound-pictures`), writes `commit.txt` itself and publishes. Playwright and Pillow are pinned in the
  workflow's `env` (`PLAYWRIGHT_PIN`, `PILLOW_PIN`); bump them in a pull request of their own, since a new Chromium can
  move pixels. Every action in `demo.yml` and `cad.yml` is pinned by commit SHA (T-0148); to bump one, take the SHA
  from a fresh run's "Download action repository" log line.
- **Pruning (T-0132).** Every Monday the `prune-pictures` job (also runnable by hand from `main`) deletes the
  `pr/<n>/` folders of pull requests that are not open and replaces `blueprint-pictures` with one commit of what is
  left (`demo/publish_pictures.sh --prune <open numbers>`). `main/` is never touched. Pictures linked from a closed
  pull request's comment stop showing after that. A listing of open pull requests that fails or comes back empty prunes
  nothing (T-0148).
- **Tightest move.** `demo/build.py --collide collide.json` (CI passes the sweep's output) marks the replay's move
  with the smallest clearance: "Tightest move" under Session jumps to it, and the narration names the two parts.
- **Tests.** `python3 -m pytest demo/tests -q`. `test_assembly_page.py` holds the points above; its last test opens
  the page in a browser, counts one mesh per placed instance (less those drawn from a retriever envelope instead,
  T-0110), checks the three views, that the head's box is over the station when the twin says so, and that a part
  deleted from a copy of the manifest is gone from the picture. `test_page_in_browser.py` holds the page load and
  the click. Browser tests need Playwright with Chromium and `npm ci --prefix demo` (`conftest.py`); without them they
  skip locally and fail in CI.

## The blueprint panel (T-0084)

Nothing in the panel is typed into the page. `build.py` reads, at build time:

| Shown | Read from |
| --- | --- |
| A lane's deliverable | First sentence of the summary in `lanes/<lane>/RECORD.md`; while that is unwritten, the scope in `LANE.md` |
| Report status, tasks | `RECORD.md`, `human/GATES.md`, `tasks/` |
| Shared numbers, with tags | Every table with a `Tag` column in `docs/interfaces/ICD-*.md` (owner and consumers from `docs/interfaces/README.md`), plus the files listed under `number_sources` in `demo/blueprint.json`: thresholds, twin fault rates and timing, CAD part sizes, the BOM |
| The part table | Every part in cad's assembly manifest (35 today); nothing is listed by hand |
| A part's fidelity | **designed** when the manifest says so (drawn in `cad/`, has a mesh); **proven** when the bench request for its kind says it passed (only printed pieces have one: B-003); otherwise **concept** (not designed yet) |
| A number's fidelity | Its tag: `[measured: B-…]` proven; measured on the CAD model or in code, or verified against a source, designed; assumed, derived or untagged, concept |

`demo/blueprint.json` holds only what cannot be read elsewhere: where the non-ICD numbers live, the rule for who owns
a part (drawn: `cad`; not designed yet: `mech`; a few overrides by name), which bench request proves which kind of
part, friendlier labels, the Shell-off list and the `same_part` table. `--check` fails if a lane has no
deliverable, a source of shared numbers or a part has no owner lane, or the file names a part, source file or bench
request that does not exist. A file in `cad/parts` that is not in the manifest is listed on the page, not failed.

## Where this is going (ADR-0017)

The demo is the project's blueprint. Its fidelity is geometric and kinematic truth proven in CI, not physics or
photorealism: real parts from `cad/` (T-0079, T-0080), a collision check along every move (T-0081), real move times
(T-0082), no drawn-only steps (T-0063), contract changes shown on pull requests (T-0083), and a panel giving each
lane's outcome and how settled each part and number is (T-0084).

