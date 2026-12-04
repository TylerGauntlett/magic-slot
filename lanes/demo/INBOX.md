# Inbox — `demo`

The synthesizer routes other lanes' findings here. Newest first.

- from ADR-0022 (Tyler, 2026-12-04): **this lane is new and is the top of the worker queue.** It owns the blueprint
  (`demo/`). First task T-0103: every part of the full build in the blueprint — motors, belts, leadscrew, rails,
  electronics, power adapter, pneumatics, wiring. Then T-0080 (draw from CAD meshes, after cad's T-0079) and T-0081
  (collision check, after T-0079 and T-0068), both priority 0; T-0083 after T-0080. Still in lane `sim`: T-0084
  (blueprint panel, in flight as PR #73), T-0063 (in review as PR #70), T-0082 (real move times). Everything routed
  to `sim` about the demo before this date applies here too → see `lanes/sim/INBOX.md`, `docs/decisions/ADR-0022-demo-lane.md`
