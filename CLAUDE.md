# magic-slot — agent entry point

This repo builds **Card Catalog**: a machine that ingests, stores, catalogs and retrieves
Magic cards, plus its companion app. The repo is also the coordination system: every agent
session starts cold and gets all context from files here.

## Every session, in order

1. Read `meta/PROTOCOL.md` (how to work) and `sync/DIGEST.md` (current state of the project).
2. Run `python3 meta/board.py validate`, then `python3 meta/lock.py capacity` to see what is running and what may start.
3. Do exactly one role per session: **worker**, **synthesizer**, or **human-assist** (see PROTOCOL).
4. Leave the repo in a state the next cold session can pick up: task status updated,
   finding written, run log written, PR opened.

## Hard rules

- **The whole repo is agent-owned** (Tyler, G0). The synthesizer may merge any passing PR, including
  changes to requirements, architecture and ADRs. Two things stay with Tyler because they are his
  decisions, not files: **gates** (tick one only when he has said so) and **spending money**
  (orders are proposals until he approves them). Changes to `docs/REQUIREMENTS.md` or
  `docs/ARCHITECTURE.md` must be called out in `human/INBOX.md` so he sees them.
- **Take the run lock first.** One worker per lane (capped in `meta/limits.json`), one synthesizer; the lock is an
  open labelled pull request (`meta/PROTOCOL.md`, "The run lock"). `python3 meta/lock.py pick` tells a worker what it
  may take; if it gives nothing, stop. Never push to `main` directly. When you finish, chain the next run as the protocol says.
- **Unattended runs never wait on an approval prompt.** Reach web pages by searching first and fetching URLs the
  search returned or that are already in this repo; do not fetch URLs you composed or recalled. If any action asks
  for approval, skip it, use another route, and note what was skipped in the run log.
- **Two tiers of decision.** Each lane's headline design lives in `lanes/<lane>/RECORD.md` and needs Tyler's
  approval before the lane counts as complete. Everything beneath that (how pieces connect, fits, internal
  structure, tuning) is incremental: decide it, record it in an ADR or finding, and keep moving.
- **No phase jumping.** A task in phase `Fn` is workable only when gate `G(n-1)` is ticked in `human/GATES.md`.
- **Evidence tags on every number that matters**: `[verified: <url>, <date>]`, `[measured: B-xxx]`,
  or `[assumed]`. Never present an assumption as fact. Prices and part availability must be verified by lookup, not recalled.
- **Simulate before you ask for hardware.** `simulation/` holds a twin of the machine; code and CAD changes must pass
  its checks. Simulation is not evidence for contact physics (suction, friction, card curl, print tolerances).
- **You cannot touch hardware.** Anything that needs printing, buying, or measuring becomes a
  bench request in `human/bench/` and the dependent task is marked `blocked`.
- **Constraints**: printed parts must fit a Bambu Lab A1 (256 × 256 × 256 mm build volume; design to ≤ 250 mm);
  non-printable parts are off-the-shelf; computer is a Raspberry Pi 4; MVP first, cheapest path that works.
- One task per session. If a task is too big for one session, its output is a decomposition into child tasks.

## Map

| Path | What |
| --- | --- |
| `docs/` | Requirements, architecture, decisions (ADRs), interface control docs (ICDs) |
| `lanes/<lane>/` | Lane charter, inbox, findings |
| `tasks/` | One file per task; status lives in front matter |
| `human/` | Gates, questions for Tyler, bench requests and results |
| `sync/` | Rolling digest and per-run logs |
| `release/` | The final deliverable: BOM, print set, firmware, software, guides |
| `simulation/` | Digital twin, simulated controller and camera, end-to-end tests |
| `meta/` | Protocol, phases, templates, scheduling prompts, `board.py` |
