# magic-slot — agent entry point

This repo builds **Card Catalog**: a machine that ingests, stores, catalogs and retrieves
Magic cards, plus its companion app. The repo is also the coordination system: every agent
session starts cold and gets all context from files here.

## Every session, in order

1. Read `meta/PROTOCOL.md` (how to work) and `sync/DIGEST.md` (current state of the project). Mind the token budget
   (PROTOCOL, ADR-0029): read long files by section, never re-run what CI runs, never start subagents or worktrees.
   The demo at the top of `README.md` (`demo/`, ADR-0017) is the **blueprint**: the direction and outcome for every lane.
   What you design must fit it, or change it on purpose; a headline decision is not done until the blueprint shows it.
2. Run `python3 meta/board.py validate`, then `python3 meta/lock.py capacity` to see what is running and what may start.
3. Do exactly one role per session: **worker**, **reviewer**, **synthesizer**, or **human-assist** (see PROTOCOL).
4. Leave the repo in a state the next cold session can pick up: task status updated,
   finding written, run log written, PR opened.

## Hard rules

- **Decide, record, keep going (ADR-0014).** Never stop to ask Tyler. Choose the option that is cheapest to reverse,
  write it as a *judgment call* in your finding, and continue. Before marking anything `blocked`, work the
  self-unblock ladder in `meta/PROTOCOL.md` (decide → route through GitHub Actions → simulate across the unknown →
  split). `needs: human:…` does not exist any more.
- **The whole repo is agent-owned** (Tyler, G0). The reviewer may merge any passing PR, including changes to
  requirements, architecture and ADRs; the synthesizer ticks the agent gates G1–G3 when their exit criteria are met. Three things
  stay with Tyler: **spending money** (orders are proposals until he approves them in `human/REVIEW.md`; he places none until the design is
  integration tested and the plans are final, and does not want them shown as "awaiting approval"),
  **physical work** (print, buy, assemble, measure), and the human gates **G4, G5** and the lane-report ticks
  `L-<lane>`. None of these stops virtual work in any lane. Changes to `docs/REQUIREMENTS.md` or
  `docs/ARCHITECTURE.md` are listed in `human/REVIEW.md` so he sees them.
- **Take the run lock first.** One worker per lane (capped in `meta/limits.json`), one reviewer or synthesizer; the lock is an
  open labelled pull request (`meta/PROTOCOL.md`, "The run lock"). `python3 meta/lock.py pick` tells a worker what it
  may take; if it gives nothing, stop. If it says `resume=#N`, adopt that dead run's pull request and carry on from its
  branch (ADR-0028). Push after every acceptance criterion, keeping the run log's Resume block current: a run can die
  at any moment and unpushed work dies with it. Never push to `main` directly. When you finish, chain the next run as the protocol says.
- **Unattended runs never wait on an approval prompt.** Reach web pages by searching first and fetching URLs the
  search returned or that are already in this repo; do not fetch URLs you composed or recalled. If any action asks
  for approval, skip it, use another route, and note what was skipped in the run log.
- **Lane reports.** Each lane's headline design and its final report live in `lanes/<lane>/RECORD.md`. Tyler reviews
  them whenever he likes; his tick makes the lane complete, but no task waits on it. Everything beneath the headline
  (how pieces connect, fits, internal structure, tuning) is incremental: decide it, record it, keep moving.
- **Keep the blueprint truthful.** `demo/` turns the twin and the CAD parts into a 3D walk-through of the whole process
  (ADR-0014, ADR-0017). Its fidelity is geometric and kinematic truth checked by CI; no physics engine, no Blender. If your
  change alters what the machine looks like or does, update the twin parameters or `demo/` so the demo still shows it.
  CI renders the pictures: your pull request gets a before/after comment, and `main` re-renders the README's (T-0083).
- **No phase jumping.** A task in phase `Fn` is workable only when gate `G(n-1)` is ticked in `human/GATES.md`.
- **Evidence tags on every number that matters**: `[verified: <url>, <date>]`, `[measured: B-xxx]`,
  or `[assumed]`. Never present an assumption as fact. Prices and part availability must be verified by lookup, not recalled.
- **Simulate before you ask for hardware.** `simulation/` holds a twin of the machine; code and CAD changes must pass
  its checks. Simulation is not evidence for contact physics (suction, friction, card curl, print tolerances).
- **You cannot touch hardware.** Anything that needs printing, buying, or measuring becomes a bench request in
  `human/bench/`. Only the task that consumes the measurement is `blocked`; the lane carries on with `[assumed]` values.
- **Constraints**: printed parts must fit a Bambu Lab A1 (256 × 256 × 256 mm build volume; design to ≤ 250 mm);
  non-printable parts are off-the-shelf; computer is a Raspberry Pi 4; MVP first, cheapest path that works.
- One task per session. If a task is too big for one session, its output is a decomposition into child tasks.

## Map

| Path | What |
| --- | --- |
| `docs/` | Requirements, architecture, decisions (ADRs), interface control docs (ICDs) |
| `lanes/<lane>/` | Lane charter, inbox, findings |
| `tasks/` | One file per task; status lives in front matter |
| `human/` | `REVIEW.md` (Tyler's one page), `calls/CALLS.md` (every judgment call), gates, bench requests and results |
| `sync/` | Rolling digest, reference (by lane), review notes for the synthesizer, per-run logs |
| `release/` | The final deliverable: BOM, print set, firmware, software, guides |
| `simulation/` | Digital twin, simulated controller and camera, end-to-end tests |
| `meta/` | Protocol, phases, templates, scheduling prompts, `board.py` |
| `demo/` | The 3D walk-through of the whole process, built from the twin and `cad/` — the blueprint, owned by lane `demo` (ADR-0022) |
