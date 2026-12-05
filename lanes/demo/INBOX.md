# Inbox — `demo`

The synthesizer routes other lanes' findings here. Newest first.

- from T-0084 (merged): the blueprint panel is live. With T-0068 merged it lists `retriever_envelope` as "in cad/ but not on this page" and counts it as a printed part: add it to `not_machine_parts` in `demo/blueprint.json` (one line; T-0103 or T-0080). T-0103's `demo/components.json` overlaps the `parts` table in `blueprint.json`: keep one → see `lanes/sim/findings/T-0084.md`
- from T-0068: `retriever()` in `cad/parts/retriever_envelope.py` returns named boxes for the whole retriever, ready to draw; T-0081 (collisions) is no longer waiting on T-0068. Reach is limited to 108.2 mm with a card held → see `lanes/cad/findings/T-0068.md`
- from T-0072: the lift's home switch is on the beam at the top and there is a fixed stop in the tower; show both when the retriever is drawn. `HOME` raises the lift first → see ADR-0020
- from T-0021: the assembly guide wants one generated picture per step that can go wrong, `img/A-<step>.png`, after T-0080 → see `release/guide/STYLE.md` ("Pictures")
- from ADR-0022 (Tyler, 2026-12-04): **this lane is new and is the top of the worker queue.** It owns the blueprint
  (`demo/`). First task T-0103: every part of the full build in the blueprint — motors, belts, leadscrew, rails,
  electronics, power adapter, pneumatics, wiring. Then T-0080 (draw from CAD meshes, after cad's T-0079) and T-0081
  (collision check, after T-0079 and T-0068), both priority 0; T-0083 after T-0080. Still in lane `sim`: T-0084
  (blueprint panel, in flight as PR #73), T-0063 (in review as PR #70), T-0082 (real move times). Everything routed
  to `sim` about the demo before this date applies here too → see `lanes/sim/INBOX.md`, `docs/decisions/ADR-0022-demo-lane.md`
- from T-0079: draw from `assembly.json` (artifact `blueprint`; wall (x, y, z) = glTF (x, −z, y) × 1000, no normals); two files now state positions and disagree, cad's manifest is the source (T-0110, T-0080) → see `lanes/cad/findings/T-0079.md`
- from T-0090: `track_rail`, `top_guide` and `cart` in `demo/blueprint.json` point at B-002, which tests none of them; a passed B-002 would colour them proven (T-0110) → see `lanes/qa/findings/T-0090.md`
- from T-0106: ten guide pictures are named (`img/A-1.1.png` … `A-12.2`), new part highlighted, the rest grey, from the front; they need the real meshes → see `lanes/docs/findings/T-0106.md`
- from review of #79: tag counts are 31 verified and 48 assumed, not 34 and 45; about 15 `[verified]` tags cite repo files; `preview.py` has no offline route (T-0111); the lane report was set to Proposed by the synthesizer with a note → see `lanes/demo/RECORD.md`
- from T-0082: `stats.time_by` is in the page's data, not shown yet; `demo/README.md` still lists distance-based move times as to do in two places; one sentence of `demo/template.html` and a few lines of `demo/build.py` changed; the session now takes 518 s of machine time (T-0111) → see `lanes/sim/findings/T-0082.md`
- from T-0093: the machine now draws the head back to the rear row before a carried card crosses the wall, and upper bins gain webs on the front lands; the page shows both once the twin (T-0123) and the CAD (T-0121) change → see `lanes/mech/findings/T-0093.md`
- from T-0077: looked-up sizes for coupler, V-wheel, pulley, motor, switch and tee nut replace `[assumed]` envelopes in `components.json` (T-0111) → see `lanes/bom/findings/T-0077.md`
- from T-0096: ADR-0021 accepted: the blueprint rules on what the machine is and does, never on a value; cad's manifest states a position once; the collision sweep is part of G2 → see `docs/decisions/ADR-0021-authority-order-and-freeze.md`
- from T-0091: two workers took the run id R-20261205-0126-worker; T-0081's run log is `sync/runs/R-20261205-0126-worker-T-0081.md` → see that file
- from Tyler's override O-4 (2026-12-05), which overrides C-110: every component as lifelike and functional as possible, real dimensions; the demo is the integration environment (T-0127, P0). O-2: a screen on the machine makes the "no screen" phone note and its test out of date (after T-0125) → see `human/REVIEW.md` section 0
