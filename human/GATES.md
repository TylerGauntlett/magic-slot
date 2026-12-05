# Gates

Since ADR-0014 (2026-12-04): **G1–G3 are agent gates** — the synthesizer ticks one when every exit criterion in
`meta/PHASES.md` is met and writes the evidence under it. **G4 and G5 are Tyler's.** Lane reports (`L-…`) are
ticked only by Tyler; a tick completes the lane, and G5 needs all of them, but no task waits on one.

- [x] **G0** — architecture approved 2026-12-01 (`docs/REQUIREMENTS.md`, `docs/ARCHITECTURE.md`) — Tyler
- [ ] **G1** — (agent) every lane's headline decisions made and recorded; risk register; bench plans and order proposal written
  - Not ticked by R-20261205-0802-synth, nor by R-20261205-1516-synth (T-0136 has not run): every criterion is met except one line of "bench plans … written with a
    verified parts list": B-002 stage 2 needs M3 screws that have no register row (T-0136). The lift parts are in
    (T-0086) and B-002 cites them.
- [ ] **G2** — (agent) interfaces frozen; end-to-end simulation passes
- [ ] **G3** — (agent) the order point: design integration tested without hardware, plans final (ADR-0023). Bench proof with bought parts follows in F4
- [ ] **G4** — (Tyler) MVP works end to end
- [ ] **G5** — (Tyler) release

## Lane reports

Tyler ticks these after reading `lanes/<lane>/RECORD.md`. Agents tick one only on his explicit say-so.

- [ ] **L-sys** — `lanes/sys/RECORD.md`
- [ ] **L-mech** — `lanes/mech/RECORD.md`
- [ ] **L-cad** — `lanes/cad/RECORD.md`
- [ ] **L-elec** — `lanes/elec/RECORD.md`
- [ ] **L-fw** — `lanes/fw/RECORD.md`
- [ ] **L-sim** — `lanes/sim/RECORD.md`
- [ ] **L-demo** — `lanes/demo/RECORD.md`
- [ ] **L-vision** — `lanes/vision/RECORD.md`
- [ ] **L-app** — `lanes/app/RECORD.md`
- [ ] **L-bom** — `lanes/bom/RECORD.md`
- [ ] **L-docs** — `lanes/docs/RECORD.md`
- [ ] **L-qa** — `lanes/qa/RECORD.md`

## G0 decisions (Tyler, 2026-12-01)

1. **MVP scope: the 3 × 2 wall.** A single block would need a redesign to prove modularity, so the MVP
   and the released guide cover the default 3-wide × 2-high wall.
2. **Retrieval speed:** minutes per card is acceptable for the MVP; revisit on bench data.
3. **Concept:** stacked-pocket wall with one suction picker (spec v0.3) approved as the baseline.
4. **Budget:** no ceiling; choose reasonably cheap parts where possible.
5. **Autonomy:** the entire repo is agent-owned.

## Autonomy (Tyler, 2026-12-04)

6. Lanes work as far as they can on best judgement and unblock themselves; Tyler reviews a 3D demo of the whole
   process and a final report per lane instead of answering questions (ADR-0014).
